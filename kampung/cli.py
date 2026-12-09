"""Command-line contract used by both human directors and agents."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from .model import episode,load,plan,compiled,write,private_file
from .review import issues,write_report
from .render import Renderer,render_video,binaries,run
from .style import ROOT,json_read

def init(ep):
    ep.mkdir(parents=True,exist_ok=False)
    for f in (ROOT/'templates'/'empty').iterdir():
        if f.is_file():shutil.copyfile(f,ep/f.name)
    (ep/'audio').mkdir()

def build_parser():
    p=argparse.ArgumentParser(description="Kampung Senja · local portrait animation")
    sp=p.add_subparsers(dest='command',required=True)
    for cmd in ('init','demo','plan','review','stills','approve','render','validate'):
        b=sp.add_parser(cmd);b.add_argument('--episode',required=True)
        if cmd=='render':b.add_argument('--proxy',action='store_true',help="Fast 450×800 review, never marketed as native master")
        if cmd=='stills':b.add_argument('--native',action='store_true')
        if cmd=='validate':b.add_argument('--decode',action='store_true')
        if cmd=='approve':b.add_argument('--by',required=True);b.add_argument('--note',required=True)
    return p

def file_hash(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(262144),b''):h.update(chunk)
    return h.hexdigest()

def check_export(ep,compiled,project,decode):
    binaries('ffprobe','ffmpeg')
    target=private_file(ep,'final/episode.mp4')
    receipt=json_read(private_file(ep,'build/native-render.json'))
    if receipt['source_hash']!=compiled['source_hash'] or receipt['sha256']!=file_hash(target):
        raise ValueError("native output is stale or modified; re-render the reviewed plan")
    data=json.loads(run(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,'
                          'pix_fmt,sample_aspect_ratio,display_aspect_ratio,avg_frame_rate,nb_frames,duration',
                          '-of','json',str(target)]).stdout)
    video=next(s for s in data['streams'] if s['codec_type']=='video')
    good=(video['width'],video['height'],video['sample_aspect_ratio'],video['display_aspect_ratio'],
          video['codec_name'],video['pix_fmt'],video['avg_frame_rate'],int(video['nb_frames']))
    expect=(1080,1920,'1:1','9:16','h264','yuv420p',f"{project['fps']}/1",compiled['frames'])
    if good!=expect:raise ValueError(f"export mismatch got {good}, expected {expect}")
    if decode:run(['ffmpeg','-nostdin','-v','error','-i',str(target),'-f','null','-'])
    data['passed']=True;data['decode_passed']=decode;data['source_hash']=compiled['source_hash']
    write(ep/'build'/'export_qc.json',data)
    return data

def main(argv=None):
    args=build_parser().parse_args(argv)
    try:
        ep=episode(args.episode)
        if args.command=='init':
            init(ep);print(ep);return 0
        if args.command=='demo':
            from examples.demo import demo
            demo(ep);print(ep);return 0
        if args.command=='plan':
            p=plan(ep);print(f"{len(p['timeline'])} shots, {p['frames']} frames. Source fingerprint {p['source_hash'][:12]}")
            return 0
        p=compiled(ep);vals=load(ep); project,cast,worlds,treatment=vals
        if args.command=='review':
            w=issues(*vals)
            a=ep/'build'/'approval.json'
            report=write_report(ep,p,w,a.is_file() and json_read(a).get('source_hash')==p['source_hash'])
            print(json.dumps(report,ensure_ascii=False,indent=2))
        elif args.command=='stills':
            r=Renderer(project,cast,worlds);folder=ep/'build'/'stills';folder.mkdir(exist_ok=True,parents=True)
            for info,s in zip(p['timeline'],treatment['shots']):
                for i,u in enumerate((.18,.55,.82)):
                    t=s['duration']*u
                    r.frame(s,t,info['start']+t,None if args.native else (450,800)).save(folder/f"{s['id']}-{i+1}.png")
            print(folder)
        elif args.command=='approve':
            r=json_read(private_file(ep,'build/review.json'))
            if r['source_hash']!=p['source_hash']:raise ValueError("review is stale")
            if not args.by.strip() or not args.note.strip():raise ValueError("explicit reviewer name and note required")
            write(ep/'build'/'approval.json',dict(source_hash=p['source_hash'],by=args.by,note=args.note))
            print(f"Approved exact plan {p['source_hash'][:12]} as {args.by}.")
        elif args.command=='render':
            if not args.proxy:
                a=json_read(private_file(ep,'build/approval.json'))
                if a['source_hash']!=p['source_hash']:raise ValueError("approval is stale; review and approve revised sources")
                for cue in treatment.get('audio',[]):
                    if not (ep/cue['file']).is_file():raise ValueError(f"missing audio: {cue['file']}")
            output=render_video(ep,p,*vals,proxy=args.proxy)
            if not args.proxy:
                write(ep/'build'/'native-render.json',dict(source_hash=p['source_hash'],sha256=file_hash(output)))
            print(output)
        elif args.command=='validate':
            print(json.dumps(check_export(ep,p,project,args.decode),indent=2))
        return 0
    except (ValueError,RuntimeError,KeyError,FileNotFoundError,FileExistsError,subprocess.CalledProcessError) as e:
        print(f"Kampung Senja: {e}",file=sys.stderr)
        if isinstance(e,subprocess.CalledProcessError) and e.stderr:print(e.stderr[-1800:],file=sys.stderr)
        return 2
