from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import shutil
import struct
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch
import wave

from examples import studio_rice, screenplay_stories
from kampung import cli, studio
from kampung import studio_lean as lean
from kampung.model import write, source_hash
from kampung.style import json_read


def local_config():
    return {**lean.config("film","writer","sound"),"test_fixture":True}


class Lean(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name);self.ep=self.root/"episode"
        cli.init(self.ep,living=True)
        studio_rice.author(self.ep)
        self.packet=self.root/"result.json"

    def cmd(self,*parts):
        out=StringIO()
        with patch("kampung.cli.episode",return_value=self.ep),redirect_stdout(out),redirect_stderr(out):
            code=cli.main([*parts,"--episode","episode"])
        return code,out.getvalue()

    def configure(self):
        studio.configure(self.ep,local_config())

    def request(self,role=None):
        x=studio.dispatch(self.ep,"film",role)
        return [json_read(self.ep/p) for p in x["requests"]]

    def result(self,packet,kind="handoff",session=None,**kw):
        q={k:packet[k] for k in ("job","role","worker","source_hash")}
        q.update(schema_version=1,kind=kind,summary="Synthetic test fixture; no actual creative attestations.",
                 provenance=dict(kind="fixture",session=session or "fixture-"+q["worker"]),**kw)
        write(self.packet,q)
        return studio.submit(self.ep,q["worker"],self.packet)

    def apply(self,*packets):
        return studio.apply(self.ep,"film",[q["job"] for q in packets])

    def change(self,file,path,value):
        return dict(file=file,path=path,op="set",value=value,expected=studio.expect(self.ep,file,path))

    def writer(self):
        q,=self.request("story")
        self.result(q,"proposal",changes=[self.change("lean-research.json","",
            dict(schema_version=1,mode="original",references=[],invented=["This plot is original artwork."]))])
        self.apply(q)
        return q

    def story_lock(self):
        first=self.writer();q,=self.request("script_doctor")
        self.result(q,"review",decision="pass",findings=[])
        return first,q

    def two_desks(self):
        d,s=self.request()
        self.assertEqual([d["role"],s["role"]],["direction","sound_plan"])
        q=dict(schema_version=1,voice="none",approach="Use original practical sound only.",takes=[])
        self.result(s,"proposal",changes=[self.change("lean-sound.json","",q)])
        self.result(d,"proposal",changes=[self.change("treatment.json","/shots/@scoop/name","Prepare first rough shot")])
        self.apply(s,d)
        return d,s

    def rough(self):
        f=self.ep/"final/preview.mp4";f.parent.mkdir(exist_ok=True)
        f.write_bytes(b"mock decoded proxy; test only")
        result=dict(sha256=studio.sha(f.read_bytes()),source_hash=source_hash(self.ep),frames=345)
        with patch("kampung.studio.picture",return_value=result):
            studio.check_animatic(self.ep,"film")
        return result["sha256"]

    def test_default_cli_and_compat_graph(self):
        bad,msg=self.cmd("studio","--action","init","--by","same","--writer","same","--sound","third")
        self.assertEqual(bad,2);self.assertIn("three distinct",msg)
        ok,msg=self.cmd("studio","--action","init","--by","film","--writer","writer","--sound","sound")
        self.assertEqual(ok,0,msg)
        c,s=studio.read(self.ep)
        self.assertEqual(c["profile"],"lean");self.assertEqual(c["max_revisions"],1)
        self.assertEqual(set(c["workers"].values()),{"writer","film","sound"})
        self.assertEqual(set(c["workers"])&studio.REVIEWERS,{"script_doctor","critic"})
        self.assertIn("screenplay.json",studio.sections(c,"story"))
        self.assertNotIn("screenplay.json",studio.sections(c,"sound"))
        for role in ("direction","editor"):
            scope=studio.sections(c,role)["screenplay.json"]
            self.assertTrue(studio.within(scope,studio.pointer("/scenes/@porch/beats/@rice/evidence")))
            self.assertTrue(studio.within(scope,studio.pointer("/cues/@reply/playback")))
            self.assertFalse(studio.within(scope,studio.pointer("/cues/@reply/text")))

        with self.assertRaisesRegex(ValueError,"completed direction"):studio.check_animatic(self.ep,"film")
        with self.assertRaisesRegex(ValueError,"waiting"):studio.require_release(self.ep)
        other={**c,"profile":"core"}
        self.assertIn("screenplay",studio.graph(other));self.assertNotIn("sound_plan",studio.graph(other))

    def test_same_worker_cannot_take_another_groups_session_or_sign_own_scope(self):
        self.configure();initial=self.writer();q,=self.request("script_doctor")
        with self.assertRaisesRegex(ValueError,"share"):
            self.result(q,"review",session="fixture-writer",decision="pass",findings=[])
        issue=dict(route="direction",file="treatment.json",path="/shots",problem="Self signoff attempt.",
                   repair="Camera action test only.",verify="Keep teaching scope.")
        with self.assertRaisesRegex(ValueError,"upstream source owner"):
            self.result(q,"review",decision="revise",findings=[issue])
        self.result(q,"review",decision="pass",findings=[])
        c,_=studio.read(self.ep)
        with self.assertRaisesRegex(ValueError,"independent|distinct|one assigned"):
            c["workers"]["critic"]="film";lean.check_config(c)

    def test_parallel_merge_archived_rough_and_targeted_low_cap(self):
        self.configure();self.story_lock()
        d,s=self.two_desks()
        self.assertEqual(d["source_hash"],s["source_hash"])
        self.assertEqual(studio.status(self.ep)["ready"],["animatic"])
        with self.assertRaisesRegex(ValueError,"earlier dependency"):self.request("sound")
        ident=self.rough()
        q,=self.request("sound")
        self.assertEqual(q["animatic"]["sha256"],ident)
        with self.assertRaisesRegex(ValueError,"cite the actual"):
            self.result(q,observed_animatic="0"*64)
        self.result(q,observed_animatic=ident)
        self.apply(q)
        with self.assertRaisesRegex(ValueError,"owned"):
            studio.request_revision(self.ep,"film","sound","cast.json","","Wrong department cannot take a model edit.")
        a=studio.request_revision(self.ep,"film","sound","treatment.json","/audio",
            "Trim the final squeak after the lid closes and inspect that timestamp.")
        self.assertEqual(a["status"],"pending");self.assertNotIn("animatic",a["reopened"])
        q,=self.request("sound")
        self.result(q,observed_animatic=ident);self.apply(q)
        self.assertEqual(studio.request_revision(self.ep,"film","sound","treatment.json","/audio",
            "Second request must escalate rather than continuing silently.")["status"],"escalated")

    def test_folklore_requires_source_and_separate_invention_and_hashes(self):
        self.configure()
        q,=self.request("story")
        bare=dict(schema_version=1,mode="folklore",references=[],invented=["A fictional ending was created."])
        with self.assertRaisesRegex(ValueError,"sourced claims"):
            self.result(q,"proposal",changes=[self.change("lean-research.json","",bare)])
        bare["references"]=[dict(url="https://example.org/cultural-record",title="Test stub only",
                                  supports="Fictional schema test, not real historical evidence.")]
        self.result(q,"proposal",changes=[self.change("lean-research.json","",bare)])
        self.apply(q)
        d=source_hash(self.ep)
        bare["invented"][0]="An unreviewed revision to the attribution."
        write(self.ep/"lean-research.json",bare)
        self.assertNotEqual(source_hash(self.ep),d)
        with self.assertRaisesRegex(ValueError,"changed outside"):
            self.request("script_doctor")

    @skipUnless(shutil.which("ffprobe") and shutil.which("ffmpeg"),"requires local media binaries")
    def test_measured_real_local_pcm_and_exact_viseme_binding(self):
        screenplay_stories.author(self.ep,"drama")
        src=json_read(self.ep/"screenplay.json");dia=json_read(self.ep/"dialogue.json");t=json_read(self.ep/"treatment.json")
        items=[dict(id=k["id"],mode="record" if i==0 else "silent",
                    direction="Read quietly, as one small household observation.") for i,k in enumerate(src["cues"])]
        items[0]["audio_cue"]=0
        plan=dict(schema_version=1,voice="external",approach="Use only imported local takes.",takes=items)
        write(self.ep/"lean-sound.json",plan)
        row=dict(file="audio/fixture.wav",role="vo",start=5.30,trim=.14,duration=2.28)
        t["audio"]=[row];write(self.ep/"treatment.json",t)
        with wave.open(str(self.ep/"audio/fixture.wav"),"wb") as f:
            f.setparams((1,2,8000,0,"NONE","not compressed"))
            f.writeframes(struct.pack("<h",1200)*24000) # non-voice testing signal
        previous=lean.measured(self.ep,final=False)
        self.assertTrue(previous["cues"][0]["fits_current_cut"])
        self.assertEqual(previous["clips"][0]["seconds"],3.0)
        with self.assertRaisesRegex(ValueError,"not conformed"):
            lean.measured(self.ep,final=True)
        src["cues"][0]["playback"].update(kind="external_vo",audio_cue=0)
        dia["lines"][0].update(source="external_vo",audio_cue=0)
        write(self.ep/"screenplay.json",src);write(self.ep/"dialogue.json",dia)
        self.assertEqual(lean.measured(self.ep,final=True)["cues"][0]["viseme_line"],"teh_untukmu")
        self.assertNotEqual(lean.sheet(self.ep)["lines"][0]["spoken_text"],items[0]["direction"])
        row["duration"]=2.89
        write(self.ep/"treatment.json",t)
        with self.assertRaisesRegex(ValueError,"overshoots"):
            lean.measured(self.ep,final=True)

    @skipUnless(shutil.which("ffprobe"),"requires local media binaries")
    def test_one_reviewer_accepts_picture_and_av_only_on_same_proxy(self):
        self.configure();self.story_lock();self.two_desks();r=self.rough()
        q,=self.request("sound")
        self.result(q,observed_animatic=r);self.apply(q)
        q,=self.request("editor")
        self.assertEqual(q["local_sound"]["voice"],"none")
        self.assertEqual(len(q["local_sound"]["clips"]),4)
        self.result(q,observed_animatic=r);self.apply(q)
        sign=dict(sha256=r,source_hash=source_hash(self.ep),frames=345,audio_streams=1)
        write(self.ep/"build/proxy-render.json",sign)
        with patch("kampung.studio.picture",return_value=sign):
            studio.check_picture(self.ep,"film")
        q,=self.request()
        self.assertEqual(q["role"],"critic")
        self.assertEqual(q["worker"],"writer")
        good=dict(picture="The hand stays on the lid until it seats.",sound_sync="The last tap matches visible contact.")
        with self.assertRaisesRegex(ValueError,"both picture and sound"):
            self.result(q,"review",decision="pass",findings=[],evidence_sha=r)
        with self.assertRaisesRegex(ValueError,"current preview"):
            self.result(q,"review",decision="pass",findings=[],final_checks=good,evidence_sha="f"*64)
        self.result(q,"review",decision="pass",findings=[],final_checks=good,evidence_sha=r)
        self.assertTrue(studio.status(self.ep)["crew_stage_complete"])
        self.assertFalse((self.ep/"build/approval.json").exists())
        with self.assertRaisesRegex(ValueError,"fixture histories"):
            studio.require_release(self.ep)
