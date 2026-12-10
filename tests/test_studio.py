from contextlib import redirect_stderr,redirect_stdout
from io import StringIO
from pathlib import Path
import json
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from kampung import cli,studio
from kampung.model import write,load
from kampung.style import json_read
from examples import scene_start_rehearsal


class Studio(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.ep=Path(tmp.name)/'episode';cli.init(self.ep,living=True)
        scene_start_rehearsal.author(self.ep)
        self.packet=Path(tmp.name)/'packet.json'

    def cmd(self,*args):
        out=StringIO()
        with patch('kampung.cli.episode',return_value=self.ep),redirect_stderr(out),redirect_stdout(out):
            code=cli.main([*args,'--episode','episode'])
        return code,out.getvalue()

    def cfg(self, profile='core', cap=1, features=None, fixture=True):
        cfg=dict(schema_version=1,profile=profile,adapter='file',director='captain',
              features=features or [],max_parallel=2,max_revisions=cap,test_fixture=fixture)
        cfg['workers']={r:('captain' if r=='solo' else 'worker_'+r) for r in studio.graph(cfg) if r!='picture'}
        return cfg

    def configure(self,cfg=None):
        write(self.packet,cfg or self.cfg())
        status,out=self.cmd('studio','--action','init','--input',str(self.packet))
        self.assertEqual(status,0,out)

    def ready(self,role=None):
        a=['studio','--action','request','--by','captain']
        if role:a+=['--role',role]
        code,out=self.cmd(*a);self.assertEqual(code,0,out)
        return [json_read(self.ep/p) for p in json.loads(out)['requests']]

    def out(self,q,kind='handoff',**values):
        r={k:q[k] for k in ('job','role','worker','source_hash')}
        r.update(schema_version=1,kind=kind,summary='This automated fixture verifies operations only.',
                 provenance=dict(kind='fixture',session='test_'+q['worker']),**values)
        write(self.packet,r)
        return self.cmd('studio','--action','submit','--by',q['worker'],'--input',str(self.packet))

    def apply(self,*requests):
        a=['studio','--action','apply','--by','captain']
        for x in requests:a+=['--job',x['job']]
        return self.cmd(*a)

    def pass_through(self,role):
        q,=self.ready(role)
        if role=='script_doctor':
            self.assertEqual(self.out(q,'review',decision='pass',findings=[])[0],0)
        else:
            self.assertEqual(self.out(q)[0],0)
            self.assertEqual(self.apply(q)[0],0)
        return q

    def advance(self):
        for role in ('story','screenplay','script_doctor','direction'):
            self.pass_through(role)

    def test_modes_ready_and_never_self_review(self):
        a=self.cfg();a['workers']['critic']=a['workers']['camera']
        write(self.packet,a)
        code,out=self.cmd('studio','--action','init','--input',str(self.packet))
        self.assertEqual(code,2);self.assertIn('independent reviewers',out)
        f=self.cfg('full',features=['dialogue','custom_world','sound'])
        self.configure(f)
        self.assertEqual(studio.status(self.ep)['ready'],['story'])
        self.assertIn('voice',studio.graph(f));self.assertIn('world',studio.graph(f))
        self.assertNotIn('performance',studio.graph(f))
        self.assertIn('voice',studio.graph(f)['sound'])

    def test_solo_never_claims_independence_and_keeps_existing_approval(self):
        self.configure(self.cfg('solo',fixture=False))
        self.assertIn('no independence',studio.status(self.ep)['mode'])
        self.assertEqual(self.ready()[0]['role'],'solo')
        studio.require_release(self.ep)
        self.assertEqual(self.cmd('plan')[0],0)
        rc,log=self.cmd('render')
        self.assertEqual(rc,2)
        self.assertIn('REVIEW_REQUIRED',log)

    def test_bad_ownership_stale_external_and_stale_field(self):
        self.configure()
        q,=self.ready('story')
        source=(self.ep/'story.md').read_bytes()
        bad=dict(file='cast.json',path='',op='set',expected=studio.expect(self.ep,'cast.json',''),value=[])
        self.assertIn('does not own',self.out(q,'proposal',changes=[bad])[1])
        patch=dict(file='story.md',path='',op='set',expected='0'*64,value='# Changed')
        self.assertIn('stale proposed value',self.out(q,'proposal',changes=[patch])[1])
        patch['expected']=studio.expect(self.ep,'story.md','')
        self.assertEqual(self.out(q,'proposal',changes=[patch])[0],0)
        self.assertEqual((self.ep/'story.md').read_bytes(),source)
        (self.ep/'story.md').write_text('manual revision')
        self.assertIn('authoritative source changed',self.apply(q)[1])
        self.assertFalse(studio.status(self.ep)['source_current'])

    def test_parallel_batch_merges_disjoint_canonical_ids(self):
        self.configure();self.advance()
        camera,anim=self.ready()
        self.assertEqual({camera['role'],anim['role']},{'camera','animation'})
        self.assertFalse(self.ready())  # exactly two assigned slots
        starts=json_read(self.ep/'treatment.json')
        row=starts['shots'][2]
        cam_loc='/shots/@biarkan/camera'
        poses_loc='/shots/@biarkan/actors'
        k=dict(file='treatment.json',op='set')
        cam=[dict(v) for v in row['camera']]
        cam[-1]['lens']+=.008
        actors=json.loads(json.dumps(row['actors']))
        actors[0]['acting'][0]['glance']+=.8
        for q,p,value in ((camera,cam_loc,cam),(anim,poses_loc,actors)):
            old=studio.expect(self.ep,k['file'],p)
            self.assertEqual(self.out(q,'proposal',changes=[dict(**k,path=p,expected=old,value=value)])[0],0)
        rc,status=self.apply(camera,anim);self.assertEqual(rc,0,status)
        shot=load(self.ep)[3]['shots'][2]
        self.assertEqual(shot['camera'],cam);self.assertEqual(shot['actors'],actors)
        self.assertEqual(studio.status(self.ep)['ready'],['editor'])
        with self.assertRaisesRegex(ValueError,'overlapping proposals'):
            studio.reject_overlap([dict(file='treatment.json',path='/shots/@biarkan/actors'),
                                   dict(file='treatment.json',path='/shots/@biarkan/actors/@nini/acting')])

    def test_rejection_routes_and_stops_at_revision_cap(self):
        self.configure(self.cfg(cap=1))
        q0=self.pass_through('story');self.pass_through('screenplay')
        note=dict(route='screenplay',file='screenplay.json',path='/brief/premise',
                  problem='The scenario is described before the audience sees the initial event.',
                  repair='Write the first sensory clue as a visible event instead of a recap.',
                  verify='Review earlier action, the listening interval and the revised premise.')
        for i in range(2):
            q,=self.ready('script_doctor')
            code,out=self.out(q,'review',decision='revise',findings=[note]);self.assertEqual(code,0,out)
            s=studio.status(self.ep)
            if i==0:
                self.assertEqual(s['ready'],['screenplay'])
                reissued,=self.ready('screenplay')
                self.assertEqual(reissued['repair_requests'][0]['review_job'],q['job'])
                write(self.packet,dict(schema_version=1,job=reissued['job'],role='screenplay',worker=reissued['worker'],
                      source_hash=reissued['source_hash'],kind='handoff',summary='A synthetic test only, not a creative revision.',
                      provenance=dict(kind='fixture',session='test_'+q['worker'])))
                rc,log=self.cmd('studio','--action','submit','--by',reissued['worker'],'--input',str(self.packet))
                self.assertEqual(rc,2);self.assertIn('cannot cross',log)
                self.assertEqual(self.out(reissued)[0],0)
                self.assertEqual(self.apply(reissued)[0],0)
            else:
                self.assertEqual(s['roles']['screenplay']['status'],'escalated')
                self.assertFalse(s['ready'])
        self.assertEqual(studio.status(self.ep)['roles']['story']['job'],q0['job'])
        with self.assertRaisesRegex(ValueError,'fixture histories'):
            studio.require_release(self.ep)

    def test_deleting_studio_journal_does_not_disable_persistent_gate(self):
        self.configure()
        (self.ep/'build/studio/config.json').unlink()
        self.assertTrue(studio.active(self.ep))
        with self.assertRaisesRegex(ValueError,'regular local JSON'):
            studio.require_release(self.ep)


    def test_picture_checkpoint_calls_the_real_script_gate(self):
        self.configure()
        status,log=self.cmd('plan')
        self.assertEqual(status,0,log)
        with self.assertRaisesRegex(ValueError,'REVIEW_REQUIRED'):
            studio.picture(self.ep)


    def test_fallback_world_owner_only_when_there_is_no_world_department(self):
        core=self.cfg()
        full=self.cfg('full',features=['custom_world','custom_cast'])
        self.assertIn('worlds.json',studio.sections(core,'direction'))
        self.assertIn('cast.json',studio.sections(core,'direction'))
        self.assertNotIn('worlds.json',studio.sections(full,'direction'))
        self.assertNotIn('cast.json',studio.sections(full,'direction'))
