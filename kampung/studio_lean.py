"""Three-group Studio graph, local research attribution and measured sound handoffs."""
import json
from urllib.parse import urlsplit

from .model import load, private_file, validate
from .style import json_read

CHECKPOINTS={"animatic","picture"}
DAG={
    "story":(), "script_doctor":("story",),
    "direction":("script_doctor",), "sound_plan":("script_doctor",),
    "animatic":("direction",),
    "sound":("sound_plan","animatic"),
    "editor":("sound",), "picture":("editor",),
    "critic":("picture",),
}
GROUPS={
    "story":("story","critic"),
    "sound":("sound_plan","sound"),
    "film":("script_doctor","direction","editor"),
}
# Each acceptance is about someone else's deliverable, not a production-wide badge.
REVIEW_OWNERS={
    "script_doctor":{"story"},
    "critic":{"direction","editor","sound","sound_plan"},
}
REVIEW_SCOPES={
    "script_doctor":"Independent of the writer; review screenplay, attribution and channel choice, not your own later picture.",
    "critic":"Watch the actual cut at phone size: clarity, cause and effect, safety frame, action timing, prop contact, continuity and whether finished audio/visemes line up. This reviews the other workers’ picture and mix, not your own script.",
}
REVIEW_DESCRIPTION={
    "script_doctor":"Inspect the screenplay before previs or final voice work. Check what the sources support, what was invented, event-first VO, and story clarity.",
    "critic":"Watch the delivered cut at phone size. Look for things like a rotating puddle, false grip, a late reaction, or unclear spatial continuity. In the same review, listen for speech/viseme placement, Foley contact and room-tone across cuts; use the measured handoff, with no second review ticket.",
}
GUIDANCE={
    "story":"Research the urban legend with traceable source links. Keep documented folklore separately from your fictional additions; an original story needs no invented citations. Write clean spoken text once. Choose the right channel for each beat: narration only when useful, or visual action, dialogue, sound or deliberate silence.",
    "direction":"Build a rough animatic early. This filmmaker owns staging, world/cast, camera/action, shootability and temporary spoken timing.",
    "sound_plan":"Work in parallel with the filmmaker; read the locked screenplay, prepare speaker-specific direction separately from spoken words and plan local VO (or no VO), FX and ambience.",
    "sound":"Use the archived exact animatic to place FX/ambience and imported local voice takes only. Check measured trim, cue starts and room tone; no synthesis, uploads or provider calls.",
    "editor":"Conform audio/viseme binding and final picture: preserve words and source mix, own choice of cuts and verified performance timing. Request targeted recuts before rendering the final review proxy.",
}


def config(film,writer,sound):
    if len({film,writer,sound})!=3 or not all(isinstance(x,str) and x for x in (film,writer,sound)):
        raise ValueError("studio: Lean needs three distinct assignments: --by FILM --writer WRITER --sound SOUND")
    return dict(schema_version=1,profile="lean",adapter="file",director=film,features=[],
                workers={stage:worker for group,worker in (("film",film),("story",writer),("sound",sound))
                         for stage in GROUPS[group]},max_parallel=2,max_revisions=1)


def check_config(c):
    w=c["workers"]
    people={}
    for label,roles in GROUPS.items():
        holders={w[r] for r in roles}
        if len(holders)!=1:
            raise ValueError(f"studio: Lean {label} jobs must belong to its one assigned worker")
        people[label]=holders.pop()
    if len(set(people.values()))!=3 or people["film"]!=c["director"]:
        raise ValueError("studio: Lean needs three distinct workers and the filmmaker as director")
    if c["features"] or c.get("roles"):
        raise ValueError("studio: Lean owns its fixed three groups; use Full for additional departments")


def research(d):
    validate("lean-research",d)
    if d["mode"]=="folklore" and (not d["references"] or not d["invented"]):
        raise ValueError("studio: folklore needs sourced claims and separately labeled fictional additions")
    for r in d["references"]:
        link=urlsplit(r["url"])
        if link.scheme!="https" or not link.hostname or link.username or link.password or any(x.isspace() for x in r["url"]):
            raise ValueError("studio: research links must be clean public HTTPS references, not credentials")


def read_optional(ep,name):
    return json_read(private_file(ep,name))


def sheet(ep,plan=None,script=None):
    from . import screenplay
    plan=plan if plan is not None else read_optional(ep,"lean-sound.json")
    validate("lean-sound",plan)
    script=script if script is not None else screenplay.optional(ep)
    if not script:raise ValueError("studio: sound needs the locked screenplay")
    performed={q["id"]:q for q in script["cues"] if q["display"]!="written_only"}
    entries={r["id"]:r for r in plan["takes"]}
    if len(entries)!=len(plan["takes"]) or not set(entries)<=set(performed):
        raise ValueError("studio: sound takes need unique, performed screenplay cue IDs")
    voiced={i for i,q in entries.items() if q["mode"]=="record"}
    if (plan["voice"]=="none" and voiced or plan["voice"]=="external" and not voiced):
        raise ValueError("studio: choose explicit no-VO or at least one external voice take")
    if set(entries)!=set(performed):
        raise ValueError("studio: mark every performed line as external recording or intentional silent/caption timing")
    for i,q in entries.items():
        if q["mode"]=="silent" and ("audio_cue" in q or performed[i]["display"]=="audio_only"):
            raise ValueError(f"studio: {i} cannot be silent when the screenplay requires sound-only delivery")
    return dict(voice=plan["voice"],plan=plan["approach"],lines=[
        dict(id=i,speaker=q["speaker"],spoken_text=q["text"],direction=entries[i]["direction"],
             mode=entries[i]["mode"],timing=q.get("timing"),external_audio_cue=entries[i].get("audio_cue"))
        for i,q in performed.items()])


def _seconds(ep,file):
    from .render import run
    path=private_file(ep,file)
    result=json.loads(run(["ffprobe","-v","error","-protocol_whitelist","file,pipe","-select_streams","a:0",
        "-show_entries","stream=duration:format=duration","-of","json",str(path)]).stdout)
    stream=result.get("streams",[])
    raw=(stream[0].get("duration") if stream else None)
    if stream and raw in (None,"N/A"):raw=result.get("format",{}).get("duration")
    try:seconds=float(raw)
    except (ValueError,TypeError) as exc:raise ValueError(f"studio: cannot measure local audio duration for {file}") from exc
    if not 0<seconds<36000:raise ValueError(f"studio: invalid audio duration for {file}")
    return seconds


def measured(ep, *, final):
    from . import screenplay, speech
    values=load(ep)
    project,cast,worlds,treat=values
    script=screenplay.optional(ep)
    rows=sheet(ep,script=script)
    _,_,_,schedule,_,end=screenplay.bind(script,*values,speech.optional(ep))
    # Use the frame-exact edit length (the screenplay public duration is rounded).
    length=sum(round(s["duration"]*project["fps"]) for s in treat["shots"])/project["fps"]
    del end
    stage={q["id"]:q for q in schedule}
    clips=[];cached={}
    for i,clip in enumerate(treat.get("audio",[])):
        file=clip["file"]
        if file not in cached:cached[file]=_seconds(ep,file)
        duration=cached[file]
        trim=clip.get("trim",0.);start=clip["start"];room=duration-trim
        used=clip.get("duration",min(room,length-start))
        if min(room,used)<=0 or used>room+.008 or start+used>length+.008:
            raise ValueError(f"studio: audio row {i} overshoots its measured source or actual cut")
        clips.append(dict(index=i,file=clip["file"],role=clip["role"],seconds=round(duration,6),
                          trim=trim,timeline=[start,round(start+min(room,used),6)]))
    referred={};details=[]
    for line in rows["lines"]:
        ident=line["id"];cue=stage[ident];index=line["external_audio_cue"]
        if line["mode"]!="record":
            if cue["playback"]!="timing_only":
                raise ValueError(f"studio: silent line {ident} cannot bind external audio")
            continue
        if index is None or index>=len(clips) or clips[index]["role"]!="vo":
            raise ValueError(f"studio: {ident} needs one real imported VO row")
        speaker=line["speaker"]
        if index in referred and referred[index]!=speaker:
            raise ValueError("studio: isolate actual different speakers into separate imported takes")
        referred[index]=speaker
        q=clips[index]
        # Before conform, report the mismatch against the previous rough instead
        # of deadlocking. The editor's final picture gate enforces it precisely.
        a,b=(cue["first_frame"]/project["fps"],cue["end_frame_exclusive"]/project["fps"])
        drift=[round(a-q["timeline"][0],6),round(b-q["timeline"][1],6)]
        fits=drift[0]>=-1e-6 and drift[1]<=1e-6
        if final and (not fits or cue["playback"]!="external_vo" or cue["audio_cue"]!=index):
            raise ValueError(f"studio: {ident} not conformed to the measured audio offset and matching playback row")
        details.append(dict(cue=ident,shot=cue["shot"],audio_cue=index,cue_seconds=[a,b],
                            source_start=round(q["trim"]+a-q["timeline"][0],6),fits_current_cut=fits,
                            viseme_line=cue["viseme_line"],picture_binding=cue["playback"]))
    if set(referred)!={i["index"] for i in clips if i["role"]=="vo"}:
        raise ValueError("studio: every imported VO row needs a named performed screenplay cue")
    if final:
        speech.prepare(ep,*values)  # With a real take, also resolve actual local PCM through existing shot-relative visemes.
    return dict(voice=rows["voice"],clips=clips,cues=details,measured_length=length,
                scope="Local media duration and cue alignment only; use playback to judge delivery and visual sync.")
