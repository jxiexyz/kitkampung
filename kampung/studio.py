"""A local, provider-neutral production coordinator. No agent or audio provider calls."""
from contextlib import contextmanager
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile
from .model import FILES, compiled, load, private_file, source_hash, validate
from .style import json_read
from . import studio_lean as lean

VERSION = 1
STAGES=("story","screenplay","script_doctor","direction","design","world","camera","animation",
        "performance","voice","sound","editor","continuity","finish","critic")
REVIEWERS={"script_doctor","continuity","critic"}
MEDIA_REVIEWS={"critic"}
CORE={"story","screenplay","script_doctor","direction","camera","animation","editor","critic"}
OPTION={"design":"custom_cast","world":"custom_world","performance":"acting",
        "voice":"dialogue","sound":"sound","continuity":"continuity","finish":"finish"}
FEATURES=set(OPTION.values())
SOURCES=(*FILES,"editorial.json","dialogue.json","screenplay.json","narrative.json","script-review.json","lean-research.json","lean-sound.json")
SECTIONS={
    "story":{"story.md":("",)},
    "screenplay":{"screenplay.json":("",), "editorial.json":("",)},
    "direction":{"narrative.json":("",), "treatment.json":("/shots","/entrances","/doors")},
    "design":{"cast.json":("",)},
    "world":{"worlds.json":("",)},
    "camera":{"treatment.json":("/shots/@/camera","/shots/@/direction","/shots/@/zoom","/shots/@/pov",
                                "/shots/@/coverage","/shots/@/focus","/shots/@/focus_part")},
    "animation":{"treatment.json":("/shots/@/actors","/continuity/props","/doors")},
    "performance":{"treatment.json":("/shots/@/actors/@/acting","/shots/@/actors/@/head_keys",
                                      "/shots/@/actors/@/gestures")},
    "voice":{"dialogue.json":("",)},
    "sound":{"treatment.json":("/audio","/continuity/sounds")},
    "editor":{"treatment.json":("/shots/@/duration","/shots/@/cut","/shots/@/type",
                         "/shots/@/continuity_reason","/shots/@/title_overlay","/shots/@/captions")},
    "finish":{"project.json":("/palette","/captions","/caption_limit_cps"),
              "treatment.json":("/shots/@/palette",)},
}
GUIDANCE={
 "story":"Begin with a concrete original premise and a first-frame state; an ordinary choice earns the turn. No genre or beat-count formula.",
 "screenplay":"Use stable story, scene, beat and cue IDs. Keep dialogue natural and stage evidence rather than narrating visible actions.",
 "script_doctor":"Read the actual work independently. Locate VO spoilers/recaps, forced motivation, misleading promises or missing turn; require grounded revision.",
 "direction":"Translate the intended experience to actual blocking, purpose, first-state plan, attention, cue timing and reveal. No staged waiting.",
 "design":"Give episode-local cast credible proportions and readable silhouettes across motivated angles.",
 "world":"Keep real geography, distinct rooms/routes, grounded prop positions and context without decorative clutter.",
 "camera":"Choose motivated coverage, protect screen direction, use focus/POV selectively; close on what changes, not always who speaks.",
 "animation":"Stage real rig motion before, during, and after the scene cue. Check holds, contacts, entrances and exits.",
 "performance":"Direct weight, eyelines, gesture and reaction. Hold still where it matters; do not use idle drift as evidence.",
 "voice":"Use only local external takes or clearly labeled manual silent visemes; no synthesis/inference. Speech and captions are separate.",
 "sound":"Limit FX to narrative sources. Give ambience continuity and actual clues space ahead of VO. Do not generate voices.",
 "editor":"Pick the purposeful cut/hold and time story evidence. Preserve one take through a listener cut where motivated.",
 "continuity":"Independently check prop/body geography, chronology, viewpoint knowledge and cut audio, using specific evidence.",
 "finish":"Maintain readable 9:16, portrait-safe titles/captions, restrained grade, intentional shadow and no decorative shake.",
 "critic":"Independently inspect the actual artifact, not prose alone. Cite which frame/beat is flat, staged, unclear or moving, and what would materially improve it.",
}
ID=re.compile(r"[a-z][a-z0-9_-]{0,48}\Z")
MISSING=object()


def encode(x):
    return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def sha(value):
    return sha256(value).hexdigest()


def read_json(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size>8*1024*1024:
        raise ValueError("studio: expected a regular local JSON file no larger than 8 MiB")
    return json.loads(path.read_bytes(),parse_constant=lambda k: (_ for _ in ()).throw(ValueError(f"studio: invalid {k}")))


def root(ep):
    return ep/"build"/"studio"


def active(ep):
    p=root(ep)/"config.json"
    if p.exists() or p.is_symlink():return True
    proj=ep/"project.json"
    if proj.is_file() and not proj.is_symlink():
        return json_read(proj).get("studio_gate") is True
    return False


def atomic(path, body):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=".studio-")
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(body);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def write(path,value):
    atomic(path,encode(value))


def local(path, ep):
    if path.resolve()!=path.absolute() or not path.is_relative_to(ep):
        raise ValueError("studio: episode directories and sources must be local and not symlinked")


@contextmanager
def lock(ep):
    d=root(ep);local(d,ep);d.mkdir(parents=True,exist_ok=True)
    p=d/"lock"
    try:
        fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    except FileExistsError as e:
        raise ValueError("studio: another coordinator operation holds the episode lock; do not clear until the operator confirms it is abandoned") from e
    try:
        with os.fdopen(fd,"w") as f:
            f.write(str(os.getpid()))
        yield d
    finally:
        p.unlink(missing_ok=True)


def graph(config):
    if config["profile"]=="lean":
        return lean.DAG
    if config["profile"]=="solo":
        return {"solo":()}
    if config["profile"]=="core":
        enabled=set(CORE)
    else:
        enabled=set(CORE)|{role for role,need in OPTION.items() if need in config["features"]}|set(config.get("roles",[]))
    dep={
        "story":(),"screenplay":("story",),"script_doctor":("screenplay",),
        "direction":("script_doctor",),"design":("direction",),"world":("direction",),
        "camera":("direction","world","design"),"animation":("direction","world","design"),
        "performance":("animation",),"voice":("screenplay","animation","performance"),
        "sound":("direction","voice"),"editor":("camera","animation","performance","sound","voice"),
        "continuity":("editor",),"finish":("editor","continuity"),
        "critic":("picture",),
    }
    out={k:tuple(v for v in dep[k] if v in enabled or v=="picture") for k in STAGES if k in enabled}
    out["picture"]=tuple(k for k in ("editor","continuity","finish") if k in enabled)
    return out


def sections(config,role):
    own=dict(SECTIONS.get(role,{}))
    if role=="direction":
        g=graph(config)
        for specialist in ("design","world"):
            if specialist not in g:
                own.update(SECTIONS[specialist])
    if config["profile"]=="lean":
        if role=="story":own.update({"lean-research.json":("",),"screenplay.json":("",),"editorial.json":("",)})
        if role in {"sound_plan","sound"}:own["lean-sound.json"]=("",)
        production_binding=("/scenes/@/shots","/scenes/@/beats/@/evidence","/cues/@/timing","/cues/@/playback")
        if role=="direction":
            own["screenplay.json"]=production_binding
            own["treatment.json"]+=("/continuity/props",)
            own["dialogue.json"]=("",)
        if role=="editor":
            own.update({"worlds.json":("",),"cast.json":("",),"dialogue.json":("",),"narrative.json":("",),
                        "screenplay.json":production_binding,
                        "treatment.json":("/shots","/entrances","/doors","/continuity/props")})
    return own


def configure(ep,infile):
    config=infile if isinstance(infile,dict) else read_json(infile)
    validate("studio",config)
    selected=set(graph(config))-lean.CHECKPOINTS
    if set(config["workers"])!=selected:
        raise ValueError("studio: provide exactly one actual dispatch assignment for each enabled role")
    if config["profile"]=="solo" and config["workers"]["solo"]!=config["director"]:
        raise ValueError("studio: Solo is the named director, with no independent critic")
    # Check roles requiring independent review by actor ID before any dispatch,
    # then check exact actor and session again on accepted report.
    if config["profile"]=="lean":
        lean.check_config(config)
    elif config["profile"]!="solo":
        workers=config["workers"]
        authors={workers[r] for r in selected-REVIEWERS}|{config["director"]}
        if any(workers[r] in authors for r in selected&REVIEWERS):
            raise ValueError("studio: independent reviewers cannot author this production or be its director")
    for k in config.get("hints",{}):
        if k not in selected:
            raise ValueError("studio: capability hints must refer to enabled roles")
    with lock(ep) as d:
        if (d/"config.json").exists() or (d/"state.json").exists():
            raise ValueError("studio: already configured; keep the existing production history")
        state=dict(schema_version=VERSION,episode=ep.name,config_sha=sha(encode(config)),counter=0,
                   roles={k:dict(status="pending",revisions=0) for k in graph(config)},jobs={},
                   history=[],lessons=[])
        p=ep/"project.json";project=dataset(ep,"project.json")
        project.update(studio_gate=True)
        validate("project",project)
        previous=private_file(ep,"project.json").read_bytes()
        try:
            write(p,project)
            remember_source(ep,state)
            write(d/"state.json",state)
            write(d/"config.json",config)
        except BaseException:
            atomic(p,previous)
            (d/"state.json").unlink(missing_ok=True)
            raise
    return state


def read(ep):
    d=root(ep);local(d,ep)
    c=read_json(d/"config.json");state=read_json(d/"state.json")
    if state["episode"]!=ep.name or state["config_sha"]!=sha(encode(c)):
        raise ValueError("studio: saved config or episode identity changed; do not rewrite active assignments")
    if (d/"transaction.json").exists():
        raise ValueError("studio: interrupted apply journal; use recover after the original process has stopped")
    return c,state


def note(state,event,**values):
    state["history"].append(dict(kind=event,sequence=len(state["history"])+1,**values))


def digest(ep):
    return source_hash(ep)


def _ancestors(g,target):
    found=set()
    for r in g.get(target,()):
        found.add(r);found.update(_ancestors(g,r))
    return found


def related(config,role):
    g=graph(config)
    return {r for r in g if role in _ancestors(g,r)}


def snapshot(ep,d):
    result={}
    for name in SOURCES:
        p=ep/name
        if p.exists() or p.is_symlink():
            body=private_file(ep,name).read_bytes()
            atomic(d/name,body)
            result[name]=sha(body)
    # Imported media are fingerprinted by the model, not copied to crew packets.
    return result


def picture(ep, *, rough=False):
    from . import narrative,editorial,screenplay
    p=compiled(ep);values=load(ep)
    project,cast,worlds,treat=values
    if not narrative.enabled(ep,project):
        raise ValueError("studio: managed picture needs existing cinematic script verification")
    narrative.verify(ep,values,screenplay.optional(ep))
    docs={}
    if not rough:
        rpath=private_file(ep,"build/review.json")
        r=json_read(rpath)
        if r["source_hash"]!=p["source_hash"]:
            raise ValueError("studio: stale picture QA")
        board=editorial.fresh_storyboard(ep,p)
        blocker={"EVIDENCE_OUTSIDE_SAFE_FRAME","EVIDENCE_TOO_SMALL","ACTION_NOT_ACTIVE"}
        if any(blocker.intersection(row.get("issues",())) for row in board["evidence"]):
            raise ValueError("studio: required storyboard evidence needs repair")
        b=[x for x in r["warnings"] if x.get("severity")=="blocker" and x["code"].startswith("COVERAGE_")]
        if b:
            raise ValueError("studio: fix authored coverage blockers: "+str(b[0]["code"]))
        docs=dict(review_sha=sha(rpath.read_bytes()),
                  storyboard_sha=sha(private_file(ep,"build/storyboard.json").read_bytes()))
    proxy=private_file(ep,"final/preview.mp4")
    evid=packet_picture(ep)
    from .render import run
    clip=json.loads(run(["ffprobe","-v","error","-show_entries",
        "stream=width,height,sample_aspect_ratio,avg_frame_rate,nb_frames,codec_name,codec_type","-of","json",str(proxy)]).stdout)["streams"]
    video=[x for x in clip if x["codec_type"]=="video"]
    if len(video)!=1 or (video[0]["codec_name"],video[0]["width"],video[0]["height"],video[0]["sample_aspect_ratio"],
       video[0]["avg_frame_rate"],video[0]["nb_frames"])!=("h264",450,800,"1:1",f"{p['fps']}/1",str(p["frames"])):
        raise ValueError("studio: use the exact planned native-portrait review proxy; size, frame count or rate does not match")
    run(["ffmpeg","-v","error","-xerror","-i",str(proxy),"-f","null","-"])
    return dict(source_hash=p["source_hash"],video="final/preview.mp4",sha256=evid["sha256"],frames=p["frames"],
                audio_streams=sum(x["codec_type"]=="audio" for x in clip),**docs,
                scope="decoded rough timing, not a finishing approval" if rough else
                      "existing script, coverage, storyboard and decoded preview; not artistic approval")


def packet_rough(ep,s):
    seal=s["roles"]["animatic"].get("seal",{})
    path="build/studio/animatic.mp4"
    digest=sha(private_file(ep,path).read_bytes())
    if digest!=seal.get("sha256"):
        raise ValueError("studio: saved rough animatic does not match its checked digest")
    return dict(path=path,sha256=digest,source_hash=seal["source_hash"],frames=seal["frames"])


def packet_picture(ep):
    """Read digest receipts when issuing jobs. check-quality does the decode."""
    r=json_read(private_file(ep,"build/proxy-render.json"))
    p=private_file(ep,"final/preview.mp4")
    rh=sha(p.read_bytes())
    if r["source_hash"]!=digest(ep) or r["sha256"]!=rh:
        raise ValueError("studio: review must target current preview bytes")
    return dict(path="final/preview.mp4",sha256=rh,source_hash=r["source_hash"])


def pending_jobs(state):
    return [q for q in state["jobs"].values() if q["status"] in ("issued","proposed")]


def ready_roles(c,s):
    g=graph(c)
    return [r for r,deps in g.items() if s["roles"][r]["status"]=="pending"
            and all(s["roles"][k]["status"]=="done" for k in deps)]


def supervisor(c,actor):
    if actor!=c["director"]:
        raise ValueError("studio: operation belongs to the named director")


def dispatch(ep,actor,requested=None):
    with lock(ep) as d:
        c,s=read(ep);supervisor(c,actor);verify_source(ep,s);base=digest(ep)
        available=[r for r in ready_roles(c,s) if r not in lean.CHECKPOINTS]
        if requested:
            if requested not in available:
                raise ValueError("studio: role is not ready, or waits for an earlier dependency")
            available=[requested]
        slots=c["max_parallel"]-len(pending_jobs(s))
        result=[]
        for role in available[:max(0,slots)]:
            s["counter"]+=1
            job=f"job-{s['counter']:04}-{role}"
            packet=d/"requests"/job
            if packet.exists():
                raise ValueError("studio: request directory already exists; never overwrite a ticket")
            refs=read_files(ep)
            evid=packet_picture(ep) if role in MEDIA_REVIEWS else None
            fields={k:list(v) for k,v in sections(c,role).items()}
            script=dataset(ep,"screenplay.json")
            lessons=lesson_context(ep,script["brief"]["tags"]) if script is not MISSING else []
            guidance=GUIDANCE.get(role,"Work in Solo mode, using the existing scene, review and approval workflow. Do not simulate independent departments.")
            q=dict(schema_version=VERSION,job=job,episode=ep.name,role=role,worker=c["workers"][role],
                   source_hash=base,snapshot_files=refs,allowed=fields,guidance=guidance,
                   scope="Read the snapshot, propose edits only. Do not write canonical episode files or attest on someone else's behalf.",
                   deps=list(graph(c)[role]),revision=s["roles"][role]["revisions"],evidence=evid,
                   hints=c.get("hints",{}).get(role,{}),lessons=lessons,handoffs=[
                       {"role":v["role"],"job":v["job"],"summary":v.get("summary","")}
                       for v in s["jobs"].values() if v["status"]=="done" and v["role"] in _ancestors(graph(c),role)
                   ][-10:],repair_requests=s["roles"][role].get("repair",[]))
            if c["profile"]=="lean":
                q["guidance"]=lean.REVIEW_DESCRIPTION.get(role,lean.GUIDANCE.get(role,q["guidance"]))
                if role in lean.REVIEW_SCOPES:q["review_scope"]=lean.REVIEW_SCOPES[role]
                if role in {"sound","editor"}:q["animatic"]=packet_rough(ep,s)
                if role=="editor":q["local_sound"]=lean.measured(ep,final=False)
                if role=="critic":q["local_sound"]=s["roles"]["picture"]["seal"]["local_sound"]
            if snapshot(ep,packet/"snapshot")!=refs:
                raise ValueError("studio: sources changed while dispatching the task")
            write(packet/"request.json",q)
            s["jobs"][job]=dict(job=job,role=role,worker=q["worker"],source_hash=base,
                               request_sha=sha(encode(q)),status="issued",
                               preview_sha=evid["sha256"] if evid else None)
            s["roles"][role].update(status="issued",job=job)
            note(s,"dispatch",role=role,job=job,source_hash=base)
            result.append(str((packet/"request.json").relative_to(ep)))
        write(d/"state.json",s)
        return dict(ready=available,requests=result,slots=max(0,slots),host="File adapter only: no agent has been launched by this command.")


def pointer(path):
    if not isinstance(path,str) or (path and not path.startswith("/")) or len(path)>400:
        raise ValueError("studio: use a bounded JSON pointer or empty whole-file pointer")
    parts=[w.replace("~1","/").replace("~0","~") for w in path[1:].split("/")] if path else []
    if any(not a or a in (".","..") or (a.startswith("@") and not ID.fullmatch(a[1:])) for a in parts):
        raise ValueError("studio: malformed JSON pointer or invalid @ID")
    return tuple(parts)


def within(allowed,parts):
    for key in allowed:
        fields=pointer(key.replace("/@","/@studio_id")) if key else ()
        if len(fields)<=len(parts) and all(
            x==y or (x=="@studio_id" and y.startswith("@")) for x,y in zip(fields,parts)):
            return True
    return False


def _next(doc,key):
    if isinstance(doc,list):
        if not key.startswith("@"):
            raise ValueError("studio: reference canonical list elements by @ID, not numeric position")
        i=[i for i,x in enumerate(doc) if isinstance(x,dict) and x.get("id")==key[1:]]
        if len(i)!=1:
            raise ValueError("studio: @ID must resolve to one canonical element")
        return i[0]
    if isinstance(doc,dict):
        if key.startswith("@"):
            raise ValueError("studio: @ID selectors are for canonical lists")
        return key
    raise ValueError("studio: cannot enter a scalar")


def _seek(doc,parts):
    for key in parts:
        at=_next(doc,key)
        try:
            doc=doc[at]
        except (IndexError,KeyError):
            return MISSING
    return doc


def value_sha(value):
    """Digest of an existing canonical value; a missing optional field is null."""
    return None if value is MISSING else sha(encode(value))


def dataset(ep,name):
    path=ep/name
    if not path.exists() and not path.is_symlink():
        return MISSING
    if name.endswith(".md"):
        return private_file(ep,name).read_text(encoding="utf8")
    return read_json(private_file(ep,name))


def expect(ep,name,path):
    if name not in SOURCES:
        raise ValueError("studio: not an authoritative episode source")
    doc=dataset(ep,name)
    return value_sha(_seek(doc,pointer(path))) if doc is not MISSING else None


def change(sources,row,role,config):
    name=row["file"];path=pointer(row["path"])
    if not within(sections(config,role).get(name,()),path):
        raise ValueError(f"studio: {role} does not own {name}#{row['path']}")
    if name not in sources:
        sources[name]=MISSING
    src=sources[name]
    before=_seek(src,path) if src is not MISSING else MISSING
    if value_sha(before)!=row["expected"]:
        raise ValueError(f"studio: stale proposed value {name}#{row['path']}")
    if row["op"]=="remove" and (not path or before is MISSING or path[-1].startswith("@")):
        raise ValueError("studio: you may remove an existing field, not a source or canonical ID")
    if row["op"]=="set" and value_sha(row["value"])==value_sha(before):
        raise ValueError(f"studio: unchanged proposal value {name}#{row['path']}; submit a handoff if no change")
    if not path:
        sources[name]=row["value"]
        return
    parent=_seek(src,path[:-1])
    k=_next(parent,path[-1])
    if row["op"]=="remove":
        del parent[k]
    else:
        if isinstance(parent,list) and (not isinstance(row["value"],dict) or row["value"].get("id")!=path[-1][1:]):
            raise ValueError("studio: do not change the canonical ID of a selected element")
        parent[k]=row["value"]


def read_request(ep,d,rec):
    p=d/"requests"/rec["job"]/"request.json";local(p,ep)
    msg=read_json(p)
    if sha(encode(msg))!=rec["request_sha"]:
        raise ValueError("studio: the request packet changed")
    snap=p.parent/"snapshot"
    for name,v in msg["snapshot_files"].items():
        f=snap/name;local(f,ep)
        if not f.is_file() or sha(f.read_bytes())!=v:
            raise ValueError("studio: delegated source snapshot changed")
    return msg


def provenance(c,s,role,data):
    p=data["provenance"]
    if p["kind"]=="fixture" and not c.get("test_fixture",False):
        raise ValueError("studio: synthetic fixture receipts are not creative production")
    if p["kind"]=="native_agent" and "receipt" not in p:
        raise ValueError("studio: native agent result needs an explicit host receipt")
    old=[x for x in s["jobs"].values() if x.get("provenance",{}).get("session")==p["session"]]
    if c["profile"]=="lean":
        if any(x["worker"]!=data["worker"] for x in old):
            raise ValueError("studio: Lean workers cannot share a native or manual session with a different identity")
        if role in lean.REVIEW_OWNERS and any(c["workers"][r]==data["worker"] for r in lean.REVIEW_OWNERS[role]):
            raise ValueError("studio: a Lean reviewer cannot sign their own department")
        return
    if any(x["worker"]!=data["worker"] or (x["role"] in REVIEWERS)!=(role in REVIEWERS) for x in old):
        raise ValueError("studio: a session cannot cross contributor/reviewer boundaries or change identity")
    if role not in REVIEWERS:
        return
    assignments={w for r,w in c["workers"].items() if r not in REVIEWERS}|{c["director"]}
    if data["worker"] in assignments:
        raise ValueError("studio: a reviewer is an author/director")


def target_findings(c,role,out):
    g=graph(c);owners=_ancestors(g,role)-REVIEWERS-lean.CHECKPOINTS
    if c["profile"]=="lean":owners&=lean.REVIEW_OWNERS[role]
    if out["decision"]=="revise" and not out["findings"]:
        raise ValueError("studio: rejection needs a real file/anchor, concrete repair and observable verification")
    for row in out["findings"]:
        if row["route"] not in owners:
            raise ValueError("studio: critic must route the repair to a real upstream source owner")
        if not within(sections(c,row["route"]).get(row["file"],()),pointer(row["path"])):
            raise ValueError("studio: routed role does not own the finding locator")


def invalidate(c,s,roles):
    ordered=graph(c)
    for role in ordered:
        if role not in roles:continue
        st=s["roles"][role]
        if st.get("job") and s["jobs"][st["job"]]["status"] in ("proposed","issued","done"):
            s["jobs"][st["job"]]["status"]="superseded"
        st.update(status="pending")
        st.pop("job",None)
        st.pop("seal",None)


def reject(c,s,rec,data):
    # Increment per targeted creative owner, not globally per worker poll.
    repair={}
    for item in data["findings"]:
        repair.setdefault(item["route"],[]).append(item)
    reopen=set(repair)
    for leader in repair:
        reopen.update(related(c,leader))
    invalidate(c,s,reopen)
    for leader,rows in repair.items():
        st=s["roles"][leader]
        st["revisions"]+=1
        st["repair"]=[dict(**q,review_job=rec["job"]) for q in rows]
        if st["revisions"]>c["max_revisions"]:
            st["status"]="escalated"
    rec["status"]="rejected"
    note(s,"review_rejected",job=rec["job"],role=rec["role"],worker=rec["worker"],
         source_hash=rec["source_hash"],preview_sha=rec["preview_sha"],findings=data["findings"],
         reopened=sorted(reopen),escalated=[r for r in repair if s["roles"][r]["status"]=="escalated"])


def submit(ep,actor,infile):
    data=read_json(infile);validate("studio-result",data)
    with lock(ep) as d:
        c,s=read(ep);rec=s["jobs"].get(data["job"])
        if not rec or rec["status"]!="issued":raise ValueError("studio: result is unknown, already returned, or superseded")
        if actor!=rec["worker"] or (data["worker"],data["role"])!=(rec["worker"],rec["role"]):
            raise ValueError("studio: result belongs to the assigned specialist identity")
        q=read_request(ep,d,rec)
        h=digest(ep)
        if data["source_hash"]!=q["source_hash"] or h!=q["source_hash"]:
            raise ValueError("studio: stale delegation snapshot; director must reissue after reconciling source")
        role=rec["role"];provenance(c,s,role,data)
        if c["profile"]=="lean" and role in {"sound","editor"}:
            if data.get("observed_animatic")!=packet_rough(ep,s)["sha256"] or data["observed_animatic"]!=q["animatic"]["sha256"]:
                raise ValueError("studio: cite the actual checked animatic before handing off sound or edit")
        elif "observed_animatic" in data:
            raise ValueError("studio: this job does not sign the rough animatic")
        if "final_checks" in data and (role!="critic" or c["profile"]!="lean" or data["kind"]!="review"):
            raise ValueError("studio: picture and sound checklist is only for the one Lean final review")
        if role=="critic" and c["profile"]=="lean" and data.get("decision")=="pass" and "final_checks" not in data:
            raise ValueError("studio: one Lean final review must record both picture and sound sync")
        if role in REVIEWERS:
            if data["kind"]!="review":raise ValueError("studio: independent reviewer must return a review")
            target_findings(c,role,data)
            if role=="script_doctor" and data["decision"]=="pass":
                from . import screenplay
                src=screenplay.optional(ep)
                if not src:
                    raise ValueError("studio: Script Doctor must inspect the actual screenplay source")
                screenplay.inspect_story(src)
                if c["profile"]=="lean":lean.research(dataset(ep,"lean-research.json"))
            if role in MEDIA_REVIEWS:
                evid=packet_picture(ep)
                if data.get("evidence_sha")!=evid["sha256"] or rec["preview_sha"]!=evid["sha256"]:
                    raise ValueError("studio: Film Critic must cite the current preview digest")
                if s["roles"]["picture"].get("seal",{}).get("sha256")!=evid["sha256"]:
                    raise ValueError("studio: review cannot replace the technical picture gate")
            elif data.get("evidence_sha"):
                raise ValueError("studio: this review binds the source snapshot rather than an uninspected preview")
        elif data["kind"]=="review":
            raise ValueError("studio: source author cannot review/sign its own or another role")
        elif data["kind"]=="proposal":
            docs={p["file"]:dataset(ep,p["file"]) for p in data["changes"] if p["file"] in SOURCES}
            reject_overlap(data["changes"])
            for x in data["changes"]:change(docs,x,role,c)
            verify_docs(docs)
        rec.update(summary=data["summary"],provenance=data["provenance"],result_sha=sha(encode(data)),
                   status="proposed" if role not in REVIEWERS else "done",kind=data["kind"])
        if role in REVIEWERS and data["decision"]=="revise":
            reject(c,s,rec,data)
        else:
            s["roles"][role]["status"]=rec["status"]
            if role in MEDIA_REVIEWS and data["decision"]=="pass":
                s["roles"][role]["seal"]=dict(source_hash=h,sha256=data["evidence_sha"],job=rec["job"])
            note(s,"result",role=role,job=rec["job"],worker=rec["worker"],source_hash=h,
                 result_sha=rec["result_sha"],decision=data.get("decision"),provenance=data["provenance"])
        write(d/"requests"/rec["job"]/"result.json",data)
        write(d/"state.json",s)
        return dict(job=rec["job"],role=role,status=rec["status"])


def reject_overlap(changes):
    seen=[]
    for p in changes:
        where=pointer(p["path"])
        for name,prior in seen:
            n=min(len(prior),len(where))
            if name==p["file"] and where[:n]==prior[:n]:
                raise ValueError(f"studio: overlapping proposals at {name}#{'/'.join(where)}")
        seen.append((p["file"],where))


def verify_docs(docs):
    for name,doc in docs.items():
        if name=="story.md":
            if not isinstance(doc,str) or not doc.strip():
                raise ValueError("studio: story.md needs actual UTF-8 story text")
        elif name=="lean-research.json":
            lean.research(doc)
        else:
            validate(name.removesuffix(".json"),doc)


def result_file(ep,d,rec):
    path=d/"requests"/rec["job"]/"result.json";local(path,ep)
    data=read_json(path)
    if sha(encode(data))!=rec["result_sha"]:
        raise ValueError("studio: submitted result changed")
    return data


def read_files(ep):
    return {k:sha(private_file(ep,k).read_bytes()) for k in SOURCES
            if (ep/k).exists() or (ep/k).is_symlink()}


def remember_source(ep,s):
    s["source_hash"]=digest(ep)
    s["source_files"]=read_files(ep)


def verify_source(ep,s):
    if s.get("source_hash")!=digest(ep):
        raise ValueError("studio: authoritative source changed outside the coordinator; reconcile before issuing or approving jobs")


def apply(ep,actor,jobs):
    with lock(ep) as d:
        c,s=read(ep);supervisor(c,actor);verify_source(ep,s)
        if not jobs or len(set(jobs))!=len(jobs):
            raise ValueError("studio: select distinct submitted tickets for one merge")
        base=digest(ep);receipts=[]
        for job in jobs:
            rec=s["jobs"].get(job)
            if not rec or rec["status"]!="proposed" or rec["source_hash"]!=base:
                raise ValueError("studio: ticket is stale or not an open submitted proposal")
            receipts.append((rec,result_file(ep,d,rec)))
        reject_overlap([x for _,r in receipts for x in r.get("changes",[])])
        docs={};old={}
        for rec,r in receipts:
            for row in r.get("changes",[]):
                name=row["file"]
                if name not in docs:
                    docs[name]=dataset(ep,name)
                    old[name]=private_file(ep,name).read_bytes() if docs[name] is not MISSING else None
                change(docs,row,rec["role"],c)
        verify_docs(docs)
        txn=d/"transaction.json"
        if docs:
            # Persist original bytes before the first replace. Interrupted applies
            # are explicitly recovered before any more writes.
            from base64 import b64encode
            write(txn,dict(before={k:b64encode(v).decode("ascii") if v is not None else None for k,v in old.items()}))
        try:
            for name,value in docs.items():
                atomic(ep/name,value.encode("utf8") if name=="story.md" else encode(value))
            if c["profile"]=="lean":
                stages={rec["role"] for rec,_ in receipts}
                if "story" in stages:
                    lean.research(lean.read_optional(ep,"lean-research.json"))
                    from . import screenplay
                    if not screenplay.optional(ep):
                        raise ValueError("studio: Lean writer must attach an actual screenplay")
                if "sound_plan" in stages:
                    lean.sheet(ep)
                if "sound" in stages:
                    lean.measured(ep,final=False)
            if docs:
                remember_source(ep,s)
            # An apply makes other open tickets stale, regardless of overlapping
            # fields, since they may have read the old picture/script context.
            covered={r["job"] for r,_ in receipts}
            if docs:
                for rec in pending_jobs(s):
                    if rec["job"] not in covered:
                        rec["status"]="superseded"
                        s["roles"][rec["role"]].update(status="pending")
                        s["roles"][rec["role"]].pop("job",None)
                        note(s,"reissue_after_apply",job=rec["job"],role=rec["role"])
                for role in ("picture","critic"):
                    if role in s["roles"] and s["roles"][role]["status"]=="done":
                        invalidate(c,s,{role})
            for rec,_ in receipts:
                rec["status"]="done"
                s["roles"][rec["role"]].update(status="done",job=rec["job"])
                s["roles"][rec["role"]].pop("repair",None)
                note(s,"director_applied",job=rec["job"],role=rec["role"],worker=rec["worker"],
                     reviewed_by=actor,old=base,source_hash=s["source_hash"],changed=sorted(docs))
            if docs:
                # Recovery can distinguish committed state from unfinished source writes.
                from base64 import b64encode
                write(txn,dict(after=s["source_hash"],before={k:b64encode(v).decode("ascii") if v is not None else None for k,v in old.items()}))
            write(d/"state.json",s)
        except BaseException:
            for name,body in old.items():
                if body is None:(ep/name).unlink(missing_ok=True)
                else:atomic(ep/name,body)
            txn.unlink(missing_ok=True)
            raise
        txn.unlink(missing_ok=True)
        return dict(accepted=jobs,changed=sorted(docs),source_hash=s["source_hash"])


def recover(ep,actor):
    from base64 import b64decode
    with lock(ep) as d:
        c=read_json(d/"config.json");s=read_json(d/"state.json");supervisor(c,actor)
        p=d/"transaction.json";q=read_json(p)
        if not (q.get("after")==s["source_hash"] and digest(ep)==s["source_hash"]):
            for name,last in q["before"].items():
                if name not in SOURCES:raise ValueError("studio: unsafe recovery record")
                f=ep/name;local(f,ep)
                if last is None:f.unlink(missing_ok=True)
                else:atomic(f,b64decode(last,validate=True))
        if digest(ep)!=s["source_hash"]:
            raise ValueError("studio: recovery still disagrees with the recorded source; stop and inspect")
        p.unlink()
        return dict(recovered=True,source_hash=s["source_hash"])


def check_picture(ep,actor):
    with lock(ep) as d:
        c,s=read(ep);supervisor(c,actor);verify_source(ep,s)
        if "picture" not in ready_roles(c,s):
            raise ValueError("studio: departments must finish before checking the preview")
        proof=picture(ep)
        if c["profile"]=="lean":
            report=lean.measured(ep,final=True)
            if proof["audio_streams"]!=int(bool(report["clips"])):
                raise ValueError("studio: current picture audio stream does not match local mix")
            proof["local_sound"]=report
        s["roles"]["picture"].update(status="done",seal=proof)
        note(s,"technical_picture",**proof)
        write(d/"state.json",s)
        return proof


def adopt_readthrough(ep,actor):
    """Only the existing named human/editor review record may change outside packets."""
    from . import narrative
    with lock(ep) as d:
        c,s=read(ep);supervisor(c,actor)
        new=read_files(ep);old=s["source_files"]
        altered={k for k in old.keys()|new.keys() if old.get(k)!=new.get(k)}
        if altered!={"script-review.json"}:
            raise ValueError("studio: this operation accepts only an authentic existing script-review.json edit")
        vals=load(ep);proof=narrative.report_for(ep,vals)
        if narrative.blockers(proof):
            raise ValueError("studio: the re-authored existing read-through failed: "+narrative.first_error(narrative.blockers(proof)))
        # Other dependencies are unchanged; issue fresh packets and invalidate external picture signoff.
        affected={x["role"] for x in pending_jobs(s)}|{"picture","critic"}
        invalidate(c,s,affected)
        remember_source(ep,s)
        note(s,"adopt_existing_readthrough",source_hash=s["source_hash"],reviewer=read_json(ep/"script-review.json")["reviewer"])
        write(d/"state.json",s)
        return dict(source_hash=s["source_hash"],readthrough="existing named reviewer, not Studio-generated signoff")


def status(ep):
    c,s=read(ep)
    good=s["source_hash"]==digest(ep)
    complete=all(x["status"]=="done" for x in s["roles"].values())
    return dict(episode=ep.name,profile=c["profile"],adapter=c["adapter"],source_current=good,
                mode=("three workers with scoped cross-review" if c["profile"]=="lean" else
                      "independent assignments" if c["profile"]!="solo" else "one named director; no independence"),
                roles=s["roles"],ready=ready_roles(c,s),operations=s["history"],lesson_count=len(s["lessons"]),
                owner_release="no approval generated by Studio",crew_stage_complete=good and complete)


def require_release(ep):
    if not active(ep):
        return
    with lock(ep):
        c,s=read(ep);verify_source(ep,s)
        if c.get("test_fixture",False):
            raise ValueError("studio: fixture histories cannot approve a production export")
        if c["profile"]=="solo":
            return  # explicitly no independent creative pass; old CLI approval still required
        if any(q["status"]!="done" for q in s["roles"].values()):
            raise ValueError("studio: production is waiting on crew, a verified fresh picture, or independent critic")
        current=packet_picture(ep)
        for role in ("picture","critic"):
            seal=s["roles"][role].get("seal",{})
            if (seal.get("sha256"),seal.get("source_hash"))!=(current["sha256"],current["source_hash"]):
                raise ValueError("studio: technical/critic approval is stale for these exact preview bytes")


def lesson(ep,actor,job,summary,reuse=False):
    """Authorize reuse of an actual repaired, re-reviewed finding, never a press badge."""
    with lock(ep) as d:
        c,s=read(ep);supervisor(c,actor);verify_source(ep,s)
        if c.get("test_fixture",False) or c["profile"]=="solo":
            raise ValueError("studio: test and solo histories cannot claim independent lesson verification")
        origin=s["jobs"].get(job,{})
        review_role=origin.get("role") if c["profile"]=="lean" else "critic"
        if review_role not in MEDIA_REVIEWS:
            raise ValueError("studio: only a fresh Lean final-cut re-review can verify a reusable lesson")
        adjudicated=s["roles"][review_role].get("seal",{})
        final=s["jobs"].get(adjudicated.get("job"),{})
        now=packet_picture(ep)
        if (origin.get("status")!="rejected" or origin.get("provenance",{}).get("kind")=="fixture" or
                final.get("status")!="done" or adjudicated.get("sha256")!=now["sha256"] or
                adjudicated.get("source_hash")!=now["source_hash"] or now["source_hash"]==origin.get("source_hash")):
            raise ValueError("studio: lessons require a real rejected ticket, changed source, and fresh independent critique")
        result=result_file(ep,d,origin)
        event=next(q["sequence"] for q in s["history"] if q["kind"]=="review_rejected" and q["job"]==job)
        repairs=[]
        for claim in result["findings"]:
            eligible=next((r for r in s["history"] if r["kind"]=="director_applied" and r["sequence"]>event and
                r["role"]==claim["route"] and claim["file"] in r.get("changed",[])),None)
            if not eligible:raise ValueError("studio: no routed source revision for this finding")
            proposal=s["jobs"][eligible["job"]]
            proposed=result_file(ep,d,proposal)
            loc=pointer(claim["path"])
            if not any(p["file"]==claim["file"] and
                pointer(p["path"])[:min(len(loc),len(pointer(p["path"]))) ]==loc[:min(len(loc),len(pointer(p["path"])))]
                for p in proposed.get("changes",[])):
                raise ValueError("studio: repaired proposal does not touch the routed locator")
            repairs.append(eligible["job"])
        if not isinstance(summary,str) or not 8<=len(summary.strip())<=650:
            raise ValueError("studio: write a concrete transfer lesson and its limits")
        if any(x["rejection"]==job for x in s["lessons"]):
            raise ValueError("studio: this rejection already has a recorded lesson")
        script=dataset(ep,"screenplay.json")
        record=dict(changed=True,rejection=job,repairs=repairs,verified_by=final["worker"],
             review_job=final["job"],review_role=review_role,old_source=origin["source_hash"],new_source=now["source_hash"],
             preview_sha=now["sha256"],summary=summary.strip(),reuse=bool(reuse),
             tags=script["brief"]["tags"] if script is not MISSING else [],
             scope="independent reviewer-attested repair, not audience certification")
        s["lessons"].append(record)
        note(s,"lesson",job=job,review_job=final["job"],reuse=bool(reuse))
        write(d/"state.json",s)
        return record


def lesson_context(ep,tags):
    result=[]
    if not tags:return result
    for p in sorted(ep.parent.iterdir()):
        if p==ep or not p.is_dir() or p.is_symlink() or not active(p):continue
        try:
            _,s=read(p);now=packet_picture(p)
            for q in s["lessons"]:
                veto=s["roles"].get(q.get("review_role","critic"),{}).get("seal",{})
                shared=sorted(set(tags)&set(q["tags"]))
                if (q["reuse"] and shared and q["new_source"]==veto.get("source_hash")==now["source_hash"]
                        and q["preview_sha"]==veto.get("sha256")==now["sha256"]):
                    result.append(dict(episode=p.name,tags=shared,lesson=q["summary"],source_review=q["review_job"]))
        except (ValueError,OSError,KeyError,TypeError):
            continue
    return result[:6]


def check_animatic(ep,actor):
    with lock(ep) as d:
        c,s=read(ep);supervisor(c,actor);verify_source(ep,s)
        if c["profile"]!="lean" or "animatic" not in ready_roles(c,s):
            raise ValueError("studio: Lean rough picture requires completed direction")
        proof=picture(ep,rough=True)
        body=private_file(ep,"final/preview.mp4").read_bytes()
        if sha(body)!=proof["sha256"]:
            raise ValueError("studio: rough changed during inspection")
        atomic(d/"animatic.mp4",body)
        proof.update(video="build/studio/animatic.mp4")
        s["roles"]["animatic"].update(status="done",seal=proof)
        note(s,"technical_animatic",**proof)
        write(d/"state.json",s)
        return proof


def request_revision(ep,actor,role,file,path,reason):
    """After the rough, reopen a completed upstream owner without manufacturing a review."""
    with lock(ep) as d:
        c,s=read(ep);supervisor(c,actor);verify_source(ep,s)
        if c["profile"]!="lean" or s["roles"]["animatic"]["status"]!="done":
            raise ValueError("studio: proactive Lean revision requires an actual checked animatic")
        if role not in {"story","sound_plan","sound","direction"} or s["roles"][role]["status"]!="done":
            raise ValueError("studio: target a completed upstream revision owner")
        if not file or not within(sections(c,role).get(file,()),pointer(path)):
            raise ValueError("studio: target an actual source field owned by the requested role")
        if not reason or not 8<=len(reason.strip())<=650:
            raise ValueError("studio: record the concrete problem, requested cut and visible/audible check")
        affected={role}|related(c,role)
        invalidate(c,s,affected)
        row=s["roles"][role]
        row["revisions"]+=1
        row["repair"]=[dict(route=role,file=file,path=path,problem=reason.strip(),requested_by=actor)]
        if row["revisions"]>c["max_revisions"]:row["status"]="escalated"
        note(s,"director_requested_revision",role=role,file=file,path=path,reason=reason.strip(),
             reopened=sorted(affected),status=row["status"])
        write(d/"state.json",s)
        return dict(reopened=sorted(affected),status=row["status"],source_hash=digest(ep))


def cli(ep,args):
    action=args.action
    if action=="submit" and not args.input:
        raise ValueError("studio: --input must name the prepared local JSON file")
    if action=="init":
        if args.input:
            if args.writer or args.sound:
                raise ValueError("studio: use a prepared config, or three Lean identities, not both")
            return configure(ep,Path(args.input).absolute())
        return configure(ep,lean.config(args.by,args.writer,args.sound))
    if action=="status":return status(ep)
    if action=="request":return dispatch(ep,args.by,args.role)
    if action=="submit":return submit(ep,args.by,Path(args.input).absolute())
    if action=="apply":return apply(ep,args.by,args.job or [])
    if action=="check-picture":return check_picture(ep,args.by)
    if action=="check-animatic":return check_animatic(ep,args.by)
    if action=="sound-sheet":
        c,s=read(ep);verify_source(ep,s)
        if c["profile"]!="lean":raise ValueError("studio: sound-sheet is a Lean handoff")
        return lean.sheet(ep)
    if action=="request-revision":
        return request_revision(ep,args.by,args.role,args.file,args.pointer,args.note)
    if action=="adopt-readthrough":return adopt_readthrough(ep,args.by)
    if action=="recover":return recover(ep,args.by)
    if action=="lesson":
        if not args.job or len(args.job)!=1:
            raise ValueError("studio: lesson needs one rejected --job")
        return lesson(ep,args.by,args.job[0],args.note,args.reuse)
    if action=="expected":return dict(expected=expect(ep,args.file,args.pointer))
    raise ValueError("studio: unknown action")
