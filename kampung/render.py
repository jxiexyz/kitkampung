"""Native portrait frames, deterministic shot time, and separate FFmpeg delivery."""
import math
from pathlib import Path
import shutil
import subprocess
from PIL import Image,ImageDraw
from .actor import paint_actor,state
from .camera import Camera
from .motion import clamp
from .style import grade,sky,palette
from .world import World
from .captions import paint,srt

class Renderer:
    def __init__(self,project,cast,worlds):
        self.project=project;self.cast=cast
        self.worlds={k:World(w) for k,w in worlds.items()}
        names={project['palette'],'magrib','late_dusk'}
        self.palettes={name:palette(name) for name in names}
    def frame(self,shot,t,elapsed, size=None, subtitles=True):
        w,h=size or (self.project['width'],self.project['height'])
        p=self.palettes[shot.get('palette',self.project['palette'])]
        c=Camera.at(w,h,shot['camera'],t)
        world=self.worlds[shot['world']]
        wind=shot.get('wind',world.data.get('wind',0.))
        if shot['type']=='black':
            img=Image.new('RGB',(w,h),'#141018')
        else:
            img=sky(w,h,p,c.horizon,c.basis[0])
            d=world.landscape(img,c,p,elapsed,wind)
            objects=[]
            for ob in world.objects.values():
                x,z=ob['at']
                objects.append((c.depth((x,0,z)),0,ob))
            for actor in shot['actors']:
                (x,z),*_ = state(actor,t)
                objects.append((c.depth((x,0,z)),1,actor))
            for _,kind,v in sorted(objects,key=lambda v:v[0],reverse=True):
                if kind:paint_actor(d,c,p,world,self.cast[v['id']],v,t)
                else:world.paint_object(d,c,p,v,elapsed,wind)
            img=grade(img,p)
        edge=min(.58,shot['duration']*.25)
        cut=shot.get('cut')
        if cut=='fade_to_black' and t>shot['duration']-edge:
            img=Image.blend(img,Image.new("RGB",img.size,'#141018'),clamp((t-shot['duration']+edge)/edge))
        elif cut=='fade_from_black' and t<edge:
            img=Image.blend(img,Image.new("RGB",img.size,'#141018'),1-clamp(t/edge))
        if subtitles and self.project['captions']=='burn':
            paint(img,shot.get('captions',[]),t)
        return img

def binaries(*spec):
    for name in spec:
        if shutil.which(name) is None:raise RuntimeError(f"install {name} first (FFmpeg tools)")
def run(cmd,cwd=None):
    return subprocess.run(cmd,cwd=cwd,text=True,capture_output=True,check=True)

def render_video(ep,plan,project,cast,worlds,treat,proxy=False):
    binaries('ffmpeg','ffprobe')
    r=Renderer(project,cast,worlds); out=ep/'final';out.mkdir(exist_ok=True)
    fps=plan['fps']; w,h=(450,800) if proxy else (1080,1920)
    partial=out/('preview.video.mp4' if proxy else 'episode.video.mp4')
    target=out/('preview.mp4' if proxy else 'episode.mp4')
    # Raw stream directly into encoder. One honest native render, never a proxy upscale.
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
        '-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0','-an','-vf','setsar=1',
        '-c:v','libx264','-threads','3','-preset','fast','-crf','17' if not proxy else '21',
        '-pix_fmt','yuv420p','-movflags','+faststart',str(partial)]
    process=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for row,s in zip(plan['timeline'],treat['shots']):
            for frame in range(row['frames']):
                time=frame/fps
                process.stdin.write(r.frame(s,time,row['start']+time,(w,h)).tobytes())
            print(f"Rendered {s['id']} ({row['frames']} frames)",flush=True)
        process.stdin.close()
        if process.wait():raise RuntimeError("ffmpeg video encoding failed")
    except BaseException:
        if process.poll() is None:process.kill()
        process.wait();partial.unlink(missing_ok=True)
        raise
    try:
        mix_external(ep,partial,target,treat.get('audio',[]),plan['frames']/fps)
    finally:
        partial.unlink(missing_ok=True)
    srt(out/'captions.srt',plan,treat['shots'],project['captions']!='off')
    return target

def mix_external(ep,video,target,cues,length):
    if not cues:
        video.replace(target);return
    inputs=[]; fx=[];labels=[]
    for i,c in enumerate(cues,1):
        path=ep/c['file']
        import json
        probe=json.loads(run(['ffprobe','-v','error','-select_streams','a:0','-show_entries',
           'stream=duration:format=duration','-of','json',str(path)]).stdout)
        if not probe.get('streams'):raise ValueError(f"no audio track: {c['file']}")
        raw=probe['streams'][0].get('duration') or probe.get('format',{}).get('duration')
        trim=c.get('trim',0.)
        avail=float(raw)-trim if raw not in (None,'N/A') else length
        desired=c.get('duration',length-c['start'])
        if c.get('duration') and desired>avail+.035:raise ValueError(f"audio cue longer than source: {c['file']}")
        dur=min(length-c['start'],desired,avail)
        if dur<=0:raise ValueError(f"no audible time after trim: {c['file']}")
        if c.get('fade_in',0)+c.get('fade_out',0)>dur:raise ValueError(f"audio fades exceed source: {c['file']}")
        inputs+=['-i',str(path)]
        chain=f'[{i}:a]atrim=start={trim:.6f}:duration={dur:.6f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={c.get("gain",-6):.2f}dB'
        if c.get('fade_in',0):chain+=f",afade=t=in:st=0:d={c['fade_in']:.6f}"
        if c.get('fade_out',0):chain+=f",afade=t=out:st={dur-c['fade_out']:.6f}:d={c['fade_out']:.6f}"
        chain+=f",adelay={round(c['start']*1000)}:all=1[a{i}]"
        fx.append(chain);labels.append(f"[a{i}]")
    fx.append(''.join(labels)+f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.90:level=0:latency=1,apad,atrim=duration={length:.6f}[mix]")
    tmp=target.with_name(target.stem+".mixing.mp4")
    try:
        run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(video),*inputs,
         '-filter_complex',';'.join(fx),'-map','0:v:0','-map','[mix]','-c:v','copy',
         '-c:a','aac','-b:a','160k','-movflags','+faststart',str(tmp)])
        tmp.replace(target)
    finally:
        tmp.unlink(missing_ok=True)
