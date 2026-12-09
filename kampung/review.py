"""Checks structural continuity, composition and text without rating artistic taste."""
import math
from .camera import Camera
from .motion import sample
from .world import World
from .captions import measure_lines
from .model import write
from .pose_checks import boundary_pose
from .poses import active,MOTIONS,pose
from .composition import anchor
from .terrain_motion import entries_through_walls
from .facing import wrap

def issues(project,cast,worlds,treat):
    warns=[]; locations={k:World(v) for k,v in worlds.items()}
    shots=treat['shots']
    def add(s,code,msg):warns.append(dict(shot=s['id'],code=code,message=msg))
    if shots[0]['type'] not in ('establish','wide'):
        add(shots[0],'OPEN_WITH_PLACE','Confirm first shot establishes the place before any close-up.')
    previous=None; on=0.
    for s in shots:
        dur=s['duration']; world=locations[s['world']]
        for cap in s.get('captions',[]):
            widths=measure_lines(cap['text'],1080)
            if len(widths)>2 or len(cap['text'])/(cap['end']-cap['start'])>project['caption_limit_cps']:
                add(s,'CAPTION_LOAD','Caption is a fast or long read; cut text or hold it longer.')
        actors={a['id']:a for a in s['actors']}
        for hc in (o for o in world.objects.values() if o['kind']=='house'):
            x,z=hc['at']; wd,dep,h=hc.get('dimensions',[3.5,2.6,2.45])
            for j in range(12):
                cx,cy,cz=Camera.at(1080,1920,s['camera'],dur*j/11).eye
                if abs(cx-x)<wd*.5+.32 and abs(cz-z)<dep*.5+.32 and cy<hc.get('rise',.15)+h+wd*.27:
                    add(s,'CAMERA_INSIDE_HOUSE',f"Camera enters {hc['id']}; edit the keyframes or place the building away from camera.")
                    break
        if previous and previous['world']==s['world'] and not s.get('continuity_reason'):
            for a in previous['actors']:
                if a['id'] in actors:
                    p,q=a['path'][-1]['at'],actors[a['id']]['path'][0]['at']
                    if math.dist(p,q)>.85:add(s,'ACTOR_JUMP',f"{a['id']} shifts {math.dist(p,q):.2f} m off-cut without a reason.")
                    ba,bb=boundary_pose(a,True),boundary_pose(actors[a['id']])
                    if ba!=bb:add(s,'POSE_JUMP',f"{a['id']} changes rest/support across the cut ({ba[0]} → {bb[0]}). Show the transition or document the ellipsis.")
                    if cast[a['id']].get('rig')=='illustrated' and math.dist(p,q)<=.85:
                        from .character_art import joints
                        h=previous['duration']; to=Camera.at(1080,1920,previous['camera'],h)
                        after=Camera.at(1080,1920,s['camera'],0.)
                        before_j,_,_=joints(world,cast[a['id']],a,h,to)
                        after_j,_,_=joints(world,cast[a['id']],actors[a['id']],0.,after)
                        change=abs(wrap(after_j['body_yaw']-before_j['body_yaw']))
                        if change>81.:
                            add(s,'BODY_HEADING_ACROSS_CUT',f"{a['id']} changes world heading {change:.0f}° across the cut. Keep the same heading for a reverse, show a turn, or write a time-ellipse reason.")
        for person in actors.values():
            for building in entries_through_walls(world,person,dur):
                add(s,'STILT_WALL_CROSSING',f"{person['id']} crosses {building} outside its doorway.")
            for a,b in zip(person['path'],person['path'][1:]):
                dt=b['t']-a['t']; speed=math.dist(a['at'],b['at'])/dt
                if speed>3.0:add(s,'FAST_GROUND_TRAVEL',f"{person['id']} moves {speed:.1f} m/s; confirm intention and contact.")
            for k in person['acting']:
                if k['act'] in ('point','call') and not k.get('target'):
                    add(s,'ACTING_TARGET',f"{person['id']} {k['act']}: specify who/what receives the gesture.")
        if s.get('focus'):
            visible=0; clipped=0
            for u in (.10,.33,.57,.83):
                t=dur*u;c=Camera.at(1080,1920,s['camera'],t)
                if s['focus'] in actors:
                    x,z=sample(actors[s['focus']]['path'],t,'at')
                    y=world.path_support((x,z))
                    tall=cast[s['focus']]['height']
                    person=actors[s['focus']]
                    if active(person,t)[0] in MOTIONS:
                        joints=pose(world,cast[s['focus']],person,t,c)
                        lo=c.point(joints['hip']);hi=c.point(joints['head'])
                    else:
                        lo=c.point((x,y,z));hi=c.point((x,y+tall,z))
                    if lo and hi and (.04*1080<hi[0]<.96*1080) and (hi[1]>=0 and lo[1]<=1920):
                        visible+=1
                    elif hi and 0<hi[0]<1080 and 0<hi[1]<1920 and s['type'] in ('medium','ots','reverse','insert','reveal'):
                        # A deliberate close shot may crop feet, not the head.
                        visible+=1;clipped+=1
                else:
                    o=world.objects[s['focus']]
                    x,z=o['at']; y=o.get('height',1.)
                    if o['kind']=='authored':
                        p=c.point(anchor(world,o,s.get('focus_part'),on+t))
                    else:
                        p=c.point(world.bell_tip(o,t) if o['kind']=='bell' else (x,y*.64,z))
                    if p and .04*1080<p[0]<.96*1080 and .035*1920<p[1]<.94*1920:visible+=1
            if visible<3:add(s,'FOCUS_NOT_FRAMED',f"Focus {s['focus']} is obscured by crop or outside the sampled projection; inspect decoded frame.")
        previous=s;on+=round(s['duration']*project['fps'])/project['fps']
    return warns

def write_report(ep,plan,warnings,reviewed=False):
    report=dict(schema_version=1,source_hash=plan['source_hash'],frames=plan['frames'],
          warnings=warnings,manual_approval=reviewed,limitations="Samples check coordinates/continuity, not semantics, occlusion, lip sync or visual taste.")
    write(ep/'build'/'review.json',report)
    out=["# Catatan review Kampung Senja","",
         "Diperiksa: urutan lokasi pembuka, fokus framing, kontak yang perlu dilihat, jalur, kontinuitas cut, dan tempo caption.",
         "Putar ulang hasil decode. Cek mata/arah tunjuk, benda yang disebut, bentuk ruang, posisi kaki, tepi portrait dan suara impor.",
         "Review otomatis tidak bisa membuktikan siapa atau apa yang terbaca oleh penonton.",""]
    out.extend(f"- {w['shot']} · {w['code']}: {w['message']}" for w in warnings)
    if not warnings:out.append("- Tidak ada peringatan dari pemeriksaan terukur.")
    (ep/'build'/'review.md').write_text('\n'.join(out)+'\n',encoding='utf-8')
    return report
