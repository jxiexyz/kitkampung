"""One optional illustrated character finish for stock, terrain, and supported poses.

The matte is an antialiased actor tile, never a frame crop. Joint positions and
furniture/terrain contacts still come from the existing authored rig.
"""
import math
from PIL import Image,ImageDraw
from . import terrain_motion,rimba_look,facing
from .poses import MOTIONS,active,pose
from .style import tint,colour

RIG='illustrated'

def add(a,b,k=1.):
    return a[0]+b[0]*k,a[1]+b[1]*k
def delta(a,b):
    return a[0]-b[0],a[1]-b[1]
def normalized(v,fallback=(0.,-1.)):
    n=math.hypot(*v)
    return (v[0]/n,v[1]/n) if n>.0001 else fallback
def mixp(a,b,t):return add(a,delta(b,a),t)
def perp(v):return -v[1],v[0]
def shade(c,other,k):return tint(c,other,k)

def rounded(points,rounds=2):
    """Chaikin corner clipping is deterministic; keep broad masses intact."""
    q=list(points)
    for _ in range(rounds):
        z=[]
        for a,b in zip(q,q[1:]+q[:1]):
            z.extend((mixp(a,b,.19),mixp(a,b,.81)))
        q=z
    return q

class Tile:
    def __init__(self,image,points,margin):
        self.image=image
        w,h=image.size
        self.left=max(0,math.floor(min(a[0] for a in points)-margin))
        self.top=max(0,math.floor(min(a[1] for a in points)-margin))
        self.right=min(w,math.ceil(max(a[0] for a in points)+margin))
        self.bottom=min(h,math.ceil(max(a[1] for a in points)+margin))
        a,b=self.right-self.left,self.bottom-self.top
        self.upscale=3 if a*b<520000 else 2
        self.ok=a>1 and b>1
        if self.ok:
            self.layer=Image.new('RGBA',(a*self.upscale,b*self.upscale),(0,0,0,0))
            self.draw=ImageDraw.Draw(self.layer)
    def xy(self,p):
        return (p[0]-self.left)*self.upscale,(p[1]-self.top)*self.upscale
    def shape(self,points,fill,edge=None,width=1,soft=2):
        seq=[self.xy(p) for p in (rounded(points,soft) if soft else points)]
        if len(seq)<3:return
        self.draw.polygon(seq,fill=fill)
        if edge and width>.28:
            self.draw.line(seq+[seq[0]],fill=edge,width=max(1,round(width*self.upscale)),joint='curve')
    def line(self,points,fill,width):
        self.draw.line([self.xy(p) for p in points],fill=fill,width=max(1,round(width*self.upscale)),joint='curve')
    def oval(self,at,u,v,rx,ry,fill,edge=None,width=1):
        pp=[]
        for i in range(30):
            r=i*math.tau/30
            pp.append(add(add(at,u,rx*math.cos(r)),v,ry*math.sin(r)))
        self.shape(pp,fill,edge,width,0)
    def paste(self):
        target=(self.right-self.left,self.bottom-self.top)
        stamp=self.layer.resize(target,Image.Resampling.LANCZOS)
        self.image.paste(stamp,(self.left,self.top),stamp)

def curve(points):return rounded(points,2)

def limb(tile,joints,radii,fill,edge,width):
    """Taper one continuous skin or clothing shape through the elbow/knee."""
    normals=[]
    for i,p in enumerate(joints):
        a=normalized(delta(p,joints[max(i-1,0)]),(0,0))
        b=normalized(delta(joints[min(i+1,len(joints)-1)],p),(0,0))
        normals.append(perp(normalized(add(a,b),normalized(a))))
    ends=([add(p,n,w) for p,n,w in zip(joints,normals,radii)] +
          [add(p,n,-w) for p,n,w in reversed(list(zip(joints,normals,radii)))])
    tile.shape(ends,fill,edge,width,1)

def hands(tile,el,wr,width,skin,ink,sw,side):
    d=normalized(delta(wr,el));n=perp(d)
    def p(a,b):return add(add(wr,d,a*width),n,b*width*side)
    tile.shape([p(-.36,-.43),p(.34,-.56),p(1.06,-.34),p(1.12,.22),
                p(.78,.56),p(.32,.48),p(.55,.84),p(.10,.75),p(-.22,.29)],skin,ink,sw,2)
    if width>=5:
        tile.line([p(.61,-.16),p(.82,-.05),p(.81,.27)],shade(skin,ink,.24),max(.45,sw*.54))

def joints(world,design,actor,t,c):
    a,event,age,_=active(actor,t)
    ori=facing.rig_state(actor,t,c)
    m=pose(world,design,actor,t,c,forward=facing.to_vector(ori['body'])) if a in MOTIONS else terrain_motion.pose(world,design,actor,t,c,orientation=ori)
    if a in MOTIONS:
        # An occupied seat or bed owns the rig plane, regardless of camera or hint.
        actual=facing.wrap(facing.from_vector(m['f'][0],m['f'][2]))
        ori['body']=actual;ori['head']=facing.wrap(actual+ori['offset'])
    body_theta=facing.relative(c,ori['at'],ori['body'])
    head_theta=facing.relative(c,ori['at'],ori['head'])
    m.update(body_yaw=ori['body'],head_yaw=ori['head'],body_angle=body_theta,head_angle=head_theta,
             view=facing.face_label(body_theta),head_view=facing.face_label(head_theta))
    if a=='look':
        drift=math.sin(min(max(0.,age)*3.4,math.pi*.56))*.027*design['height']
        f=facing.to_vector(ori['head'])
        x,y,z=m['head'];m['head']=(x+f[0]*drift,y+drift*.34,z+f[2]*drift)
    elif a=='hold' and a not in MOTIONS:
        from .poses import V,up,chain,mul
        h=design['height']
        for j in range(2):
            f=m['f'];r=m['r'];s=m['shoulders'][j]
            wrist=V(V(V(s,up(-h*.175)),f,.142*h),r,(-1 if j else 1)*h*.04)
            el,wr=chain(s,wrist,h*.158,h*.147,mul(f,-1))
            m['elbows'][j]=el;m['hands'][j]=wr
    return m,event,age

def shoe(tile,cam,foot,heel,sign,rx,shape_ink,sole,edge,sw):
    an=cam.point(foot);fl=cam.point((foot[0],heel,foot[2]))
    if an is None or fl is None:return
    x,y=fl;ax,ay=an
    h=max(2.,y-ay)
    toe=x+sign*rx*.31
    pp=[(x-rx*.80,y-h*.87),(ax-rx*.42,ay-h*.25),(ax+rx*.32,ay-h*.20),
        (toe+rx*.85,y-h*.53),(toe+rx*.95,y-h*.24),(toe+rx*.69,y),(x-rx*.65,y)]
    tile.shape(pp,shape_ink,edge,sw,1)
    tile.line([(x-rx*.61,y-h*.13),(toe+rx*.37,y-h*.09),(toe+rx*.65,y-h*.16)],sole,max(.42,sw*.72))

def garment_pattern(tile,pattern,quad,paint,edge,scale):
    if pattern=='plain' or scale<58:return
    a,b,c,d=quad  # paired edges: upper left/right, lower right/left
    def q(u,v):return mixp(mixp(a,d,v),mixp(b,c,v),u)
    if pattern=='dots':
        for yi in range(4):
            for xi in range(4):
                x=.18+.20*xi+(yi%2)*.020
                y=.30+yi*.155
                tile.oval(q(x,y),(1,0),(0,1),max(.51,.0049*scale),max(.47,.004*scale),shade(paint,edge,.16))
    elif pattern=='weave':
        for y in (.41,.54,.68,.82):
            tile.line([q(.19,y),q(.81,y)],shade(paint,edge,.21),max(.45,.0049*scale))
        for x in (.28,.45,.62,.74):
            tile.line([q(x,.38),q(x,.85)],shade(paint,edge,.12),max(.45,.0037*scale))

def face_prep(head,chest,scale,view,design):
    u=normalized(delta(head,chest));v=perp(u)
    mode=design.get('face_shape','oval')
    k={'oval':1.,'round':1.10,'tapered':.95}[mode]
    s={'left':-1.,'right':1.}.get(view,0.)
    def hf(x,y,mirror=False):
        return add(add(head,v,x*scale*(s if mirror and s else 1.)),u,y*scale)
    return u,v,k,s,hf

def back_hair(tile,design,hf,head,axis,side,ht,trim,ink,sw):
    hair=design['hair']
    s=side or 1.
    if hair=='long':
        outline=[(-.072,.065),(.070,.069),(.086,.018),(.094,-.063),
                 (.087,-.135),(.065,-.155),(.028,-.141),(-.015,-.158),
                 (-.073,-.147),(-.093,-.118),(-.085,-.050)]
        tile.shape([hf(x+(-.014*s if y<-.06 else 0),y) for x,y in outline],ht,ink,sw,2)
        tile.line([hf(-.066,.032),hf(-.080,-.04),hf(-.083,-.097),hf(-.064,-.131)],trim,sw*.73)
    elif hair=='tie':
        # The tail starts below the skull and tapers into loose strands.
        z=(-s if side else .46)
        tail=[(.043*z,.012),(.073*z,.001),(.095*z,-.036),(.102*z,-.081),
              (.119*z,-.117),(.081*z,-.118),(.054*z,-.077),(.056*z,-.040)]
        tile.shape([hf(x,y) for x,y in tail],ht,ink,sw,2)
        tile.line([hf(.057*z,-.031),hf(.076*z,-.037)],trim,max(.42,sw*1.4))
    elif hair=='scarf':
        wrap=[(-.072,.071),(.073,.075),(.096,.014),(.101,-.068),(.079,-.131),
              (.033,-.149),(-.069,-.132),(-.099,-.077),(-.094,-.012)]
        tile.shape([hf(x,y) for x,y in wrap],ht,ink,sw,2)
        tile.line([hf(.064,.042),hf(.081,-.025),hf(.057,-.089),hf(.022,-.109)],trim,sw*.64)

def face(tile,design,m,event,age,head,chest,scale,skin,hair,accent,ink,sw):
    view=m.get('head_view',m['view']);rear=view=='rear'
    u,v,k,s,hf=face_prep(head,chest,scale,view,design)
    cut=design['hair'];soft=shade(skin,ink,.20)
    facebase=(hair if rear else skin)
    forehead=.067*k
    if s and not rear:
        # Nose is part of the same continuous contour, with no extra triangle.
        p=[(-.062,.064),(-.021,.088),(.034,.082),(.063,.061),(.068,.038),
           (.063,.019),(.073,.004),(.080,-.007),(.076,-.016),(.061,-.022),
           (.066,-.041),(.051,-.063),(.032,-.086),(.003,-.091),(-.036,-.080),
           (-.064,-.057),(-.075,-.032),(-.077,.010)]
        tile.shape([hf(x*k,y,True) for x,y in p],facebase,ink,sw,1)
        q=hf(-.044*k,-.024,True)
        tile.oval(q,v,u,.014*scale,.019*scale,shade(skin,soft,.39))
        tile.line([hf(-.049*k,-.026,True),hf(-.043*k,-.035,True)],soft,sw*.55)
    else:
        jaw={'round':.060,'oval':.052,'tapered':.041}[design.get('face_shape','oval')]*k
        p=[(-forehead,.055),(-.047*k,.090),(-.006,.100),(.037*k,.092),(forehead,.062),
           (.077*k,.023),(.074*k,-.020),(jaw,-.070),(.022*k,-.089),(-.012*k,-.091),
           (-jaw,-.072),(-.076*k,-.021),(-.077*k,.019)]
        if not rear and cut!='scarf':
            for ear in (-1.,1.):
                q=hf(ear*.071*k,-.020)
                tile.oval(q,v,u,.0115*scale,.017*scale,soft,ink,sw*.46)
        tile.shape([hf(x,y) for x,y in p],facebase,ink,sw,2)
    shaded=shade(hair,accent,.15)
    if cut=='scarf':
        tile.shape([hf(x,y) for x,y in [(-.084,.054),(-.062,.088),(-.018,.105),
                    (.046,.096),(.077,.066),(.088,.026),(.070,.043),(.038,.055),
                    (-.010,.053),(-.065,.025),(-.087,.013)]],hair,ink,sw*.83,2)
        if rear:
            tile.shape([hf(x,y) for x,y in [(-.071,.061),(.073,.064),(.089,-.018),
                         (.087,-.089),(.044,-.125),(-.062,-.124),(-.087,-.073)]],hair,ink,sw*.79,2)
    elif rear:
        tile.shape([hf(x,y) for x,y in [(-.078,.046),(-.063,.084),(-.022,.100),(.032,.094),(.067,.068),
                     (.085,.019),(.076,-.033),(.054,-.069),(.005,-.076),(-.049,-.061),(-.073,-.048)]],hair,ink,sw*.78,2)
        tile.line([hf(-.046,.064),hf(-.063,.037),hf(-.054,-.009)],shaded,sw*.80)
        if cut=='tie':
            tile.oval(hf(.013,-.064),v,u,.019*scale,.015*scale,shade(hair,accent,.39))
    else:
        hp=[(-.077,.024),(-.078,.056),(-.045,.093),(-.013,.103),(.033,.100),(.071,.077),
            (.084,.040),(.079,.018),(.063,.031),(.051,.033),(.032,.055),(-.002,.051),(-.041,.027),(-.062,.008)]
        tile.shape([hf(x,y,bool(s)) for x,y in hp],hair,ink,sw*.75,2)
        tile.line([hf(-.058,.069,bool(s)),hf(-.034,.080,bool(s)),hf(-.006,.083,bool(s))],shaded,sw*.83)
    if rear or scale<43:return
    eye=[s*.040*k] if s else [-.031*k,.031*k]
    closed=m['closed'] or (int(event['t']*30+age*30)+design.get('blink_offset',57))%157<3
    for x in eye:
        a=hf(x-.014,.011);b=hf(x,.016);z=hf(x+.015,.012)
        lift=.023+(.006 if m['action']=='startle' else 0.)
        tile.line([hf(x-.013,lift+.004),hf(x,lift+.008),hf(x+.014,lift+.004)],shade(hair,ink,.19),max(.42,sw*.83))
        if closed:
            tile.line([a,hf(x,.008),z],shade(hair,ink,.24),max(.45,sw*.92))
        else:
            tile.shape([a,b,z,hf(x+.007,.006),hf(x-.007,.005)],shade(skin,(237,219,193),.65),shade(hair,ink,.23),sw*.66,1)
            pupil=hf(x+(s*.004 if s else .0018),.011)
            tile.oval(pupil,v,u,.0047*scale,.0062*scale,shade(hair,ink,.37))
            if scale>180:tile.oval(add(pupil,v,-.0008*scale),v,u,.00145*scale,.00145*scale,(250,237,214))
    if not s:
        tile.line([hf(.003,.000),hf(-.004,-.017),hf(.004,-.021)],soft,sw*.56)
    else:
        tile.line([hf(.062*s,-.018),hf(.054*s,-.024)],soft,sw*.60)
    c=(.031*s)
    if m['action'] in ('call','startle') and age>.12 and m['action']!='sleep':
        tile.oval(hf(c,-.044),v,u,.013*scale,.0085*scale,shade(soft,ink,.46))
    else:
        tile.line([hf(c-.013,-.048),hf(c-.002,-.051),hf(c+.013,-.046)],shade(soft,ink,.25),sw*.72)
    if scale>125:
        side=s or 1.
        cheek=shade(skin,(190,98,78),.12)
        tile.oval(hf(.043*side,-.030),v,u,.012*scale,.006*scale,cheek)

def draw(image,c,p,world,design,actor,t):
    m,event,age=joints(world,design,actor,t,c)
    hip=c.point(m['hip']);chest=c.point(m['chest']);head=c.point(m['head'])
    if None in (hip,chest,head):return
    h=m['height'];scale=c.pixels(m['hip'])*h
    if scale<7:return
    projected={k:[c.point(pos) for pos in m[k]] for k in ('hips','shoulders','hands','elbows','knees','feet')}
    if any(q is None for grp in projected.values() for q in grp):return
    tile=Tile(image,[hip,chest,head,*[q for grp in projected.values() for q in grp]],scale*.17+4.)
    if not tile.ok:return
    view=m['view'];side=view in ('left','right');rear=view=='rear'
    sign={'left':-1.,'right':1.}.get(view,0.)
    build=design.get('build',1.);fade=min(.36,max(0.,c.depth(m['hip'])-7.)*.011)
    local=lambda v:rimba_look.actor(p,shade(colour(v),p['haze'],fade))
    skin=local(design['skin']);terse=local(design['shirt']);pants=local(design['bottom'])
    trim=local(design.get('shoe','#51413b'));base=local(design['hair_color'])
    if design['hair']=='scarf':base=local(design.get('scarf_color',design['shirt']))
    line=shade(terse,p['ink'],.61);shadow=shade(skin,p['ink'],.21)
    sw=max(.35,.0047*scale);axis=normalized(delta(chest,hip));rx=perp(axis)
    def along(q,b,y):return add(add(q,rx,b*scale),axis,y*scale)
    legs=sorted((0,1),key=lambda i:c.depth(m['knees'][i]),reverse=True)
    arms=sorted((0,1),key=lambda i:c.depth(m['shoulders'][i]),reverse=True)
    garment=design['garment']
    for i in legs:
        a,b,v=[projected[name][i] for name in ('hips','knees','feet')]
        light=i==legs[-1]
        cskin=skin if light else shadow;co=pants if light else shade(pants,p['ink'],.14)
        for kind,top,last,nodes in (
            [('leg',.041,.023,[a,b,v])] if garment=='trousers' else
            [('skin',.030,.017,[a,b,v])]+([('short',.049,.037,[a,mixp(a,b,.88)])] if garment=='shorts' else [])):
            ink=shade(cskin if kind=='skin' else co,p['ink'],.52)
            radii=[top*scale*build]+([top*.82*scale*build] if len(nodes)==3 else [])+[last*scale*build]
            limb(tile,nodes,radii,cskin if kind=='skin' else co,ink,sw*.73)
        if scale>70 and garment=='trousers':
            q=mixp(a,b,.68);e=mixp(b,v,.42)
            tile.line([add(q,rx,.008*scale),add(b,rx,.010*scale),add(e,rx,.010*scale)],shade(co,terse,.16),sw*.65)
        shoe(tile,c,m['feet'][i],m['heel_y'][i],sign,scale*(.043 if side else .036),
             trim,shade(trim,terse,.24),shade(trim,p['ink'],.61),sw*.63)
    head_view=m.get('head_view',view)
    hu,hv,_,hs,hf=face_prep(head,chest,scale,head_view,design)
    back_hair(tile,design,hf,head,hu,hs,base,shade(base,terse,.22),shade(base,p['ink'],.57),sw*.77)
    body_frontal=abs(math.cos(math.radians(m['body_angle'])))
    shoulders=max((.071+.033*body_frontal)*build,
                  min(.125,math.dist(*projected['shoulders'])*.58/max(1,scale)))
    mid=(.060 if side else .071)*build
    hipw=(.065 if side else .081)*build
    def arm(i,near=False):
        a,b,v=[projected[k][i] for k in ('shoulders','elbows','hands')]
        # Pull the upper join slightly inside the shirt; the hand stays on its rig mark.
        a=mixp(a,chest,.12)
        s=skin if near else shadow
        c1=terse if near else shade(terse,p['ink'],.14)
        edge=shade(s,p['ink'],.44)
        limb(tile,[a,b,v],[.029*scale*build,.0185*scale,.013*scale],s,edge,sw*.72)
        sleeve=mixp(a,b,.51)
        limb(tile,[a,sleeve],[.033*scale,.028*scale],c1,line,sw*.64)
        d=normalized(delta(sleeve,a))
        tile.line([add(sleeve,perp(d),-.020*scale),add(sleeve,perp(d),.020*scale)],shade(c1,base,.22),sw*.63)
        hands(tile,b,v,max(1.4,.026*scale),s,edge,sw*.59,1 if near else -1)
    arm(arms[0])
    # Neck drawn through collar before the torso, instead of a detached head cutout.
    n0=along(chest,0.,-.026);n1=add(head,hu,-.073*scale)
    limb(tile,[n0,n1],[.028*scale,.024*scale],shadow,shade(shadow,p['ink'],.42),sw*.57)
    if garment=='skirt':
        ks=mixp(*projected['knees'],.5)
        hip_spread=hipw
        side_spread=.092*build if side else .112*build
        lower=add(ks,axis,-.024*scale)
        polygons=[along(hip,-hip_spread,.032),along(hip,hip_spread,.032),
                  along(lower,side_spread,0.),along(lower,side_spread*.62,-.013),
                  along(lower,-side_spread*.63,-.012),along(lower,-side_spread,0.)]
        tile.shape(polygons,pants,shade(pants,p['ink'],.60),sw*.93,2)
        for i in (-1.,1.):
            tile.line([along(hip,i*hipw*.39,.008),along(mixp(hip,lower,.53),i*hipw*.52,.004),
                       along(lower,i*side_spread*.66,.003)],shade(pants,terse,.16),sw*.64)
    poly=[along(hip,-hipw,-.019),along(hip,hipw,-.019),along(hip,mid,.079),
          along(chest,shoulders,-.025),along(chest,shoulders*.60,.027),
          along(chest,-shoulders*.59,.027),along(chest,-shoulders,-.021),along(hip,-mid,.075)]
    tile.shape(poly,terse,line,sw*.91,2)
    garment_pattern(tile,design.get('pattern','plain'),
         [along(chest,-shoulders*.76,-.005),along(chest,shoulders*.76,-.005),
          along(hip,hipw*.80,.024),along(hip,-hipw*.80,.024)],terse,base,scale)
    if view!='rear':
        tile.shape([along(chest,-.041,.026),along(chest,0.,-.052),along(chest,.039,.027),
                   along(chest,.024,.035),along(chest,0.,-.020),along(chest,-.027,.035)],shade(terse,base,.31),None,0,1)
    tile.line([along(hip,-mid*.55,.046),along(hip,-mid*.38,.069),along(hip,-mid*.34,.085)],shade(terse,base,.21),sw*.63)
    arm(arms[-1],True)
    face(tile,design,m,event,age,head,chest,scale,skin,base,terse,shade(base,p['ink'],.55),sw)
    if design.get('parts'):
        # Apply data overlays to the same pose, inside the antialiasing pass.
        from .composition import paint_actor_parts
        near,far=arms[-1],arms[0]
        anchors=dict(head=tile.xy(head),torso=tile.xy(mixp(chest,hip,.43)),
            hip=tile.xy(hip),near_hand=tile.xy(projected['hands'][near]),far_hand=tile.xy(projected['hands'][far]))
        paint_actor_parts(tile.draw,design,view,anchors,scale*tile.upscale,local)
    tile.paste()
