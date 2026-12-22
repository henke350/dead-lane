"""Deadlane infected. Shared modelling, skinning, baking and delivery helpers.
Sections and bone landmarks are authored in centimetres before mesh reduction.
"""
import sys
import mathutils
from math import *
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix, Euler
from walker_frames import export_frames, inspect_glb, verify_frames
argv=sys.argv
mode=argv[argv.index('--')+1] if '--' in argv else 'final'
# Walker has an executable module body. Never dispatch its build modes on import.
sys.argv=[argv[0],'--','library']
try:
    import walker as W
finally:
    sys.argv=argv

B,C,D=W.B,W.C,W.D
loft,strand,grid,parts,pieces=W.loft,W.strand,W.grid,W.parts,W.pieces
finish,ns,ga,sat,rand,rgb,sg=W.finish,W.ns,W.ga,W.sat,W.rand,W.rgb,W.sg
note=W.note
sides=(-1,1)
bone_suffix={1:'.L',-1:'.R'}
root=W.root
here=Path(__file__).parent


def setup(name,clip,period,skin,cloth,head,rotation,scale,arm,leg,spine,angle):
    global kind,main,frames,arms,legs,axis,models,renders,tmp,scene,brute,bloat,run,spit,glow,view_angle,head_matrix
    kind=name
    brute,bloat,run,spit=[kind==k for k in ('brute','bloater','runner','spitter')]
    glow=spit or bloat
    main,frames,arms,legs,axis,view_angle=clip,period,arm,leg,spine,-32 if run else angle
    models=root/'assets/models'/name
    renders=root/'assets/renders'/name
    tmp=here/('tmp_'+name)
    for d in (models,renders,tmp):d.mkdir(exist_ok=True,parents=True)
    W.work=tmp
    scene=W.scene
    W.palette.update(Skin=(skin,.47),Canvas=(cloth,.78),Raw=('87202c',.28),
        Lid=('62313b',.42),Nail=('483235',.32),Steel=('9c9489',.33),
        Pus=('e2ff43',.25),Bile=('76ed32',.22),Vein=('472137',.33),
        Sac=('b0c343',.29),Fat=('c5a67a',.51),Apron=('b5aa86',.67),
        Scute=('c8b499',.46),Stripe=('b6aca1',.72),Gum=('691231',.22))
    W.colors={k:rgb(v[0]) for k,v in W.palette.items()}
    head_matrix=Matrix.Translation(head)@Euler(tuple(map(radians,rotation))).to_matrix().to_4x4()@Matrix.Diagonal((*scale,1))
    W.headmat=head_matrix
    W.noise.seed_set(12+period)
    W.random.seed(37+period)


def ripple(o,amount,scale=.35):
    verts=o.data.vertices
    normals=[v.normal.copy() for v in verts]
    for v,n in zip(verts,normals):
        v.co+=n*(amount*(ns(*v.co,scale)+.45*ns(*v.co,scale*2.7)))


def blister(p,r,mat='Pus',stretch=(1,1,1),seed=0):
    x,y,z=p
    a,b,c=stretch
    def shape(x,y,z,t,i,j):
        d=r*.075*sin(t*4+seed)*sin(pi*j/10)
        return x+d*sin(t),y-d*cos(t),z+d*.36
    loft([(z-c*r*cos(t),x+.08*r*cos(t),y,a*r*sin(t),b*r*sin(t))
          for t in [.04+(pi-.08)*i/10 for i in range(11)]],mat,16,1,shape)


def skull():
    # Keep the Walker's orbital construction. Change the skull planes, wounds,
    # dental arch and the soft tissue around the bite in local coordinates.
    base=W.face
    def face(x,z):
        y=base(x,z)
        if run:return y+1.12*ga(abs(x)-4.3,1.8)*ga(z-6.5,2.1)-.5*ga(z-10,1.1)
        if brute:return y-1.6*ga(abs(x)-4.3,2.1)*ga(z-4.6,3)-.82*ga(z-14.4,1.2)
        if bloat:return y-1.7*ga(abs(x)-4.95,2)*ga(z-6,3.8)-1.2*ga(z-2,1.7)
        return y+.65*ga(z-8,1.7)*ga(x,4.6)
    W.face=face
    W.scar=lambda x,z:z-(16.5 if brute else 18.6)+(.82 if run else -.45)*(x+2)+.32*sin(x*2+frames)+.16*sin(x*8)
    def complete(*unused):
        if spit:
            # Remove the lower facial mask. Two torn dentaries surround
            # a recessed mouth that runs down into the throat reservoir.
            keep=[]
            for o in parts:
                k=o.data.materials[0].name.split(' | ')[-1]
                if k in ('Teeth','Raw') or (k=='Maw' and len(o.data.vertices)>150):
                    D.objects.remove(o,do_unlink=True)
                else:keep.append(o)
            parts[:]=keep
            for v in parts[0].data.vertices:
                x,y,z=v.co
                v.co.y+=6.5*sat((8.3-z)*.72)*sat((-y+1)/6)
            loft([(-5,0,-6,5,1.8),(-1,0,-6.8,7.3,2.2),(3,0,-6.6,7.1,2.8),
                  (6,0,-7.3,5.9,2.9),(8.2,0,-7.3,3.9,2.4)],'Maw',32,3)
            for s in sides:
                strand([(s*5.6,-4.5,9.1,1.7),(s*6.9,-6,5,1.7),
                        (s*7.7,-8.4,.4,1.6),(s*7.9,-11,-3.3,1.05),(s*6.4,-12,-6.4,.18)],'Gum',11,3)
                for i in range(6):
                    z=5.1-1.56*i
                    x=s*(6.35+.24*i)
                    y=-7.65-.67*i
                    strand([(x,y,z,.69),(x-.91*s,y-.79,z+.22,.45),
                            (x-s*rand(1.7,3.5),y-1.3,z+1.3,.04)],'Teeth',7,2)
                for i in range(5):
                    x=s*(i*.95+.34)
                    strand([(x,-10.03,7.56,.55),(x,-10.42,6.83,.48),
                            (x,-10.61,rand(4.4,6.35),.11)],'Teeth',8,2)
                strand([(s*5,-10.2,6,.22),(s*4.4,-10.94,1,.12),
                        (s*5.3,-11,-6,.43)],'Bile',6,3)
            strand([(0,-8,-4,3.8),(1,-10,-1,2.5),(.6,-10.6,1,1.8),(0,-10.7,2.6,.6)],'Gum',14,3)
        if brute:
            for i in range(6):
                x=-5+i*1.65
                z=15.4+.34*x
                strand([(x-.22,face(x,z)-.06,z-.6,.108),(x,face(x,z)-.52,z,.15),
                        (x+.27,face(x,z+.69),z+.69,.12)],'Steel',7,2)
        if bloat or spit:
            for x,z,r in [(-4,17,1.54),(-5.4,15.8,.74),(-2.6,18.3,.67),(4.9,9.7,.72)]:
                blister((x,face(x,z)+.23,z),r,'Pus' if bloat else 'Gum',(1,.7,1))
        if run:
            for s in sides:
                for i in range(3):
                    x=s*(2.45+i*.81)
                    strand([(x,face(x,6)-.45,6,.42),(x,face(x,5)-.68,5,.31),
                            (x-.2*s,face(x,4)-.63,rand(3.2,4.55),.04)],'Teeth',7,2)
        finish('Skull',11100 if brute else 10000,870 if brute else 620,head_matrix)
    W.finish=complete
    W.head()
    W.finish=finish


def arm(s,factor=1,club=False):
    a,b,c=map(V,arms[s])
    d=(b-a).normalized()
    f=(c-b).normalized()
    ref=(s,0,0)
    def limb(p,q,profile):
        strand([(*p.lerp(q,t),factor*r,factor*w) for t,r,w in profile],'Skin',26,3,ref=ref)
    limb(a,b,[(-.18,2,2),(-.08,5.3,5.2),(.08,6.8,6.47),(.26,6.23,5.76),
              (.4,4.65,4.51),(.61,5.42,4.37),(.84,3.8,3.57),(1,3.52,3.44),(1.08,2,2)])
    limb(b,c,[(-.08,2,2),(0,3.48,3.39),(.19,4.65,4.46),(.37,4.53,4.05),
              (.59,3.47,3.24),(.84,2.41,2.35),(1,2.06,2.61),(1.09,1.55,1.8)])
    for i in sides:
        for p,q,w in [(a,b,4.1),(b,c,3.2)]:
            v=(q-p).normalized()
            cross=v.cross(V(ref)).normalized()
            strand([(*(p.lerp(q,t)+(cross*(i*offset)+V(ref)*1.3)*factor),r*factor)
                    for t,offset,r in [(.09,1,.67),(.29,w*.86,1.84),(.5,w,1.45),(.8,w*.64,.61),(.96,1,.45)]],'Skin',12,3)
    if club:
        limb(b,c,[(.11,2,2),(.4,5.7,4.6),(.75,6.4,5.8),(1,5.8,6),(1.31,5.25,4.9),(1.46,2,2)])
        for i in range(4):
            x=(i-1.5)*9
            strand([(*(b.lerp(c,t)+V((x,y,0))),w) for t,y,w in
                    [(.94,-16,5.1),(1.27,-18,7.6),(1.45,-13,7.2),(1.51,-4,6.7),(1.46,5,4)]],'Skin',14,3)
        for i in range(5):
            n=V((cos(tau*i/5),sin(tau*i/5),0))
            strand([(*(b.lerp(c,t)+n*factor*h),factor*r) for t,h,r in
                    [(.16,2,1),(.48,4.6,2.1),(.93,4.95,2.63),(1.23,4.37,2.46),(1.51,2,1.1)]],'Skin',16,3)
    else:
        # Spread the distal phalanges around a tilted palm and hook the tips.
        down=(f+V((.04*s,-.32,-.25))).normalized()
        up=V((s,-.29,.1))
        side=(down.cross(up)*s).normalized()
        up=(side.cross(down)*s).normalized()
        scale=factor*(1.34 if run else 1.07 if spit else .95)
        def hp(u,v,h):return c+(side*u+down*v+up*h)*scale
        strand([(*hp(0,v,0),w*scale,h*scale) for v,w,h in [(-2,1.8,1.34),(1,2.9,1.93),(5,3.73,1.92),(8,4.13,1.43),(9,3.32,.81)]],'Skin',16,3,ref=up)
        nails=[]
        for i,l in enumerate([8.8,9.7,8.5,6.6]):
            u=(i-1.5)*1.95
            row=[]
            for t,h,r in [(-.22,0,1.03),(.03,.25,1),(.26,.64,.85),(.44,.55,.98),(.65,-.29,.75),(.86,-1.7,.81),(1,-3.59,.48)]:
                p=hp(u*(1+.86*t)+.21*sin(i)*t,8+l*t-.31*i,h*(1+.14*i))
                row.append((*p,r*scale))
            strand(row,'Skin',9,2)
            strand([(*hp(u*.37,-.3,1.5),.3*scale),(*hp(u*.71,4,1.84),.41*scale),(*hp(u,8,1.26),.37*scale)],'Skin',7,3)
            nail=[(*(V(v[:3])+up*.48*scale+down*.35*scale),r*scale) for v,r in zip(row[-3:],[.22,.62,.48])]
            nails.append(nail+[(*(p+down*.48*scale-up*scale*(3.28 if run else 1.6)),.03)])
        strand([(*hp(x,v,h),w*scale) for x,v,h,w in [(-1,1,0,1.74),(-3.7,4,-.54,1.66),(-5.8,5,-2,1.08),(-6.43,7,-3.4,1),(-6,9,-5,.43)]],'Skin',10,3)
    o=W.fuse(.39*factor,4)
    ripple(o,.24*factor,.48/factor)
    if not club:
        for nail in nails:strand(nail,'Nail',7,2)
    else:
        for i in range(11):
            a=rand(-2.3,.56)
            pos=b.lerp(c,rand(.48,1.29))+V((s*cos(a),sin(a),0))*factor*5.76
            blister(pos,rand(2.6,5.4),'Scute',(1,1,1.6),i)
    finish('arm '+str(s), (9050 if club else 6200) if brute else 4310,
           (1190 if club else 800) if brute else 432)


def trousers(size,waist,boot=False):
    hip,knee,ankle=legs[1]
    z=hip[2]
    loft([(z+h*size,0,y*size,w*waist,d*size) for h,y,w,d in
          [(-9,1,.62,8),(-4,1,.91,10),(3,0,1,11.3),(10,0,.94,10.47)]],'Canvas',42,3)
    for s in sides:
        a,b,c=map(V,legs[s])
        cuff=.72 if run else 1.71 if boot else 1.06 if s==1 else 1.34
        def at(t):
            return a.lerp(b,t) if t<1 else b.lerp(c,t-1)
        def row(t,w,d):
            x,y,z=at(t)
            return z,x,y,w*size,d*size
        def hem(x,y,z,t,i,j):
            return x,y,z+size*ga(j,3.8)*(W.distress(t,s)*2.1+2.25*sin(2*t))
        rows=[row(t,w,d) for t,w,d in [(-.14,6,8),(.11,8.35,10.7),(.27,8.58,10.24),
              (.49,7.6,8.68),(.74,6.42,7.35),(.91,6.11,7.28),(1,6.2,7.36),
              (1.19,6.87,7.56),(1.4,6.65,7.32)] if t<cuff-.08]
        rows.append(row(cuff,7.24 if run else 6.27,8.23 if run else 6.94))
        loft(rows[::-1],'Canvas',48,6,hem)
    o=W.fuse(.67*size,3)
    for v,n in zip(o.data.vertices,[v.normal.copy() for v in o.data.vertices]):
        x,y,h=v.co
        a=atan2(abs(x)-knee[0],-y)
        r=.42*sin(8*a+.11*h+sin(.4*h))+.26*sin(15*a-.19*h)
        r+=.77*(ga(h-knee[2],8*size)+ga(h-z,7*size))*sin(h*1.41/size+3*sin(3*a))
        v.co+=n*(r+.3*ns(x,y,h,.57))*size
    for p in (0,1):
        loft([(z+size*h,0,0,waist*w,size*d) for h,w,d in
            [(6+p*3,1,11.7),(6.4+p*3,1.015,11.95),(9+p*3,1,11.63)]],'Leather' if p==0 else 'Trim',38,2,e=.88)
    loft([(z+size*h,0,-12*size,3.4*size,.76*size) for h in (6,10.45)],'Steel',12,1,e=.36)
    finish('Trousers',5600 if brute else 3620,810 if brute else 393)
    for s in sides:
        a,b,c=map(V,legs[s])
        def foot(rows,k):
            loft([(z*size,c.x,c.y+y*size,w*size,d*size) for z,y,w,d in rows],k,32,3,e=.74)
        if boot:
            foot([(0,-8,5.75,14),(.48,-8,6.32,14.57),(2.76,-8,6.24,14.54),(3.1,-8,6,14)],'Sole')
            foot([(2.81,-8,6,14.3),(4,-8,6.02,14.4),(6.7,-8,5.84,14.22),(8.44,-7,5.68,13.2),
                  (11,-2.36,5.34,8.92),(16,-1,5.74,7.18),(22,-1,6.68,7.61),(24,-1,6.98,7.9)],'Leather')
            for j in (3,19,23):
                foot([(h,-8 if j==3 else -1,6.36 if j==3 else 7.07,14.65 if j==3 else 8.19) for h in [j,j+1]],'Cord' if j==3 else 'Sole')
            for j in range(4):
                strand([(*(c+V((q*4,-11.7+j*.97+abs(q)*1.12,2+1.62*j+q*.5))*size),.4*size) for q in (-1,0,1)],'Cord',6,2)
        else:
            rows=[row(t,w,d) for t,w,d in [(.41,5.49,6.46),(.65,5.41,6.62),(.89,4.23,4.91),
                  (1,4.54,5.23),(1.12,4.28,5.03),(1.32,4.78,5.86),(1.49,4.47,5.16),
                  (1.76,3.04,3.51),(1.91,2.77,3.05),(2,3.56,3.69),(2.1,3.13,3.22)]]
            loft(rows[::-1],'Skin',26,3)
            strand([(*(c+V((0,y,z))*size),w*size,h*size) for y,z,w,h in
                    [(4,-4,2,2),(1,-3,3.71,4.1),(-3,-3.3,3.64,4.13),(-9,-4,4.21,3.37),
                     (-14,-5,5.11,2.4),(-16,-5.61,4.97,1.82)]],'Skin',20,3,ref=(0,0,1))
            for i in range(5):
                strand([(*(c+V((s*(i*2-3.98),y+i*.69,z))*size),r*(1.28-.11*i)*size)
                        for y,z,r in [(-13,-5,1.23),(-17,-5.68,1),(-20,-6.27,1),(-21,-6.44,.62)]],'Skin',9,2)
            for i in sides:
                strand([(*(b.lerp(c,t)+V((i*dx,y,0))*size),r*size) for t,dx,y,r in
                        [(.11,2,1,1.1),(.28,2.66,3.11,2.95),(.48,2.23,3.3,2.21),(.79,1,2.44,.6)]],'Skin',12,3)
            ripple(W.fuse(.46*size,3),.2*size)
        finish('Foot '+str(s),2260 if brute else 1840,304 if brute else 211)


def skeleton():
    ad=D.armatures.new(kind.title()+' skeleton')
    rig=D.objects.new(kind.title(),ad)
    scene.collection.objects.link(rig)
    W.active(rig)
    B.object.mode_set(mode='EDIT')
    def chain(start,names,points):
        for name,a,b in zip(names,points,points[1:]):
            bone=ad.edit_bones.new(name)
            bone.head=V(a)*.01
            bone.tail=V(b)*.01
            if start:bone.parent=ad.edit_bones[start]
            start=name
    chain(None,['Root'],[(0,0,0),(0,0,14)])
    chain('Root',['Hips','Spine','Chest','Neck','Head'],axis)
    for s in sides:
        side=bone_suffix[s]
        a,b,c=map(V,arms[s])
        chain('Chest',[k+side for k in ('Clavicle','UpperArm','Forearm','Hand')],
              [axis[3],a,b,c,c+(c-b)*.42])
        chain('Hips',[k+side for k in ('Thigh','Shin','Foot')],legs[s]+[V(legs[s][2])+V((0,-15,-5))])
    if glow:
        chain('Chest' if spit else 'Spine',['Reservoir'],[(0,-26,103),(0,-36,125)] if spit else [(0,-9,97),(0,-14,132)])
    B.object.mode_set(mode='OBJECT')
    return rig


def bind(o,rig):
    groups={b.name:o.vertex_groups.new(name=b.name) for b in rig.data.bones}
    def chain(d,first,*knots):
        for center,width,key in knots:
            t=sat(.5+(d-center)/width)
            if t==0:return {first:1}
            if t<1:
                t=t*t*(3-2*t)
                return {first:1-t,key:t}
            first=key
        return {first:1}
    name=o.name.split('.')[0]
    for v in o.data.vertices:
        p=v.co*100
        x,y,z=p
        s=sg(x)
        side=bone_suffix[s]
        if name=='Skull':w={'Head':1}
        elif name=='Reservoir':w={'Reservoir':1}
        elif name.startswith(('arm','Manacle')):
            side=bone_suffix[int(name.split()[-1])]
            a,b,c=map(V,arms[int(name.split()[-1])])
            d=(p-b).dot(((b-a).normalized()+(c-b).normalized()).normalized())
            w=chain(d,'Clavicle'+side,(-.8*(b-a).length,(b-a).length*.5,'UpperArm'+side),
                    (0,(b-a).length*.49,'Forearm'+side))
            if d>(c-b).length*.34:
                w=chain((p-c).dot((c-b).normalized()),'Forearm'+side,(0,(c-b).length*.31,'Hand'+side))
            if name.startswith('Manacle'):w={'Forearm'+side:1}
        elif name.startswith(('Trousers','Foot')):
            a,b,c=map(V,legs[s])
            w=chain(z,'Foot'+side,(c.z,c.z*1.36,'Shin'+side),(b.z,b.z*.43,'Thigh'+side),
                    (a.z,(a.z-b.z)*.58,'Hips'))
            if name=='Trousers' and abs(x)<a.x*.6:
                q=sat(1-abs(x)/(a.x*.6))*sat((z-a.z+16)/9)
                w={k:v*(1-q) for k,v in w.items()}
                w['Hips']=w.get('Hips',0)+q
        else:
            w=chain(z,'Hips',(axis[1][2],22,'Spine'),(axis[2][2],27,'Chest'))
            if name=='Torso' and z>axis[3][2]-9:
                q=sat((-y+axis[3][1]+5)/max(10,axis[3][1]-axis[4][1]))*sat((z-axis[3][2]+9)/14)*sat((19-abs(x))/8)
                w={k:v*(1-q) for k,v in w.items()}
                w['Neck']=q
        for k,r in w.items():
            if r>0:groups[k].add([v.index],r,'REPLACE')
    o.parent=rig
    o.modifiers.new('Skin','ARMATURE').object=rig


def animate(rig,feet):
    scene.render.fps=24
    scene.frame_start=1
    scene.frame_end=frames+1
    rig.animation_data_create()
    def rot(b,x=0,y=0,z=0):
        p=rig.pose.bones[b]
        q=p.bone.matrix_local.to_quaternion()
        p.rotation_quaternion=q.inverted()@Euler(tuple(map(radians,(x,y,z)))).to_quaternion()@q
        p.keyframe_insert('rotation_quaternion',frame=frame,group=b)
    hips=rig.pose.bones['Hips']
    def move(x,y,z):
        hips.location=hips.bone.matrix_local.to_quaternion().inverted()@V((x,y,z))
        hips.keyframe_insert('location',frame=frame,group='Hips')
    for clip,length in ([(main,frames),('Spit',14)] if spit else [(main,frames)]):
        action=D.actions.new(clip)
        action.use_fake_user=True
        rig.animation_data.action=action
        for frame in range(1,length+2):
            u=(frame-1)/length
            t=tau*u
            c,h=cos(t),sin(t)
            stride=cos(2*t)
            pulse=sin(2*t-.38)
            lunge=0
            if clip=='Spit':
                lunge=(-.52*ga(u-.24,.15)+1.16*ga(u-.52,.129))*sin(pi*u)
                t=h=0
                c=stride=1
                pulse=sin(-.38)
            if run:
                rot('Hips',0,2*h,-7*c)
                rot('Spine',1+2*stride,-2*h,8*c)
                rot('Chest',2*pulse,2*h,11*cos(t-.22))
                rot('Neck',-3-1.6*stride,-2*h,-5*c)
                rot('Head',-3-1.9*pulse,3*cos(t-.28),-6*c)
                sway=.024*h
            elif brute:
                rot('Hips',0,3*h,-5*c)
                rot('Spine',2.2*stride+1.6*pulse,-3+3*h,5*c)
                rot('Chest',2.8*pulse,2.4*sin(t-.31),5.2*c)
                rot('Neck',-2-2*pulse,-1.7*h,-3*c)
                rot('Head',-3+2*stride,2.4*c,3*h)
                sway=.107*h
            elif bloat:
                rot('Hips',0,4*h,-9*c)
                rot('Spine',1.8*stride,4*h,7*c)
                rot('Chest',2*pulse,-5*sin(t-.4),5*c)
                rot('Neck',-1-2*pulse,-4*h,-2*c)
                rot('Head',1.6*stride,4*c,6*h)
                sway=.107*h
            else:
                rot('Hips',0,1.3*h,-3*c)
                rot('Spine',2*h+11*lunge,2.5*h,2*c)
                rot('Chest',2.2*c+14*lunge,-h,5*h)
                rot('Neck',-3+3*h-16*lunge,2*h,-3*c)
                rot('Head',-5+2*c-18*lunge,3*c,6*h)
                sway=.028*h
            if glow:
                p=rig.pose.bones['Reservoir']
                p.scale=(1+.024*h-.095*lunge,1+.019*h-.15*lunge,1+.044*h-.11*lunge)
                p.keyframe_insert('scale',frame=frame,group='Reservoir')
            for s in sides:
                side=bone_suffix[s]
                swing=s*cos(t-.32)
                if spit:
                    thigh=-3-4*lunge
                    bend=6+8*lunge
                    arm_angle=-6+s*6*h+21*lunge
                    elbow=-7+4*s*c
                else:
                    lift=max(0,-s*h)**1.43*(83 if run else 29 if brute else 21)
                    thigh=-s*c*(32 if run else 15 if brute else 13)-(9 if run else 5)-.49*lift
                    bend=(16 if run else 9)+lift
                    arm_angle=(39 if run else 13 if brute else 11)*swing+(7 if run else 1)
                    elbow=(-32-13*swing if run else -6+4*s*sin(t-.45))
                rot('Thigh'+side,thigh,-1.3*h)
                rot('Shin'+side,bend)
                rot('Foot'+side,-thigh-bend+(0 if spit else .39*lift))
                rot('Clavicle'+side,0,0,2*h)
                rot('UpperArm'+side,arm_angle,(-5 if run else -2)*s+1.4*c,-3*s)
                rot('Forearm'+side,elbow)
                rot('Hand'+side,6*s*sin(t-.48),4*c)
            move(sway,-.08*lunge,0)
        for frame in range(1,length+2):
            scene.frame_set(frame)
            deps=C.evaluated_depsgraph_get()
            z=min(v.co.z for o in feet for v in o.evaluated_get(deps).data.vertices)
            p=hips.bone.matrix_local.to_quaternion()@hips.location
            move(p.x,p.y,p.z-z)
        rig.animation_data.action=None
    rig.animation_data.action=D.actions[main]
    scene.frame_set(2 if not spit else 5)


def studio():
    W.studio()
    f=1.72 if brute else 1.16 if bloat else 1
    for o in scene.objects:
        if o.type=='LIGHT':
            o.location*=f
            o.data.energy*=f*f*1.14
            o.data.size*=f
            o.hide_set(True)
    scene.camera.hide_set(True)
    scene.cycles.max_bounces=2
    scene.cycles.use_adaptive_sampling=False
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.compression=20


def view(objects,tag,angle,tilt,res,out,render=True):
    cam=scene.camera
    scene.render.resolution_x=scene.render.resolution_y=res
    a=radians(angle)
    deps=C.evaluated_depsgraph_get()
    if tag=='closeup':
        rig=objects[0].find_armature()
        p=rig.pose.bones['Head']
        pt=(head_matrix@V((0,-6,9 if not spit else 5)))*.01
        target=p.matrix@p.bone.matrix_local.inverted()@pt
        dist=(1.03 if brute else .98 if bloat else 1.15 if spit else .82)
        cam.data.lens=82
    else:
        cam.data.lens=74
        coords=[]
        for o in objects:
            vs=o.evaluated_get(deps).data.vertices
            xyz=np.empty(len(vs)*3,dtype='f')
            vs.foreach_get('co',xyz)
            coords.append(xyz.reshape(-1,3))
        pts=np.vstack(coords)
        aim=V((sin(a),-cos(a),tilt)).normalized()
        basis=(-aim).to_track_quat('-Z','Y').to_matrix()
        loc=pts@np.array(basis)
        center=(loc.min(0)+loc.max(0))/2
        dist=np.max(np.max(abs(loc[:,:2]-center[:2]),axis=1)*4.84+loc[:,2]-center[2])
        target=basis@V(center)
    cam.location=target+V((sin(a),-cos(a),tilt)).normalized()*dist
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(tag+'.png'))
    if render:
        B.render.render(write_still=True)
        note('Rendered',tag)


def preview(objects):
    scene.cycles.samples=3
    angles={'draft':[('front',0,.19),('three',view_angle,.34),('side',82,.17)],
            'study':[('closeup',-8,-.05),('back',165,.28),('above',12,1.38)],
            'pose':[('front',0,.24),('side',90,.24),('above',-5,1.5)]}
    if mode=='pose':scene.frame_set(1+round(frames*.6))
    for tag,a,t in angles[mode]:
        view(objects,tag,a,t,424,tmp)


def gallery(hi,lo):
    scene.cycles.samples=6
    # Light the shadow-side claws and keep the pale pustules below clipping.
    D.objects['Storm'].data.energy*=1.28 if run or brute else 1.05
    scene.cycles.max_bounces=1
    scene.cycles.use_light_tree=True
    for tag,a,t in [('front',0,.16),('three_quarter',view_angle,.31),('side',90,.17),
                    ('back',180,.22),('closeup',-6,-.045)]:
        view([hi],tag,a,t,1024,renders)
    lo.hide_render=False
    lo.hide_set(False)
    hi.hide_render=True
    view([lo],'lod_three_quarter',view_angle,.31,1024,renders)


def pigments(k,col,x,y,z,n):
    blood=0
    if k=='Skin':
        s=sg(x)
        wrist=V(arms[s][2])
        hand=(V((x,y,z))-wrist).dot((wrist-V(arms[s][1])).normalized())
        blood=sat((hand+3)/12+.5*n)*sat((abs(x)-abs(wrist.x)*.59)/9)*sat((z-46)/15)
        if z<18:col*=.44+.5*sat(z/18)
        bruise=ga(z-legs[s][1][2],6)+ga(z-arms[s][1][2],8)*sat((abs(x)-19)/13)
        col=col.lerp(rgb('59303c'),sat(.76*bruise))
        if run:
            ribs=ga(z-132,11)*ga(abs(x)-9,6)
            col*=.77+.29*cos((z-.41*abs(x))*2)*ribs+.2*ga(z-151,7)
            blood=max(blood,ga(z-141+1.04*x,5)*ga(x-8,5)*sat(-y/10),ga(z-59,7)*ga(x+11,5))
        if brute:
            blood=max(blood,ga(x-63,22)*ga(z-253+sin(y*.19)*7,16)*(.81+.67*n),ga(x-91,36)*ga(z-102,32)*(.88+.56*n))
        if spit:
            acid=ga(x+2,11)*ga(z-107,24)*sat((-y-3)/5)
            col=col.lerp(rgb('b9d551'),sat(acid*1.6+n*.41))
        if bloat:
            col=col.lerp(rgb('793444'),sat(ga(z-161,16)*ga(abs(x)-37,13)+n*.65))
            if y>11:col*=1-.66*ga(x+2*sin(z*.13),6)*ga(z-135,32)
    if k in ('Canvas','Apron','Stripe'):
        col*=.58+.35*sat(z/79)
        blood=ga(x+legs[1][0][0],9)*ga(z-legs[1][0][2]+14,12)
        if k=='Apron':
            blood=max(ga(x+14,21)*ga(z-191,27),ga(x-22,13)*ga(z-151,24),sat((136-z)/29))
            for i in range(-4,5):
                blood=max(blood,ga(x+5*i+1.5*sin(z*.13),1.16)*sat((z-144-15*sin(i*7))/8)*sat((192-z)/12))
        if k=='Canvas' and spit:
            col=col.lerp(rgb('818d29'),sat(ga(x-4,9)*ga(z-89,12)*sat(-y/8)))
    if k=='Sac':
        # Thin membrane. Stain around the vessels, with pale windows of
        # stretched skin between them. The dark branches sit above this layer.
        if bloat:
            vessel=ga(sin(x*.136+z*.035+1.9*ns(x,y,z,.082)),.19)
            col=col.lerp(rgb('592036'),sat(vessel*(.51+.46*n)+ga(z-149,8)*.26))
        col=col.lerp(rgb('f1ef86'),ga(z-112,22)*ga(x+9,27)*.44)
        col=col.lerp(rgb('743343'),sat((abs(x)-27)/28+.22*n+ga(z-75,10)*.46))
    if k=='Raw':blood=.84
    col=col.lerp(rgb('411221'),sat(blood*1.35+.23*n))
    return col,blood


def prepare():
    W.body_paint=pigments
    for o in pieces:W.paint(o)
    W.shaders()
    for k,m in W.mats.items():
        bs=m.node_tree.nodes.get('Principled BSDF')
        if k=='Steel':bs.inputs['Metallic'].default_value=.82
        if k in ('Bile','Pus','Sac'):
            m.node_tree.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value={'Bile':1.32,'Pus':2.35,'Sac':.13}[k]


def build(model):
    if mode in ('draft','study','pose','final','bake'):
        skull()
        model()
        note('Budget',sum(len(o.data.polygons) for o in pieces),sum(o['budget'] for o in pieces))
        prepare()
        if mode in ('draft','study','pose'):
            rig=skeleton()
            for o in pieces:bind(o,rig)
            animate(rig,[o for o in pieces if o.name.startswith('Foot')])
            studio()
            preview(pieces)
            return
        bake()
        if mode=='bake':return
    deliver()



def bake():
    W.atlas()
    mats=W.mats
    work=tmp
    merge,duplicate,active=W.merge,W.duplicate,W.active
    # Keep one atlas, one bake target. No hidden copies participate in the AO rays.
    combined=merge([duplicate(o) for o in pieces],'Bake target')
    for o in pieces:o.hide_render=True
    active(combined)
    scene.render.engine='CYCLES'
    scene.cycles.samples=1
    scene.render.bake.margin_type='EXTEND'
    scene.render.bake.margin=4
    scene.render.bake.use_clear=True
    images=[]
    for typ in ['Albedo','Normal','ORM']+(['Glow'] if glow else []):
        note('Start',typ)
        im=D.images.new(kind+'_'+typ,2048,2048,alpha=False)
        if typ not in ('Albedo','Glow'):im.colorspace_settings.name='Non-Color'
        images.append(im)
        for k,m in mats.items():
            nt=m.node_tree;no=nt.nodes
            bs=no.get('Principled BSDF')
            surface=no.get('Material Output').inputs[0]
            target=no.new('ShaderNodeTexImage')
            target.image=im
            no.active=target
            target.name='Destination'
            if typ=='Normal':continue
            emit=no.new('ShaderNodeEmission')
            emit.name='Transfer'
            nt.links.new(emit.outputs[0],surface)
            src=bs.inputs['Base Color'].links[0].from_socket
            if typ=='ORM':
                combine=no.new('ShaderNodeCombineColor');combine.name='Pack'
                ao=no.new('ShaderNodeAmbientOcclusion');ao.name='Contact'
                ao.inputs['Distance'].default_value=.072
                ao.samples=7
                nt.links.new(ao.outputs['AO'],combine.inputs[0])
                nt.links.new(bs.inputs['Roughness'].links[0].from_socket,combine.inputs[1])
                combine.inputs[2].default_value=bs.inputs['Metallic'].default_value
                src=combine.outputs[0]
            if typ=='Glow':
                emit.inputs[1].default_value={'Pus':.92,'Bile':.63,'Sac':.065}.get(k,0)
            nt.links.new(src,emit.inputs[0])
        B.object.bake(type='NORMAL' if typ=='Normal' else 'EMIT')
        im.filepath_raw=str(work/(im.name+'.png'))
        im.file_format='PNG'
        im.save()
        im.pack()
        for m in mats.values():
            nt=m.node_tree
            for name in ['Transfer','Destination','Pack','Contact']:
                if nt.nodes.get(name):nt.nodes.remove(nt.nodes.get(name))
            nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],nt.nodes.get('Material Output').inputs[0])
        note('Baked',typ)
    D.objects.remove(combined,do_unlink=True)
    for o in pieces:o.hide_render=False
    for im in images:im.use_fake_user=True
    B.wm.save_as_mainfile(filepath=str(tmp/(kind+'_transfer.blend')))


def assemble():
    global scene
    B.wm.open_mainfile(filepath=str(tmp/(kind+'_transfer.blend')))
    scene=W.scene=C.scene
    C.preferences.filepaths.save_version=0
    pieces[:]=[o for o in scene.objects if o.type=='MESH']
    m=W.baked_material([D.images[kind+'_'+k] for k in ('Albedo','Normal','ORM')])
    m.name=kind.title()+' | Infected'
    nt=m.node_tree
    if glow:
        t=nt.nodes.new('ShaderNodeTexImage')
        t.image=D.images[kind+'_Glow']
        t.location=(-890,-643)
        bs=nt.nodes.get('Principled BSDF')
        nt.links.new(t.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=1.84
    nt.nodes.active=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image.name==kind+'_Albedo')
    rig=skeleton()
    crowd=[]
    for o in pieces:
        o.data.materials.clear()
        o.data.materials.append(m)
        for layer in list(o.data.color_attributes):
            o.data.color_attributes.remove(layer)
        cp=W.duplicate(o)
        budget=o['budget']
        if bloat:
            # Favour the swollen membrane and branching veins over extremities.
            if o.name=='Reservoir':budget+=377
            if o.name=='Skull':budget-=119
            if o.name.startswith('arm'):budget-=73
            if o.name.startswith('Foot'):budget-=33
        W.simplify(cp,budget)
        bind(cp,rig)
        bind(o,rig)
        crowd.append(cp)
    animate(rig,[o for o in pieces if o.name.startswith('Foot')])
    hi=W.merge(pieces,kind+'_body')
    lo=W.merge(crowd,kind+'_crowd')
    for o in (hi,lo):
        o.data.name=o.name
        o.data.materials.clear()
        o.data.materials.append(m)
        W.active(o)
        B.object.vertex_group_normalize_all(lock_active=False)
    W.refine_lod_uv(lo)
    note('Triangles',len(hi.data.polygons),len(lo.data.polygons))
    for o,suffix in [(hi,''),(lo,'_lod')]:
        W.active(rig)
        o.select_set(True)
        path=models/(kind+suffix+'.glb')
        B.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_animations=True,
            export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,
            export_vertex_color='NONE',export_tangents=True,export_image_format='AUTO',export_leaf_bone=False)
    lo.hide_render=True
    lo.hide_set(True)
    studio()
    W.active(rig)
    for screen in D.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.region_3d.view_distance=4.75 if brute else 3.2
                space.region_3d.view_location=(0,0,1.44 if brute else .9)
                space.region_3d.view_rotation=Euler((radians(77),0,radians(view_angle))).to_quaternion()
                space.shading.color_type='TEXTURE'
                space.overlay.show_overlays=False
    scene.cycles.samples=6
    view([hi],'three_quarter',view_angle,.31,1024,renders,False)
    B.wm.save_as_mainfile(filepath=str(models/(kind+'.blend')))


def review(hi,lo):
    scene.cycles.samples=3
    view([hi],'baked',view_angle,.31,432,tmp)
    hi.hide_render=True
    lo.hide_set(False)
    lo.hide_render=False
    view([lo],'distance',view_angle,.31,432,tmp)
    if spit:
        lo.find_armature().animation_data.action=D.actions['Spit']
        scene.frame_set(8)
    else:
        scene.frame_set(1+round(frames*.6))
    view([lo],'moving',-74 if spit else 14, .21 if spit else 1.24,432,tmp)


def verify():
    hashes=None
    for suffix in ('','_lod'):
        path=models/(kind+suffix+'.glb')
        count,images,doc=inspect_glb(path)
        assert count<((8000 if brute else 4000) if suffix else (60000 if brute else 40000))
        assert not hashes or hashes==images
        hashes=images
        assert {a['name'] for a in doc['animations']}==({main,'Spit'} if spit else {main})
        B.wm.read_factory_settings(use_empty=True)
        B.import_scene.gltf(filepath=str(path))
        mesh,=[o for o in C.scene.objects if o.type=='MESH' and o.find_armature()]
        rig=mesh.find_armature()
        assert rig and len(rig.data.bones)>=20
        assert max(abs(sum(g.weight for g in v.groups)-1) for v in mesh.data.vertices)<.0001
        def pose(t):
            C.scene.frame_set(round(t))
            deps=C.evaluated_depsgraph_get()
            vs=mesh.evaluated_get(deps).data.vertices
            xyz=np.empty(len(vs)*3,dtype='f')
            vs.foreach_get('co',xyz)
            return xyz.reshape(-1,3)
        for clip,duration in ([(main,frames),('Spit',14)] if spit else [(main,frames)]):
            action=next(a for a in D.actions if a.name.startswith(clip))
            rig.animation_data.action=action
            start,end=action.frame_range
            assert abs(end-start-duration)<.1
            p=pose(start)
            q=pose((start+end)/2)
            drift=np.max(abs(p-pose(end)))
            motion=np.max(abs(p-q))
            note('Verified',clip,'duration',end-start,'motion',motion,'drift',drift,'height',p[:,2].max(),'ground',p[:,2].min())
            assert motion>.02 and drift<.001
    assert inspect_glb(models/(kind+'_frames.glb'))[0]==count


def deliver():
    global scene
    if mode in ('final','assemble','check'):
        assemble()
    if mode in ('final','assemble','check','frames'):
        export_frames(kind,main)
    if mode in ('final','verify','assemble','check','audit'):
        verify()
        if mode=='verify':verify_frames(models/(kind+'_frames.glb'))
    if mode in ('final','check','render','review','audit'):
        B.wm.open_mainfile(filepath=str(models/(kind+'.blend')))
        scene=W.scene=C.scene
        assert all(im.packed_file for im in D.images if im.name.startswith(kind+'_'))
        hi,lo=D.objects[kind+'_body'],D.objects[kind+'_crowd']
        if mode in ('check','review','audit'):review(hi,lo)
        else:gallery(hi,lo)
    note('Completed',kind,mode)



