"""Original dialogue-free Studio rehearsal; it never creates crew/owner approvals."""
import argparse
from array import array

from math import sin,tau
from random import Random
import wave

from kampung.model import episode,write
from kampung.style import ROOT,json_read
from kampung.stilt_stage import Deck
from .continuity_rehearsal import box,prop
from .coverage_rehearsal import fixture as old_room
from .screenplay_stories import cast,card,beat,brief,take
from .narrative_rehearsals import scene,beat as note
from .demo import cam,pos

FPS=30
FIRST=3.
SECOND=2.6
THIRD=3.2
LAST=2.7
LENGTH=FIRST+SECOND+THIRD+LAST


def fx(folder):
    rng=Random(245)
    level=0.
    def output(name,length,waveform):
        rate=24000
        data=array('h',[round(32767*max(-.94,min(.94,waveform(i/rate)))) for i in range(round(length*rate))])
        with wave.open(str(folder/name),'wb') as w:
            w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes(data.tobytes())
    def rain(t):
        nonlocal level
        n=rng.uniform(-1,1)
        level=.82*level+.18*n
        return .029*level+.011*n
    def scrape(t):
        u=min(1.,(2.8-t)/.30)
        return max(0,u)*(.035+.022*sin(tau*2.5*t))*(rng.uniform(-1,1)+.33*sin(tau*283*t))
    def lid(t):
        u=max(0.,t-.028)
        return .18*min(1.,u/.012)*max(0.,1-u/.29)**2*(sin(tau*362*u)+.36*sin(tau*542*u))
    def drip(t):
        u=max(0.,t-.022)
        return .145*min(1.,u/.004)*max(0.,1-u/.16)**2*(sin(tau*310*u)+.24*sin(tau*870*u))
    output('rain-on-eaves.wav',LENGTH,rain)
    output('rice-and-bamboo.wav',2.80,scrape)
    output('timber-lid.wav',.37,lid)
    output('drop-on-lid.wav',.24,drip)


def fixture(tight=False):
    _,w,_,_=old_room()
    home=w['objects'][0];d=Deck.from_obj(home)
    w['objects']=[o for o in w['objects'] if o['id'] in (home['id'],'pelita_lipat','pohon_sisi','pohon_jauh')]
    def xyz(x,y,z):return list(d.point(x,d.floor+y,z))
    def at(x,z):
        x,_,z=xyz(x,0.,z);return [x,z]
    def view(t,e,k,l,a=.46):return cam(t,xyz(*e),xyz(*k),l,a)
    def polygon(id,color,p):
        return dict(id=id,kind='polygon',color=color,points=p)
    def turn(t,deg,ease='smooth'):return dict(t=t,deg=deg,ease=ease)
    table=prop('bangku_beras',at(-.04,.31),[
        box('rangka','#735039',[-.63,.735,-.28],[.63,.795,.28]),
        box('daun_kiri','#99744c',[-.60,.795,-.285],[.59,.82,.113]),
        box('daun_kanan','#805b38',[-.60,.795,.137],[.59,.819,.28]),
        *[box(f'kaki_{i}','#6a503b',[x-.043,0.,z-.04],[x+.043,.76,z+.04])
          for i,(x,z) in enumerate([(-.52,-.21),(.52,-.21),(-.52,.21),(.52,.21)])]],
        anchor=[.08,.81,.14])
    w['objects'].append(table)
    tin=prop('kaleng',at(.29,.32),[
      box('base','#6e8885',[-.145,.82,-.115],[.145,.849,.115]),
      box('front','#5e7a76',[-.145,.849,-.115],[.145,.992,-.089]),
      box('stripe','#bdb295',[-.143,.89,-.117],[.143,.917,-.102]),
      box('left','#78928c',[-.145,.849,-.088],[-.116,.994,.116]),
      box('right','#627d7b',[.116,.849,-.088],[.145,.994,.116]),
      box('back','#6a8784',[-.115,.849,.088],[.115,.99,.116]),
      box('rice_inside','#e3c99e',[-.107,.851,-.081],[.106,.869,.083]),
      dict(id='lid',kind='box',color='#9bb0aa',points=[[-.156,.996,-.124],[.156,1.018,.121]],
           pivot=[.147,.998,0.],axis='z',anchor=[0,1.014,-.072],
           turn=[turn(0.,-85),turn(6.55,-85),turn(7.12,-63),turn(7.53,-28),turn(7.69,0),turn(7.73,1.2),turn(7.81,0)])],
      anchor=[0,.955,-.105])
    w['objects'].append(tin)
    scrap=[
      box(f'scrap_{i}',co,[x,.821,z],[x+.018,.836,z+.014])
      for i,(x,z,co) in enumerate([
        (-.28,.041,'#ebd3a6'),(-.34,.094,'#e8cfa2'),(-.19,.083,'#e8d5b2'),
        (-.29,.143,'#dcc094'),(-.36,.009,'#eed6a5'),(-.24,.02,'#f1dfb5'),
        (-.335,.152,'#e4caa5'),(-.14,.11,'#e4cca6')])]
    for i,p in enumerate(scrap):
        px,_,pz=p['points'][0]
        p.update(pivot=[px-.069,.830,pz-.139],axis='y',
                 turn=[turn(0.,0.),turn(3.29+i*.045,0.,'linear'),turn(4.10+i*.06,28+i*3)])
    w['objects'].append(prop('beras_lepas',at(-.04,.31),scrap,anchor=[-.245,.827,.096]))
    outline=[[-.488,.829,-.092],[-.441,.831,-.071],[-.367,.830,-.057],
              [-.313,.828,-.076],[-.241,.832,-.051],[-.175,.832,-.016],
              [-.215,.832,.009],[-.278,.828,.003],[-.334,.829,-.007],
              [-.382,.832,-.011],[-.414,.830,-.031],[-.459,.828,-.046]]
    shape=polygon('wet_patch','#5f6d65',outline)
    sheen=polygon('light_catches','#aab0a0',[[-.405,.834,-.055],[-.365,.834,-.036],
          [-.317,.834,-.033],[-.271,.834,-.017],[-.228,.834,-.012],[-.255,.834,-.026],
          [-.299,.834,-.043],[-.355,.834,-.047]])
    glint=dict(id='tiny_glint',kind='line',stroke=.007,color='#c7bba0',
               points=[[-.218,.835,-.006],[-.197,.835,-.001]])
    runoff=[{**part,'pivot':[-.40,.833,-.11],'axis':'y','turn':[
          turn(0.,-143),turn(3.10,-143),turn(4.27,-12),turn(5.55,13)]}
          for part in (shape,sheen,glint)]
    w['objects'].append(prop('air_limpah',at(-.04,.31),runoff,anchor=[-.30,.835,.014]))
    scoop=prop('centong',at(-.15,.25),[
        box('gagang','#ba9764',[-.035,.097,-.052],[.035,.126,.17]),
        polygon('takik','#d4ac76',[[-.092,.01,-.145],[.072,.01,-.145],[.098,.031,-.018],
                             [.034,.099,.033],[-.033,.099,.033],[-.095,.04,-.032]])],
        anchor=[0,.09,.11])
    w['objects'].append(scoop)
    w['setting']=dict(context='custom',landmark='bangku_beras',cues=['kaleng','pelita_lipat'])
    people=[cast('nisa','Nisa','#748673','tie',1.48,'oval','teen')]
    nisa=lambda moves,heads=None:dict(id='nisa',path=[pos(0,*at(.10,.59))],heading=168.,contact='terrain',
        acting=[dict(t=t,act=k,face='front') for t,k in moves],**({'head_keys':[dict(t=t,yaw=v,ease='smooth') for t,v in heads]} if heads else {}))
    a=nisa([(0.,'idle'),(2.30,'look')],[(0.,4.),(2.10,4.),(2.61,21.)])
    b=nisa([(0.,'look')],[(0.,21.),(.5,21.)])
    c=nisa([(0.,'look')],[(0.,21.),(.44,21.),(1.14,-8.)])
    def stroke(hand,start,touch,hold,end,p):
        return dict(hand=hand,start=start,touch=touch,hold=hold,end=end,at=xyz(*p))
    c['gestures']=[stroke('left',.84,1.26,1.39,1.61,(.408,1.143,.248)),
                   stroke('left',1.76,2.05,2.18,2.53,(.293,1.025,.249))]
    e=nisa([(0.,'look')],[(0.,-8.),(.5,-8.)])
    def coverage(role,k,id,reason,part=None):
        return dict(purpose=role,watch={**dict(kind=k,id=id),**(dict(part=part) if part else {})},reason=reason)
    shots=[
        take(w,'scoop','Nisa is already moving a bamboo scoop','medium',FIRST,[a],
          [view(0,(-.61,1.32,-1.10),(.02,1.02,.69),.61)],'nisa',
          coverage=coverage('action','actor','nisa','First picture already has the scoop moving; frame the tool, person and tin as one relationship.')),
        take(w,'runoff','Show the material clue in the same geography','insert',SECOND,[b],
          [view(0,(-.22,1.16,-.25),(-.27,.832,.39),.52 if tight else .43)],'beras_lepas',
          coverage=coverage('detail','prop','beras_lepas','Lock to the board edge; damp grains and the water should read together in portrait.')),
        take(w,'lid','The damp rice stays out; close the dry tin','medium',THIRD,[c],
          [view(0,(.70,1.44,-.91),(.12,1.01,.54),.72)],'nisa',
          coverage=coverage('action','actor','nisa','Watch Nisa change attention and cover the dry tin instead of attempting a contaminated rescue.')),
        take(w,'drop','A small drop lands on the now-shut lid','insert',LAST,[e],
          [view(0,(.52,1.44,-.27),(.28,1.005,.28),.59)],'kaleng',
          coverage=coverage('hold','prop','kaleng','End with the dry tin protected, then hold; no narrator or title resets the room.')),
    ]
    strokes=[(0.,-.19,.77,.27),(.57,.075,.78,.29),(1.04,-.15,.77,.27),
            (1.57,.087,.79,.29),(2.12,-.12,.77,.27),(2.59,.084,.79,.29),(2.8,.08,.79,.29)]
    keys=[dict(shot='scoop',t=round(t*FPS)/FPS,at=xyz(x,y,z),holder={'actor':'nisa','hand':'right','grip':'pegangan'},
               ease='linear' if i<=1 else 'smooth') for i,(t,x,y,z) in enumerate(strokes)]
    t=dict(shots=shots,audio=[
        dict(file='audio/rain-on-eaves.wav',role='ambience',start=0,duration=LENGTH,gain=-2.0),
        dict(file='audio/rice-and-bamboo.wav',role='fx',start=0,duration=2.8,gain=-1.0),
        dict(file='audio/timber-lid.wav',role='fx',start=7.67,duration=.37,gain=-1.1),
        dict(file='audio/drop-on-lid.wav',role='fx',start=9.64,duration=.24,gain=0.0)],
        continuity=dict(props=[dict(world=w['id'],prop='centong',
            grips=[dict(id='pegangan',at=[-.013,.111,.145])],keys=keys)]))
    # One distinct wet bead above the cavity, not overlapping the lid edge.
    w['objects'].append(rain_bead(at(.27,.31)))
    return people,w,t


def rain_bead(where):
    # A long radius makes the animated fall approximately vertical: only ~6cm
    # lateral drift over ~0.6m, landing within the same tin lid.
    pts=[[-.001,1.626,-.023],[-.011,1.604,-.023],[-.011,1.595,-.023],
         [.000,1.588,-.023],[.011,1.595,-.023],[.011,1.605,-.023]]
    keys=[dict(t=0.,deg=0.),dict(t=9.39,deg=0.),
          dict(t=9.65,deg=12.75,ease='linear'),dict(t=9.685,deg=12.88,ease='linear'),
          dict(t=9.95,deg=13.35,ease='smooth')]
    return prop('tetes',where,[dict(id='drop',kind='polygon',color='#cdd8ca',points=pts,
            pivot=[2.63,1.608,-.023],axis='z',turn=keys)],anchor=[0,1.605,-.022])

def sources(people,w,t):
    Q='kering'
    b=[beat('beras',0,[],'Nisa sudah menakar beras memakai centong bambu.',
            'Ia punya sesuatu untuk dilindungi.','body','scoop',.70,'actor','nisa',opens=[Q]),
       beat('air',3,['beras'],'Beras yang lepas bergerak bersama kilap air di papan.',
            'Nisa tahu yang di papan sudah kena air.','image','runoff',1.65,'prop','beras_lepas',set_up=[Q]),
       beat('tutup',6,['air'],'Nisa menutup kaleng kering, bukan memasukkan remah basah.',
            'Beras yang masih kering dipisahkan dari air.','body','lid',1.85,'actor','nisa',
            choice='Jangan masukkan beras basah.',cost='Beras yang telanjur basah harus disisihkan.'),
       beat('tetes',9,['tutup'],'Satu tetes jatuh ke atas tutup yang sudah rapat.',
            'Gambar mengonfirmasi bahwa kalengnya terlindungi.','image','drop',1.12,'prop','kaleng',
            closes=[dict(question=Q,outcome='Beras kering tertutup tepat sebelum tetes mengenai kaleng.')])]
    script=dict(schema_version=1,
         brief=brief('Tutup Kaleng','Beras kering terancam percikan hujan dari tepi meja.',
          'Penonton klip cerita lingkungan','Benda sehari-hari bisa menuntun pilihan','Terkejut kecil, lalu lega',
          'Meja kayu di rumah kampung saat hujan malam','Nisa melihat air setelah ia mendengar hujan.',
          'Jaga beras yang belum kena air.','Jika terlambat, isi kaleng ikut basah.',
          LENGTH,'drama','visual',['setup_conflict_resolution'],'Yang di papan tidak sama dengan yang perlu diselamatkan.',
          'definitive',['rumah','hujan','prop','performa'],'Tetes tinggal di atas tutup kaleng.'),
         narration=dict(mode='none'),
         characters=[card('nisa','Nisa','Biasanya menakar beras sebelum gelap.','Teliti saat bekerja.',
          'Lindungi beras yang belum basah.','Kaleng ikut kena air.','Kerja sendiri dekat hujan.',
          'Ia harus melepas beras jatuh untuk menjaga sisanya.','Diam; mata dan tangan membawa cerita.',
          'Berhenti menakar untuk memilih yang harus dilindungi.')],
         facts=[],states=[],questions=[dict(id=Q,kind='central',question='Apa yang bisa diselamatkan dari air?',ending='answer')],
         scenes=[dict(id='meja_sore',world=w['id'],clock=0.,time_of_day='Sore hujan',
              cast=['nisa'],objective='Takaran yang masih kering masuk kaleng lalu terlindungi.',conflict='Air mendekati beras.',
              emotion='Rutin, sadar, lalu tenang',entry_cut='hard',shots=[s['id'] for s in t['shots']],beats=b)],cues=[])
    n=dict(schema_version=1,language='id-ID',
         opening=dict(mode='cold_open',reason='First-frame visual action explains the place and what the water can take.',evidence='beras'),
         scenes=[scene('meja_sore','Ikut mengukur lalu sadari bahaya praktis.',
          [('nisa','Simpan bagian beras yang kering.')],'Tugas menakar biasa.','Beras kering perlu dilindungi.',
          'Biarkan bunyi tetes menyelesaikan keputusan tanpa penjelasan.','limited','nisa',
          start=dict(mode='active',reason='Ia sudah menakar sebelum kamera datang.',work_track='scoop_track'))],
         beats=[note(k,lead,why,phase) for k,lead,why,phase in [
            ('beras','action','Tunjukkan tangan dan centong sudah bergerak.','orientation'),
            ('air','visual','Beras lembap dan kilap air bersebelahan; jangan beri petunjuk lewat VO.','discovery'),
            ('tutup','action','Keputusan adalah menyimpan yang kering, bukan mengembalikan yang basah.','reaction'),
            ('tetes','visual','Tetes membuktikan manfaat tutup yang sudah rapat.','resolution')]],
         lines=[],voices=[],
         causality=dict(drivers=[dict(beat='tutup',actor='nisa',presentation='witnessed',result='choice',
           routine='Nisa menakar beras di meja yang sama menjelang malam.',
           why_now='Beras di papan tergeser dan nampak basah; yang di dalam kaleng belum tersentuh.',
           trigger=dict(beat='air',channel='picture'),consequences_in=['tetes'])],topics=[],topic_bridges=[]),
         living={'holds':[],'events':[],'tracks':[{'id':'scoop_track','actor':'nisa','lane':'right_hand','role':'primary',
                  'from':{'shot':'scoop','t':0.},'to':{'shot':'scoop','t':2.79},
                  'intent':'Centong dan pergelangan tangan bergerak dari frame awal sesuai pekerjaan yang berlangsung.'}]})
    return script,n


def author(ep, *, base_camera=True):
    people,w,t=fixture(not base_camera)
    script,n=sources(people,w,t)
    p=json_read(ep/'project.json')
    p.update(palette='late_dusk',fps=FPS,captions='off',script_gate='cinematic',script_causality=True,
             living_scene=True,opening_gate=True,scene_start_gate=True)
    for a,b in [('project',p),('cast',people),('worlds',[w]),('treatment',t),('screenplay',script),('narrative',n)]:
        write(ep/(a+'.json'),b)
    fx(ep/'audio')
    (ep/'story.md').write_text('# Tutup Kaleng\n\nNisa sedang menakar beras. Air menggeser beras yang jatuh. Ia menutup kaleng agar sisanya kering.\n',encoding='utf8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--episode',required=True)
    e=episode(p.parse_args().episode)
    if (e/'story.md').read_text()!=(ROOT/'templates/empty/story.md').read_text():
        raise ValueError('Run init --living on a fresh episode; do not overwrite another story.')
    author(e)
