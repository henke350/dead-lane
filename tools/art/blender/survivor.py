"""Survivor / dispatch unit 07. Run with Blender -b --factory-startup -P tools/art/blender/survivor.py -- final"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.dont_write_bytecode=True
from survivor_studio import *
models=root/'assets/models/survivor'
renders=root/'assets/renders/survivor'
sides=(-1,1)
limbs={1:[(19,6,141),(26,16,113),(13,38,127)],-1:[(-19,6,141),(-18,31,119),(4,53,129)]}
def part(model,joint,high,low,remesh=0):
    ob=model.object(joint);note('Section',joint,tri(ob))
    if remesh:
        w.parts[:]=[ob];w.fuse(remesh,4);w.parts.clear()
        for v,N in zip(ob.data.vertices,[p.normal.copy() for p in ob.data.vertices]):
            x,y,z=v.co
            a=atan2(abs(x)-11,y)
            fold=(.76*w.ga(z-52,9)+.69*w.ga(z-20,7)+.62*w.ga(z-80,8)+.4*w.ga(z-120,14))
            v.co+=N*(fold*sin(1.08*z+2.6*sin(a*2+z*.09)+sin(a*5))+.27*sin(a*8+z*.27)+.14*w.ns(x,y,z,.57))
    ob.data.transform(Matrix.Scale(.01,4))
    if tri(ob)>high:w.simplify(ob,high)
    cp=w.duplicate(ob)
    if low:
        w.simplify(cp,low)
        if not remesh:cp.data.set_sharp_from_angle(angle=1.04)
        lowparts.append((cp,joint))
    else:D.objects.remove(cp,do_unlink=True)
    full.append((ob,joint))
def tailor():
    m=Model()
    loft([(78,0,0,9,8),(83,0,0,15,12),(92,0,0,17,12),(100,0,1,16,11)],'denim',26)
    for s in sides:
        loft([(z,s*x,y,a,b) for z,x,y,a,b in [(13,12,-2,6,6),(19,12,-2,7,7),(27,12,-3,6,7),(36,12,-2,7,8),(48,11,1,6.6,7.3),(53,11,2,7,7.3),(61,11,1,7.5,8.5),(78,9,0,9,10.6),(93,8,0,8.6,10)]],'denim',28)
    part(m,'legs',4860,565,.92)
    m=Model()
    for s in sides:
        x=12*s
        for rows,k in [([(0,4.7,5.1,13.7),(.8,4.7,5.75,14),(3,4.7,5.7,14)],'coal'),
                       ([(2.8,4.7,5.6,13.9),(5.4,4.8,5.5,13.6),(7,4.2,5.1,12.7),(9,0,4.9,8.7),(14,-2,5,6.8),(19,-2,5.5,6.9)],'rubber'),
                       ([(13,-2,5.7,7),(17,-2,5.8,7.1)],'web')]:
            loft([(z,x,y,a,b) for z,y,a,b in rows],k,16,.68)
        for i in range(4):
            for j in sides:
                tube([(x+j*3,9-i,7+i*1.6),(x,10-i,8+i*1.6),(x-j*3,8-i,8.5+i*1.6)],.31,'web',5)
        for z in [44,56]:
            loft([(z+i,x-s,1,7.38,8.4) for i in (-1.6,1.6)],'coal',14)
        loft([(z,x-s,y,a,b) for z,y,a,b in [(40,7,4,1.2),(47,8,6,3.8),(54,8.2,6.2,3.3),(59,8,4,1)]],'gun',12,.58)
        box((x-s,11.4,51),(8.4,1.6,8),'blue',1.45)
        for z,h in [(69,15),(74,5)]:
            box((s*18,0,z),(5,13,h),'ink' if h>6 else 'vest',1.6)
        box((s*20.8,0,69),(1,3,11),'web')
        for j in range(6):
            box((x,15-j*3.82,.48),(10.8,1.56,.86),'rubber')
        for j in range(4):
            box((x,11.86-j*1.77,7.44+j*1.54),(7.7,1.69,.67),'web',0,(.16,0,(-1)**j*.18))
        for t in sides:
            for z in (48,54):
                rod((x-s+t*3.1,12,z),(x-s+t*3.1,12.5,z),.44,'steel',6)
    part(m,'boots',3600,289)
    m=Model()
    loft([(93,0,0,16,11),(103,0,1,16,11.8),(121,0,3,18,12),(138,0,5,21,13),(145,0,6,17,10),(151,0,7,7,7)],'denim',32)
    for s in sides:
        a,b,c=map(V,limbs[s])
        tube([a,a.lerp(b,.35),a.lerp(b,.8),b,b.lerp(c,.43),c],[8.2,8.4,6.4,6.9,6.2,4.4],'denim',20)
    part(m,'Chest',3820,319,.96)
    m=Model()
    loft([(z,0,y,a,b) for z,y,a,b in [(104,1,16,12),(110,2,18,14),(132,4,20,15),(141,5,18,14),(146,6,14,11)]],'blue',24,.64)
    loft([(z,0,1,17.4,13) for z in (96,103)],'coal',20,.68)
    for s in sides:
        tube([(s*12,15,117),(s*13,17,137),(s*13,11,146),(s*12,4,148),(s*12,-8,140),(s*12,-11,123)],3.1,'ink',8)
        x=s*20
        loft([(z,x+s*u,7,a,b) for z,u,a,b in [(130,3,7,10),(136,2,9,11.8),(144,0,9,11),(149,0,6,8),(150,0,3,5)]],'blue',18,.76)
        for z in [133,137]:
            loft([(z+j,x+s*2,7,9.3,12) for j in (0,1.35)],'ink' if z<135 else 'cyan!',16,.76)
    # Radio pack and rolled survival kit.
    box((0,-14,125),(27,15,37),'ink',3)
    box((0,-20,125),(25,9,32),'vest',2.4)
    part(m,'Chest',3200,278)
    m=Model()
    for s in sides:
        for i in range(2):
            x=s*(4+i*7.7)
            box((x,16,115),(7.2,6,16),'ink',1)
            box((x,19,119),(7,2,7),'vest',.6)
            rod((x,20,117.7),(x,20.6,117.7),.67,'brass')
        box((s*8.6,-24.4,124),(2.8,2,30),'coal',.48)
        box((s*8.6,-25.5,131),(4.1,1,4.8),'steel',.4)
        box((s*8.6,-26,131),(2,1.3,3),'coal')
        box((s*15,-14,118),(6,9,18),'web',1.4)
        box((s*15,-14,121),(6.5,10,3),'ink')
        box((s*12,18,134),(6,2.4,7),'gun',.6)
        box((s*12,19.5,134),(4,.6,2),'bone')
    rod((-14,-16,144),(14,-16,144),5.2,'web',14)
    for x in [-9,9]:rod((x-1.6,-16,144),(x+1.6,-16,144),5.55,'coal',14)
    tube([(-12,-14,139),(-14,-16,160),(-15,-18,173)],[.65,.42,.23],'gun')
    for z in [108,111,114]:box((0,-24.5,z),(18,1.25,1.4),'ink')
    for s in sides:
        for i in range(3):
            box((s*16,-4.1+i*5.2,100),(3.8,4.7,8.1),'web',.67)
            box((s*17.98,-4.1+i*5.2,101),(1,4.1,2.4),'gun')
        box((s*30.42,7,141.4),(1.2,11,6.13),'ink',.87,(0,-s*.2,0))
        for j in range(2):
            box((s*30.93,5.4+j*3,141.4),(.77,1.5,4.1),'bone',0,(.17,-s*.19,0))
    box((0,14.4,100),(8,2,5.8),'steel',.63)
    box((0,15.4,100),(5,1.2,3),'coal')
    part(m,'Chest',3250,106)
    m=Model()
    for s in sides:
        for z in (121,127):
            beam((0,-25,z+3.4),(s*6.2,-25,z),2.65,'cyan!',.95)
        beam((0,19.5,136),(s*6,19.5,133),2,'bone',1)
    part(m,'Chest',150,92)
def faceplate():
    m=Model()
    loft([(144,0,8,7.8,8),(151,0,9,8.6,8.7),(155,0,13,7.7,10),(162,0,12,9.1,10.8),(172,0,11,8.7,10),(176,0,11,6,7)],'coal',24)
    for j in range(3):
        loft([(146+j*2+t,0,8,10.4+sin(t),10.7+sin(t)) for t in (0,1.3,2.3)],'ink',18,.88)
    loft([(z,0,11,a,b) for z,a,b in [(164,11.3,12.3),(169,11.7,13.4),(174,10.6,12.4),(178,7.4,9.4),(180.2,3.7,5),(180.5,1,2)]],'blue',32,.9)
    loft([(164,0,12,11.7,14.4),(165.6,0,12,11.9,14.7),(166.2,0,12,11.3,14)],'ink',26,.88)
    loft([(166.3,0,11,11.9,13.9),(167.7,0,11,11.9,13.9)],'cyan!',26)
    for s in sides:
        x=s*10.4
        rod((x,10,160),(s*12.7,10,160),5.5,'gun',16)
        rod((s*12.6,10,160),(s*13.4,10,160),4.3,'blue',14)
        rod((s*13.4,10,160),(s*13.7,10,160),2,'coal',12)
        box((x,11,168),(3.8,12,4.6),'gun',1)
        for i in range(3):box((s*12.4,7+i*3,168),(.65,1.3,2),'steel')
    part(m,'Head',3600,304)
    m=Model()
    # Bent polycarbonate goggles, inset rubber gasket and field respirator.
    for layer,k in enumerate(['rubber','brass','lens']):
        rings=[]
        for i in range(21):
            a=(i-10)*.129
            x=(10.7-.41*layer)*sin(a);y=12.8+(11.4+.68*layer)*cos(a)
            low=156.7+2.4*w.ga(x,2)+.55*layer+.9*abs(sin(a))
            high=164.4-.35*layer
            rings.append([(x,y-1.7,low),(x,y-1.7,high),(x,y,high),(x,y+.56,high-.8),(x,y+.44,low+1),(x,y,low)])
        grid(rings,k,True,True)
    loft([(z,0,y,a,b) for z,y,a,b in [(148,19,4,3),(151,19,7,5),(156,20,7,5),(160,21,2.3,3.6)]],'gun',16,.78)
    for s in sides:
        p=V((s*5.2,21,152.6));d=V((s*.72,.75,-.24))
        for t,h,r,k in [(0,3,3.7,'coal'),(2.6,1.8,3.6,'gold'),(4.4,.75,3.55,'gun'),(5.1,.25,2.75,'coal')]:
            rod(p+d*t,p+d*(t+h),r,k,14)
        for i in range(3):
            box((s*1.36,25,151.8+i*1.34),(2.2,1,.65),'coal',.2)
        box((s*5.6,23.7,162.6),(4,.46,.48),'cyan!',0,(0,0,-s*.44))
    box((0,24,170),(6,2.4,6.7),'gun',.82,(-.22,0,0))
    box((0,25.3,170),(4,1.3,3.6),'coal',.42,(-.22,0,0))
    for j in range(2):
        box((0,26,169.5+j*1.7),(2.7,.6,.51),'steel')
    for s in sides:
        p=V((s*5.2,21,152.6));d=V((s*.72,.75,-.24))
        for u in (-1.6,-.8,0,.8,1.6):
            a=p+d*5.43+V((0,0,u))
            axis=V((.75,-.72*s,0))*(2.18-.19*u*u)
            rod(a-axis,a+axis,.205,'steel',6)
        for i in range(3):
            rod((s*6,24.6,151.6+i*.91),(s*9,24.6,151.6+i*.91),.22,'steel',6)
        for i in range(2):
            box((s*(6+i*1.6),22.48-i*1.16,170.8),(1.05,.97,4.71),'bone',0,(-.31,0,-s*.55))
    part(m,'Head',3240,202)
def weapon():
    m=Model()
    for s in sides:
        a,b,c=map(V,limbs[s])
        grip=V((10,39,127)) if s>0 else V((9,56,131))
        tube([b.lerp(c,.64),b.lerp(c,.86),c],[6.3,5.6,5.3],'ink',12)
        tube([b.lerp(c,.76),b.lerp(c,.82)],[6.35,6.12],'web',12)
        tube([c.lerp(b,.08),c,grip,grip+V((0,2,0))],[4.4,5.4,5.5,4],'rubber',12)
        for j in range(4):
            z=grip.z-3.1+2*j
            tube([(grip.x+4*s,grip.y,z),(grip.x+3*s,grip.y+4,z),(grip.x-s*1.4,grip.y+4.4,z)],1.2,'coal',7)
    part(m,'Chest',2370,115)
    m=Model()
    box((11,39,135),(6.6,21,9.6),'gun',1)
    box((11,56,136),(6,20,7.4),'coal',.8)
    box((11,24,135),(5.6,16,9),'rubber',.74)
    box((11,38,126),(4.4,5.2,13),'rubber',.7,(-.28,0,0))
    box((11,47,123.6),(4.6,7.7,18),'gun',.65,(.24,0,0))
    rod((11,65,136),(11,88,136),2.14,'steel',12)
    rod((11,79,136),(11,89,136),3.2,'gun',14)
    rod((11,88,136),(11,89.3,136),2.25,'coal',12)
    box((11,46,140.4),(4.2,37,1.6),'steel')
    box((11,38,142.3),(5.2,9,3.2),'coal',.47)
    rod((11,31,145),(11,44,145),3.7,'gun',14)
    for y in [31,43]:
        rod((11,y,145),(11,y+1.2,145),4.2,'coal',14)
    rod((11,44,145),(11,44.5,145),1.96,'amber!',14)
    for j in range(8):
        box((11,49+2*j,136),(6.55,1,7.8),'gun')
        box((11,49+2*j,141.4),(5.2,1,1),'coal')
    for y in (67,81,86):rod((11,y,136),(11,y+1.4,136),3.29,'gold',12)
    for s in sides:
        box((11+s*3.4,39,136),(1,12,2.7),'coal')
        box((11+s*3.94,39,136),(.36,7,1.3),'cyan!')
    part(m,'Chest',2260,0)
    # A dedicated weapon silhouette survives shoulder-height edge collapses.
    m=Model()
    box((11,41,135),(7,49,10),'gun')
    box((11,47,123),(5,8,18),'coal',0,(.24,0,0))
    rod((11,65,136),(11,89,136),2.6,'steel',7)
    rod((11,79,136),(11,89,136),3.49,'gun',7)
    rod((11,85,136),(11,87,136),3.62,'gold',7)
    box((11,38,142),(6,15,7),'coal')
    box((11,46,143),(5,1,5),'amber!')
    for s in sides:box((11+s*3.5,39,136),(.7,9,1.7),'cyan!')
    lowparts.append((m.object('Carbine'),'Chest'))
    lowparts[-1][0].data.transform(Matrix.Scale(.01,4))

def rigging():
    ad=D.armatures.new('Dispatch');rig=D.objects.new('Survivor',ad)
    C.scene.collection.objects.link(rig);w.active(rig);B.object.mode_set(mode='EDIT')
    def bone(name,p,q,parent=None):
        b=ad.edit_bones.new(name);b.head=V(p)*.01;b.tail=V(q)*.01
        if parent:b.parent=ad.edit_bones[parent]
    bone('Root',(0,0,0),(0,0,14))
    bone('Hips',(0,0,88),(0,0,104),'Root')
    bone('Spine',(0,0,104),(0,3,121),'Hips')
    bone('Chest',(0,3,121),(0,7,146),'Spine')
    bone('Head',(0,7,146),(0,11,176),'Chest')
    for s,side in [(1,'.R'),(-1,'.L')]:
        h=(s*9,0,88);k=(s*11,2,50);a=(s*12,-2,8)
        bone('Thigh'+side,h,k,'Hips');bone('Shin'+side,k,a,'Thigh'+side)
        bone('Foot'+side,a,(s*12,15,3),'Shin'+side)
    B.object.mode_set(mode='OBJECT')
    return rig
def bind(parts,rig,name):
    for ob,joint in parts:
        groups={b.name:ob.vertex_groups.new(name=b.name) for b in rig.data.bones}
        if joint not in ('boots','legs'):
            groups[joint].add(list(range(len(ob.data.vertices))),1,'REPLACE')
        else:
            for v,N in zip(ob.data.vertices,[p.normal.copy() for p in ob.data.vertices]):
                x,y,z=v.co;s='.R' if x>0 else '.L'
                key='Foot'+s
                for level,width,nxt in [(.108,.105,'Shin'+s),(.5,.2,'Thigh'+s),(.873,.18,'Hips')]:
                    t=w.sat((z-level)/width+.5)
                    if t<1:
                        t=t*t*(3-2*t)
                        groups[key].add([v.index],1-t,'REPLACE')
                        if t:groups[nxt].add([v.index],t,'REPLACE')
                        break
                    key=nxt
                else:groups[key].add([v.index],1,'REPLACE')
    o=w.merge([a for a,b in parts],name);o.parent=rig
    o.modifiers.new('Skin','ARMATURE').object=rig
    return o
def run(rig,high):
    s=C.scene;s.render.fps=27;s.frame_start=1;s.frame_end=17
    def turn(name,x=0,y=0,z=0):
        b=rig.pose.bones[name];q=b.bone.matrix_local.to_quaternion()
        b.rotation_quaternion=q.inverted()@Euler(tuple(map(radians,(x,y,z)))).to_quaternion()@q
        b.keyframe_insert('rotation_quaternion',frame=frame,group=name)
    for frame in range(1,18):
        t=tau*(frame-1)/16
        turn('Hips',0,1.8*sin(t),4*cos(t))
        turn('Spine',-3+1.4*cos(t*2),-1.6*sin(t),-3*cos(t))
        turn('Chest',2-.85*cos(2*t)+.64*sin(4*t),.8*sin(t),-2.6*cos(t))
        turn('Head',.6-.94*cos(2*t),.63*sin(t),1.2*cos(t))
        for phase,side in [(t,'.R'),(t+pi,'.L')]:
            bend=16+51*max(0,-sin(phase+.48))**1.55+12*max(0,sin(phase))**2
            thigh=14+33*cos(phase)
            turn('Thigh'+side,thigh)
            turn('Shin'+side,-bend)
            turn('Foot'+side,-thigh+bend-36*max(0,-sin(phase+.84))-19*max(0,-cos(phase))**2+12*max(0,cos(phase))**2)
        p=rig.pose.bones['Hips'];q=p.bone.matrix_local.to_quaternion().inverted()
        p.location=q@V((.022*sin(t),0,0))
        C.view_layer.update()
        h=min(v.co.z for v in high.evaluated_get(C.evaluated_depsgraph_get()).data.vertices)
        p.location+=q@V((0,0,-h+.001))
        p.keyframe_insert('location',frame=frame,group='Hips')
    rig.animation_data.action.name='RunShoot';s.frame_set(2)
def frames(low,ims):
    small=[]
    for im in ims:
        cp=im.copy();cp.scale(1024,1024);cp.filepath_raw=str(tmp/(im.name+'_half.png'));cp.save();cp.pack()
        small.append(cp)
    mat=material(small,'Dispatch | Crowd')
    objects=[]
    for i in range(8):
        C.scene.frame_set(1+i*2)
        me=D.meshes.new_from_object(low.evaluated_get(C.evaluated_depsgraph_get()))
        me.name='frame_'+str(i);me.materials.clear();me.materials.append(mat)
        ob=D.objects.new(me.name,me);C.scene.collection.objects.link(ob);objects.append(ob)
    doc,counts=export(objects,models/'survivor_frames.glb')
    assert len(counts)==8 and 'animations' not in doc and 'skins' not in doc and len(doc['materials'])==1
    for ob in objects:D.objects.remove(ob,do_unlink=True)
    C.scene.frame_set(2)
def gallery(high,low,mode):
    final=mode in ('final','render')
    res=1024 if final else 368
    for name,a,t in [('front',180,9),('three_quarter',143,14),('side',90,8),('back',0,23),('closeup',156,8),('lod_three_quarter',143,14)]:
        islow=name.startswith('lod')
        high.hide_render=islow;low.hide_render=not islow
        path=(renders/name if final else tmp/('survivor_'+mode+'_'+name)).with_suffix('.png')
        view(path,[low if islow else high],a,t,res,10 if final else 2,*(((0,.142,1.526),.53) if name=='closeup' else ()))
    high.hide_render=False;low.hide_render=True
def build(mode):
    reset();full.clear();lowparts.clear()
    tailor();faceplate();weapon()
    rig=rigging();high=bind(full,rig,'Dispatch 07');low=bind(lowparts,rig,'Dispatch crowd')
    note('Tris',tri(high),tri(low))
    assert tri(high)<30000 and tri(low)<2500
    size=2048 if mode=='final' else 1024
    atlas=surface([high],size,'survivor',.33)
    surface([low],size,'survivor',.33,atlas)
    note('Textured')
    run(rig,high)
    note('Animated')
    if mode=='final':
        B.wm.save_as_mainfile(filepath=str(tmp/'survivor_base.blend'))
    finish(high,low,rig,atlas,mode)
def finish(high,low,rig,atlas,mode):
    if mode=='final':
        for ob,suffix in [(high,''),(low,'_lod')]:
            doc,_=export([rig,ob],models/('survivor'+suffix+'.glb'),True)
            assert 'RunShoot' in doc['animations'][0]['name']
        frames(low,atlas[-1])
    s=studio(2,True)
    if mode=='final':
        low.hide_render=True;low.hide_set(True);w.active(rig)
        for o in s.objects:
            if o.type in ('LIGHT','CAMERA'):o.hide_set(True)
        for screen in D.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    sp=area.spaces.active;sp.region_3d.view_distance=2.85
                    sp.region_3d.view_location=(0,0,.87)
                    sp.region_3d.view_rotation=Euler((radians(77),0,radians(145))).to_quaternion()
                    sp.shading.color_type='TEXTURE';sp.overlay.show_overlays=False
        s.render.resolution_x=s.render.resolution_y=1024;s.cycles.samples=10
        s.camera.location=(2,3.8,1.8);s.camera.rotation_euler=(V((0,.12,.87))-s.camera.location).to_track_quat('-Z','Y').to_euler()
        B.wm.save_as_mainfile(filepath=str(models/'survivor.blend'))
    gallery(high,low,mode)
full=[];lowparts=[]
if __name__=='__main__':
    mode=args[0] if args else 'final'
    if mode=='resume':
        B.wm.open_mainfile(filepath=str(tmp/'survivor_base.blend'))
        w.scene=C.scene
        high=D.objects['Dispatch 07'];low=D.objects['Dispatch crowd'];rig=high.parent
        atlas=(None,None,[D.images['survivor_'+k] for k in ('color','normal','orm','glow')])
        finish(high,low,rig,atlas,'final')
    elif mode=='render':
        B.wm.open_mainfile(filepath=str(models/'survivor.blend'))
        gallery(D.objects['Dispatch 07'],D.objects['Dispatch crowd'],mode)
    else:build(mode)



