"""Boss production utilities. Uses the project Walker's anatomy and surfacing tools."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder))
asset=Path(sys.argv[sys.argv.index('-P')+1] if '-P' in sys.argv else sys.argv[sys.argv.index('--python')+1]).stem
task=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'final'
if '--' in sys.argv:sys.argv[sys.argv.index('--')+1]='boss'
else:sys.argv.extend(['--','boss'])
import walker as w
from walker import *
mode=task
models=root/'assets/models'/asset
renders=root/'assets/renders'/asset
work=folder/('tmp_'+asset)
for d in (models,renders,work):d.mkdir(parents=True,exist_ok=True)
W=asset=='warden'
M=asset=='brood'
G=asset=='colossus'
height=6 if W else 6.5 if M else 9
scale=height/180
random.seed(43 if W else 74 if M else 157)
sides=[-1,1]
palette.update({'Plate':('394e60',.43),'Enamel':('233343',.36),'Rim':('84939b',.36),
 'Steel':('63696b',.37),'Black':('17191c',.66),'Canvas':('343e49',.78),'Ochre':('e5932a',.51),
 'Glass':('42667a',.17),'Edge':('b1d6dd',.23),'Tape':('e5dfc5',.5),'Rust':('9f4b29',.61),
 'Skin':('ac9983' if W else '988d78' if M else '928579',.5),
 'Bone':('cfb991',.45),'Fat':('b47954',.39),'Wet':('8a3026',.25),'Vein':('543031',.34),
 'Horn':('49322b',.43),'Egg':('fda528',.235),'Pupa':('692e12',.35),'Concrete':('87847c',.89),
 'Scab':('51201e',.43),'Teeth':('eddaae',.36),'Muscle':('954c40',.39)})
colors.update({k:rgb(v[0]) for k,v in palette.items()})
metals={'Plate':.52,'Enamel':.4,'Rim':.85,'Steel':.75,'Rust':.57}
def rot(x=0,y=0,z=0):return Euler(tuple(map(radians,(x,y,z)))).to_matrix().to_4x4()
def tr(p):return Matrix.Translation(p)
def stretch(x,y,z):return Matrix.Diagonal((x,y,z,1))
def end(name,budget,bind,tx=None,flat=False):
    o=finish(name,budget,0,tx)
    o['bind']=bind
    if flat:
        me=o.data
        bm=bmesh.new();bm.from_mesh(me)
        for e in bm.edges:
            if e.is_manifold and e.calc_face_angle()>radians(41):e.smooth=False
        bm.to_mesh(me);bm.free()
    return o
def bulb(p,r,k='Skin',n=16,m=10,e=1,angle=None):
    if type(r) in (float,int):r=(r,r,r)
    x,y,z=p;a,b,c=r
    o=loft([(z+c*power(sin(t),e),x,y,a*f,b*f) for i in range(m+1) for t in [(i/m-.5)*3.11] for f in [power(cos(t),e)]],k,n,1,e=e)
    if angle:o.data.transform(tr(p)@rot(*angle)@tr(-V(p)))
    return o
def box(p,d,k,bevel=.35,angle=(0,0,0)):
    x,y,z=p;a,b,c=[q*.5 for q in d]
    v=[(u*a,t*b,h*c) for h in [-1,1] for u,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    o=mesh(v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],k)
    if bevel:
        bm=bmesh.new();bm.from_mesh(o.data)
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(bevel,min(d)*.39),segments=1)
        bm.to_mesh(o.data);bm.free()
    o.data.transform(tr(p)@rot(*angle))
    return o
def tube(rows,k='Skin',n=8,steps=2):return strand(rows,k,n,steps)
def pin(p,q,r,k='Steel',n=10):return strand([(*p,r),(*q,r)],k,n,1)
def transform_parts(tx,start=0):
    for o in parts[start:]:o.data.transform(tx)
def unify(vox,detail=.45,it=5):
    o=fuse(vox,it)
    if detail:
        me=o.data
        if len(me.polygons)>95000:simplify(o,95000)
        for v,N in zip(me.vertices,[v.normal.copy() for v in me.vertices]):
            x,y,z=v.co
            v.co+=N*detail*(ns(x,y,z,.19)+.49*ns(x,y,z,.58)+.21*ns(x,y,z,1.3))
    return o
def chain(a,b,rows,k='Skin',n=20):
    return strand([(*V(a).lerp(V(b),t),r,r*h) for t,r,h in rows],k,n,3)
def headpiece(pos,size,angles):
    w.headmat=tr(pos)@rot(*angles)@stretch(*size)
    w.head()
    o=pieces[-1];o['bind']='Head'
    return w.headmat
def bodycolour(k,c,x,y,z,n):
    blood=0
    if k in ('Skin','Fat','Bone','Muscle','Teeth'):
        v=ns(x,y,z,.11)
        c=c.lerp(rgb('593538'),sat(.27+v*.93+n*.27))
        blood=.27+.56*v+.31*n
        if k=='Skin':
            c*=.93+.37*ns(x,y,z,.067)
            if M:blood+=.33*ga(z-99,33)
            if G:blood+=.22+.29*ga(z-48,20)
            if W:blood+=.29*ga(z-98,12)+.3*ga(abs(x)-53,9)
        if k=='Teeth':blood*=.3
    if k in ('Wet','Raw','Scab','Vein'):blood=.5+.4*n
    if k in metals or k in ('Canvas','Tape','Ochre','Black','Leather'):
        c*=.89+.31*ns(x,y,z,.14)
        blood=.15+.78*ns(x,y,z,.064)+.26*n+.15*ga(z-22,20)
        if W and y<-53 and x>12:
            for a,b in [(24,66),(32,100),(61,85),(67,69),(65,76),(52,56)]:
                blood+=ga(x-a+sin(z*.35)*.5,1.2)*ga(z-b,23)*.69
    return c,blood
w.body_paint=bodycolour
def source():
    for o in pieces:w.paint(o)
    w.shaders()
    for k,m in mats.items():
        nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
        bs.inputs['Metallic'].default_value=metals.get(k,0)
        if k in ('Cornea','Eye','Egg'):
            bs.inputs['Emission Color'].default_value=(1,.16 if not M else .49,.035,1)
            bs.inputs['Emission Strength'].default_value={'Cornea':8,'Eye':.42,'Egg':.68}[k]
        for node in nt.nodes:
            if node.type=='TEX_NOISE':
                sc=node.inputs['Scale'];sc.default_value*=.75 if sc.default_value<100 else .58
            if node.type=='BUMP':node.inputs['Distance'].default_value*=1.6 if k not in ('Glass','Egg','Rim') else .28
        if k in metals or k in ('Tape','Ochre','Concrete'):
            noise=nt.nodes.new('ShaderNodeTexNoise')
            link=nt.links.new
            link(next(i for i in nt.nodes if i.type=='TEX_COORD').outputs['Object'],noise.inputs[0])
            noise.inputs['Scale'].default_value=44;noise.inputs['Detail'].default_value=6
            sep=nt.nodes.new('ShaderNodeValToRGB')
            a,b=sep.color_ramp.elements;a.position=.56;b.position=.67
            link(noise.outputs[0],sep.inputs[0])
            blend=nt.nodes.new('ShaderNodeMixRGB')
            link(sep.outputs[0],blend.inputs[0]);link(bs.inputs[0].links[0].from_socket,blend.inputs[1])
            blend.inputs[2].default_value=(*rgb('8d4829' if k in metals else '3b3028'),1)
            link(blend.outputs[0],bs.inputs[0])
    for o in pieces:o.data.transform(Matrix.Scale(scale*100,4))
    note('Total',sum(len(o.data.polygons) for o in pieces))
def lights():
    w.studio()
    for o in scene.objects:
        if o.type=='LIGHT':
            f=height/1.76
            o.location*=f;o.data.size*=f;o.data.energy*=f*f*1.14
    scene.cycles.max_bounces=2;scene.cycles.samples=4
    scene.render.image_settings.color_mode='RGB'
def camera(o,a,close=False,elev=12):
    cam=scene.camera
    axis=V((sin(radians(a)),-cos(radians(a)),tan(radians(elev)))).normalized()
    q=(-axis).to_track_quat('-Z','Y')
    cam.rotation_euler=q.to_euler();cam.data.type='ORTHO'
    if close:
        target=V(portrait[:3])*scale
        cam.data.ortho_scale=portrait[3]*scale
    else:
        me=o.evaluated_get(C.evaluated_depsgraph_get()).data
        xyz=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',xyz)
        xyz=xyz.reshape(-1,3)@np.array(q.to_matrix())
        mi,ma=xyz.min(0),xyz.max(0)
        target=q@V((mi+ma)*.5)
        cam.data.ortho_scale=max((ma-mi)[:2])*1.13
    cam.location=target+axis*height*3
def shot(o,name,a=0,res=570,elev=12,close=False,final=False):
    camera(o,a,close,elev)
    scene.render.resolution_x=scene.render.resolution_y=res
    scene.render.filepath=str((renders if final else work)/(name+'.png'))
    B.render.render(write_still=True)
    note(name)
def start(look):
    global portrait
    portrait=look
    return mode not in ('render','verify','assemble','test')
def run():
    if mode in ('draft','study','review'):
        source()
        o=merge(pieces,'Study')
        lights()
        if mode=='draft':shot(o,'draft')
        if mode=='study':
            shot(o,'face',-9,640,4,True);shot(o,'turn',-37,580,21)
        if mode=='review':
            shot(o,'rear',150);shot(o,'road',7,640,31)
    else:deliver()
def fist(p,s,r):
    # Four crooked proximal phalanges fold over the palm and under the thumb
    old=len(parts)
    bulb((0,2,1),(8,6.6,8),'Skin',22,14,.74)
    for i in range(4):
        x=(i-1.5)*3.94
        z=3-(i-1)**2*.54
        tube([(x*.8,1,6,2.4),(x,-3,z+1,2.42),(x,-6,z-.8,2.14),
              (x,-6,z-4.1,2.02),(x-.4,-4.8,z-6.2,1.95),(x*.88,-1.2,z-6.8,1.63)],'Skin',12,3)
        tube([(x*.51,2,10,1),(x,0,6,1.45),(x,-4,z+1,1.22)],'Skin')
    tube([(-5,3,4,3.8),(-8,-1,3,3.12),(-8,-6,1,2.72),(-6,-8,-1,2.41),(-2.2,-8.5,-1.2,1.94)],'Skin',12,3)
    transform_parts(tr(p)@stretch(s*r,r,r),old)
    if s<0:
        for o in parts[old:]:o.data.flip_normals()
def limb(sh,el,wr,r):
    chain(sh,el,[(-.29,r*.25,1),(-.13,r*.88,1.08),(.09,r*1.14,1.12),(.39,r*.94,1.13),(.65,r*.86,1.12),(.87,r*.68,1.08),(1.11,r*.57,1)])
    chain(el,wr,[(-.16,r*.53,1.12),(.06,r*.79,1.11),(.26,r*.94,1.02),(.54,r*.85,.96),(.89,r*.57,1.1),(1.15,r*.56,1)])
    s=sg(sh[0])
    for a,b,h,d in [(sh,el,-.64,0),(sh,el,.6,.4),(el,wr,-.54,.34),(el,wr,0,.62)]:
        tube([(*(V(a).lerp(V(b),t)+V((s*d,h,0))*r*f),r*u) for t,u,f in [(.02,.18,.45),(.29,.42,.88),(.53,.44,1),(.85,.21,.87),(.98,.15,.57)]],'Skin',14,3)
def foot(s,x,y,r):
    old=len(parts)
    loft([(0,0,-4,7,11),(2,0,-4,7.8,12),(5,0,-3,7.4,11),(8,0,0,6,7.6),(14,0,0,5.6,6)],'Skin',26,2,e=.76)
    for i in range(5):
        a=(i-2)*3
        tube([(a*.87,-8,3,2.35),(a,-14,2.5,2.17-.15*i),(a*1.1,-19+i,2,1.81-.13*i),(a*1.15,-20+i,1.87,1.31-.12*i)],'Skin',10,3)
        tube([(a*.32,-4,10,1),(a,-8,6,1),(a,-15,3,.6)],'Skin')
    transform_parts(tr((s*x,y,0))@stretch(s*r,r,r),old)
    if s<0:
        for o in parts[old:]:o.data.flip_normals()

def atlas():
    for o in pieces:
        active(o)
        scale=2.05 if o.name=='Skull' else 1.45 if 'laminate' in o.name else 1
        o.data.transform(Matrix.Scale(scale,4))
        B.object.mode_set(mode='EDIT')
        B.mesh.select_all(action='SELECT')
        B.uv.smart_project(angle_limit=radians(64),island_margin=.001,area_weight=.15)
        B.object.mode_set(mode='OBJECT')
        o.data.transform(Matrix.Scale(1/scale,4))
        # Smart Project normalizes each object into 0..1. Restore relative density.
        me=o.data;uv=me.uv_layers.active.data
        area=0
        for p in me.polygons:
            a,b,c=[uv[l].uv for l in p.loop_indices]
            area+=abs((b-a).cross(c-a))*.5
        factor=scale*sqrt(sum(p.area for p in me.polygons)/area)
        for l in uv:l.uv*=factor
        # Separate the occasional overlapping triangle in a concave fold.
        scene.tool_settings.use_uv_select_sync=True
        B.object.mode_set(mode='EDIT')
        B.mesh.select_mode(type='FACE')
        B.mesh.select_all(action='DESELECT')
        B.uv.select_overlap()
        B.object.mode_set(mode='OBJECT')
        uv=me.uv_layers.active.data
        count=0
        for p in me.polygons:
            if not p.select:continue
            a,b,c=[me.vertices[v].co for v in p.vertices]
            axis=(b-a).normalized()
            start=V((100+count*20,50))
            u=(c-a).dot(axis)
            for loop,off in zip(p.loop_indices,[(0,0),((b-a).length,0),(u,((c-a)-axis*u).length)]):
                uv[loop].uv=start+V(off)*scale
            count+=1
        scene.tool_settings.use_uv_select_sync=False
        note(o.name,'isolated folds',count)
    active(pieces[0])
    for o in pieces:o.select_set(True)
    B.object.mode_set(mode='EDIT')
    B.mesh.select_all(action='SELECT')
    B.uv.select_all(action='SELECT')
    B.uv.pack_islands(rotate=True,rotate_method='CARDINAL',margin_method='FRACTION',margin=.00079,shape_method='AABB')
    B.object.mode_set(mode='OBJECT')
    note('Unwrapped')

def bake():
    # Keep one atlas, one bake target. No hidden copies participate in the AO rays.
    combined=merge([duplicate(o) for o in pieces],'Bake target')
    for o in pieces:o.hide_render=True
    active(combined)
    scene.render.engine='CYCLES'
    scene.cycles.samples=1
    scene.render.bake.margin_type='EXTEND'
    scene.render.bake.margin=3
    scene.render.bake.use_clear=True
    images=[]
    for typ in ['Albedo','Normal','ORM']:
        note('Start',typ)
        im=D.images.new('boss_'+typ,4096,4096,alpha=False)
        if typ!='Albedo':im.colorspace_settings.name='Non-Color'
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
                ao.inputs['Distance'].default_value=height*.042
                ao.samples=6
                nt.links.new(ao.outputs['AO'],combine.inputs[0])
                nt.links.new(bs.inputs['Roughness'].links[0].from_socket,combine.inputs[1])
                combine.inputs[2].default_value=metals.get(k,0)
                src=combine.outputs[0]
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
    return images
def duplicate(o):
    cp=o.copy();cp.data=o.data.copy()
    scene.collection.objects.link(cp)
    return cp
def baked_material(images):
    # glTF importer/exporter recognizes this unconnected group input for occlusion.
    g=D.node_groups.new('glTF Material Output','ShaderNodeTree')
    g.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
    g.nodes.new('NodeGroupInput');g.nodes.new('NodeGroupOutput')
    m=D.materials.new(asset.title()+' | Dermis')
    m.use_nodes=True
    nt=m.node_tree;no=nt.nodes
    bs=no.get('Principled BSDF')
    tex=[]
    for i,im in enumerate(images):
        t=no.new('ShaderNodeTexImage')
        t.image=im;t.location=(-890,380-i*335);tex.append(t.outputs[0])
    nt.links.new(tex[0],bs.inputs['Base Color'])
    normal=no.new('ShaderNodeNormalMap');normal.location=(-490,8)
    nt.links.new(tex[1],normal.inputs['Color'])
    nt.links.new(normal.outputs[0],bs.inputs['Normal'])
    sep=no.new('ShaderNodeSeparateColor');sep.location=(-510,-276)
    nt.links.new(tex[2],sep.inputs[0])
    nt.links.new(sep.outputs[1],bs.inputs['Roughness'])
    nt.links.new(sep.outputs[2],bs.inputs['Metallic'])
    occ=no.new('ShaderNodeGroup');occ.node_tree=g;occ.location=(-245,-612)
    nt.links.new(sep.outputs[0],occ.inputs[0])
    return m




def deliver():
    global scene
    if mode in ('final','bake'):
        source()
        assert sum(len(o.data.polygons) for o in pieces)<=120000
        atlas()
        images=bake()
        for im in images:im.use_fake_user=True
        B.wm.save_as_mainfile(filepath=str(work/'transfer.blend'))
        if mode=='bake':return
    if mode in ('assemble','test'):
        B.wm.open_mainfile(filepath=str(work/'transfer.blend'))
        scene=w.scene=C.scene
        pieces[:]=[o for o in scene.objects if o.type=='MESH']
    if mode in ('assemble','test','final'):assemble()
    if mode=='render':
        B.wm.open_mainfile(filepath=str(models/(asset+'.blend')))
        scene=w.scene=C.scene
        gallery(D.objects[asset.title()])
    if mode in ('verify','final','assemble'):verify()

def anatomy():
    global bones,armspec,hip,attack
    attack='Charge' if W else 'Spawn' if M else 'Slam'
    hip=78 if W else 61 if M else 73
    bones={};armspec={}
    def bone(name,p,q,parent=None):bones[name]=(V(p),V(q),parent)
    bone('Root',(0,0,0),(0,0,10))
    bone('Hips',(0,0,hip),(0,0,hip+16),'Root')
    bone('Chest',(0,0,100 if not M else 114),(0,-5,138),'Hips')
    bone('Head',(0,-24,145),(0,-26,167),'Chest')
    for s in sides:
        side=str(s)
        a,b,c=((13*s,1,hip),(19*s,-s*6-5,43),(21*s,-s*6,10)) if W else (((25*s,1,hip),(41*s,s*9-8,34),(40*s,s*9,8)) if M else ((17*s,4,hip),(29*s,-s*6-6,43),(34*s,-s*6,11)))
        bone('Thigh'+side,a,b,'Hips');bone('Shin'+side,b,c,'Thigh'+side);bone('Foot'+side,c,(c[0],c[1]-16,4),'Shin'+side)
        if W:armspec[side]=((37*s,0,133),(54,-5,99),(49,-47,86)) if s>0 else ((-37,0,133),(-55,0,97),(-63,-26,69))
        elif G:armspec[side]=((47*s,1,136),(68*s,0,94),(72*s,-29,46))
        else:
            armspec[side+'0']=((33*s,0,141),(63*s,3,152-10*s),(81*s,-17,130+6*s))
            armspec[side+'1']=((42*s,-4,115),(65*s,-20,101),(75*s,-40,81+9*s))
            armspec[side+'2']=((31*s,-13,133),(52*s,-40,121),(47*s,-53,108-9*s))
            bone('Fringe'+side,(36*s,9,65),(44*s,22,12),'Hips')
    for side,(a,b,c) in armspec.items():
        bone('Upper'+side,a,b,'Chest')
        bone('Fore'+side,b,c,'Upper'+side)
    if M:
        for o in pieces:
            if o['bind'].startswith('Pod'):
                center=sum((V(p) for p in o.bound_box),V())/(8*scale)
                bone(o['bind'],center,center+V((0,0,6)),'Hips')
    ad=D.armatures.new(asset+' skeleton')
    rig=D.objects.new(asset+' rig',ad);scene.collection.objects.link(rig);active(rig)
    B.object.mode_set(mode='EDIT')
    for name,(p,q,parent) in bones.items():
        b=ad.edit_bones.new(name);b.head=p*scale;b.tail=q*scale
        if parent:b.parent=ad.edit_bones[parent]
    B.object.mode_set(mode='OBJECT')
    return rig
def bind(o):
    groups={}
    def put(k,i,wgt):
        if wgt<=0:return
        if k not in groups:groups[k]=o.vertex_groups.new(name=k)
        groups[k].add([i],wgt,'REPLACE')
    k=o['bind']
    for v in o.data.vertices:
        p=v.co/scale
        i=v.index
        def blend(x,d,a,b):
            t=sat(.5+x/d);t=t*t*(3-2*t)
            put(a,i,1-t);put(b,i,t)
        if k=='body':blend(p.z-bones['Chest'][0].z,30,'Hips','Chest')
        elif k.startswith('arm'):
            side=k[3:]
            a,b,c=map(V,armspec[side])
            d=(p-b).dot(((b-a).normalized()+(c-b).normalized()).normalized())
            blend(d,16 if M else 26,'Upper'+side,'Fore'+side)
        elif k.startswith('leg'):
            side=k[3:]
            if p.z<23:blend(p.z-bones['Foot'+side][0].z,13,'Foot'+side,'Shin'+side)
            elif p.z<hip-12:blend(p.z-bones['Shin'+side][0].z,18,'Shin'+side,'Thigh'+side)
            else:blend(p.z-hip,21,'Thigh'+side,'Hips')
        else:put(k,i,1)
def surfacing():
    images=[D.images['boss_'+k] for k in ('Albedo','Normal','ORM')]
    base=baked_material(images)
    group={'Base':base}
    for key,strength in [('Cornea',8),('Eye',.39)]+([('Egg',.88)] if M else []):
        m=base.copy();m.name=asset.title()+' | '+key
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=(1,.29 if key=='Egg' else .44 if M else .16,.017,1)
        bs.inputs['Emission Strength'].default_value=strength
        group[key]=m
    for o in pieces:
        names=[m.name.split(' | ')[-1] for m in o.data.materials]
        matslots=[list(group).index(k) if k in group else 0 for k in names]
        ids=[matslots[f.material_index] for f in o.data.polygons]
        o.data.materials.clear()
        for m in group.values():o.data.materials.append(m)
        o.data.polygons.foreach_set('material_index',np.array(ids,np.int32))
        for att in list(o.data.color_attributes):o.data.color_attributes.remove(att)
        bind(o)
    return merge(pieces,asset.title())

def motion(rig,o):
    scene.render.fps=24
    scene.frame_start=1;scene.frame_end=59 if G else 49
    rig.animation_data_create()
    actions={}
    def ease(t):
        t=sat(t)
        return t*t*(3-2*t)
    def wave(a,b,c,d):
        return ease((t-a)/(b-a))*(1-ease((t-c)/(d-c)))
    for name,length in [('Idle',58 if G else 48),(attack,34 if W else 29 if M else 38),('Hit',7),('Death',48)]:
        rig.animation_data.action=None
        for f in range(length+1):
            t=f/length;phase=tau*t;u=sin(phase);v=1-cos(phase)
            idle=name=='Idle';dying=name=='Death'
            recoil=wave(0,.27,.29,1) if name=='Hit' else 0
            buckle=wave(.01,.27,.38,.72) if dying else 0
            fall=ease((t-.25)/.54) if dying else 0
            wind=wave(0,.32,.34,.52) if name=='Charge' else 0
            rush=wave(.34,.62,.66,1) if name=='Charge' else 0
            lift=wave(.03,.46,.5,.68) if name=='Slam' else 0
            impact=wave(.5,.67,.73,1) if name=='Slam' else 0
            draw=wave(.01,.35,.37,.53) if name=='Spawn' else 0
            burst=wave(.37,.54,.61,1) if name=='Spawn' else 0
            crouch=12*wind+8*rush+32*impact+24*buckle
            lean=(1.68*u if idle else 0)-11*recoil+21*buckle-4*fall+11*wind+13*rush-11*lift+21*impact-15*draw+18*burst
            twist=(2.6*v if idle else 0)+8*recoil-14*wind+15*rush-10*buckle
            angles={'Hips':(-86*fall,0,0),'Chest':(lean,4*recoil-6*buckle,twist),
                    'Head':((-2.4*u if idle else 0)-16*recoil+18*buckle+9*fall-.61*lean,
                            (2*v if idle else 0)+10*recoil-18*fall,-.68*twist)}
            for s in sides:
                side=str(s)
                thigh=-crouch+s*(22*rush-9*wind)+(19+s*4)*fall
                knee=2*crouch+8*fall
                angles['Thigh'+side]=(thigh,-s*4*fall,0)
                angles['Shin'+side]=(knee,0,0)
                angles['Foot'+side]=(-thigh-knee+12*fall,0,0)
                if M:angles['Fringe'+side]=((u*4 if idle else 0)+11*burst+43*fall,3*s*burst,6*s*v if idle else 0)
            for k in armspec:
                s=-1 if k.startswith('-') else 1
                n=int(k[-1]) if M else 0
                sway=(u*(2.5+n)+s*1.7*v) if idle else 0
                upper=sway-7*recoil+9*buckle+14*fall
                fore=-sway*1.4-11*recoil-16*fall
                spread=(v*1.44 if idle else 0)+17*fall
                if W:
                    upper+=wind*(15 if s>0 else -25)+rush*(-25 if s>0 else 21)
                    fore+=wind*(-22 if s>0 else -6)+rush*(6 if s>0 else -13)
                if M:
                    upper+=draw*(-26+4*n)+burst*(20-9*n)
                    spread+=draw*12+burst*(17 if n==2 else 4)
                    fore+=draw*(-36+n*9)+burst*17
                if G:
                    upper+=-107*lift-14*impact
                    spread+=lift*12-6*impact
                    fore+=-43*lift-6*impact
                angles['Upper'+k]=(upper,-s*spread,s*6*recoil)
                angles['Fore'+k]=(fore,0,s*7*fall)
            for k,p in rig.pose.bones.items():
                q=p.bone.matrix_local.to_quaternion()
                p.rotation_quaternion=q.inverted()@Euler(tuple(map(radians,angles.get(k,(0,0,0))))).to_quaternion()@q
                p.keyframe_insert('rotation_quaternion',frame=f+1,group=k)
                offset=V()
                if k=='Hips':
                    offset=V((1.1*u if idle else 0,11*wind-54*rush+5*recoil+17*fall,0))
                if k.startswith('Pod'):
                    j=int(k[3:])
                    beat=sin(phase+j*1.3)-sin(j*1.3) if idle else 0
                    eject=wave(.41,.69,.74,.96) if name=='Spawn' and j in (0,1,2,8,9) else 0
                    collapse=wave(.66,.77,.81,.99) if eject else 0
                    p.scale=(1+.046*beat+.13*draw+.29*burst-.86*collapse-.24*fall,)*3
                    p.keyframe_insert('scale',frame=f+1,group=k)
                    offset=V(((-1 if j in (1,8) else 0 if j==0 else 1)*12*eject,-49*eject-4*burst,10*burst-11*eject))
                if k=='Hips' or k.startswith('Pod'):
                    p.location=q.inverted()@(offset*scale)
                    p.keyframe_insert('location',frame=f+1,group=k)
        ac=rig.animation_data.action;ac.name=name;ac.use_fake_user=True
        actions[name]=ac
        for f in range(1,length+2):
            scene.frame_set(f)
            me=o.evaluated_get(C.evaluated_depsgraph_get()).data
            co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co)
            h=co[2::3].min()
            p=rig.pose.bones['Hips']
            p.location+=p.bone.matrix_local.to_quaternion().inverted()@V((0,0,-h))
            p.keyframe_insert('location',frame=f,group='Hips')
        note('Action',name,tuple(ac.frame_range))
    rig.animation_data.action=actions['Idle'];scene.frame_set(1)
    return actions

def gallery(o):
    scene.cycles.samples=8
    for name,a,e in [('front',0,12),('three_quarter',-32,19),('side',90,9),('back',180,12),('closeup',-8,6)]:
        shot(o,name,a,1024,e,name=='closeup',True)
def assemble():
    rig=anatomy()
    o=surfacing()
    active(o)
    B.object.vertex_group_normalize_all(lock_active=False)
    o.parent=rig;o.modifiers.new('Skin','ARMATURE').object=rig
    actions=motion(rig,o)
    lights()
    if mode=='test':
        scene.cycles.samples=3
        for n,t,a in [(attack,{'Charge':21,'Spawn':19,'Slam':27}[attack],-34),('Death',49,37)]+([('Slam',19,-30)] if G else []):
            rig.animation_data.action=actions[n];scene.frame_set(t)
            shot(o,n+str(t),a,490,18)
        return
    active(rig);o.select_set(True)
    B.export_scene.gltf(filepath=str(models/(asset+'.glb')),use_selection=True,export_format='GLB',export_animations=True,
        export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,
        export_vertex_color='NONE',export_tangents=True,export_image_format='AUTO',export_leaf_bone=False)
    note('Exported')
    for m in D.materials:
        if m.name.startswith('Source | '):m.use_fake_user=False
    for ob in scene.objects:
        if ob.type in ('LIGHT','CAMERA'):ob.hide_set(True)
    for screen in D.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.region_3d.view_distance=height*1.67
                space.region_3d.view_location=(0,0,height*.5)
                space.region_3d.view_rotation=Euler((radians(77),0,radians(-25))).to_quaternion()
                space.shading.color_type='TEXTURE';space.overlay.show_overlays=False
    for m in o.data.materials:
        m.node_tree.nodes.active=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name=='boss_Albedo')
    camera(o,-32,False,19)
    scene.cycles.samples=8
    scene.render.resolution_x=scene.render.resolution_y=1024
    active(rig)
    B.wm.save_as_mainfile(filepath=str(models/(asset+'.blend')))
    if mode=='final':gallery(o)
def verify():
    path=models/(asset+'.glb')
    with path.open('rb') as f:
        assert f.read(4)==b'glTF';f.seek(12)
        length,kind=struct.unpack('<I4s',f.read(8))
        doc=json.loads(f.read(length))
    prim=[p for m in doc['meshes'] for p in m['primitives']]
    count=sum(doc['accessors'][p['indices']]['count']//3 for p in prim)
    names={a['name'] for a in doc['animations']}
    note('File',path.name,count,'triangles',len(doc['skins'][0]['joints']),'joints',len(prim),'draws',names,doc['images'])
    assert count <=120000 and len(doc['skins'])==1 and len(names)==4
    assert all({'WEIGHTS_0','JOINTS_0','TEXCOORD_0','TANGENT'}<=set(p['attributes']) for p in prim)
    assert all('bufferView' in i for i in doc['images'])
    assert all('normalTexture' in m and 'occlusionTexture' in m and 'metallicRoughnessTexture' in m['pbrMetallicRoughness'] for m in doc['materials'])
    assert any('emissiveFactor' in m for m in doc['materials'])
    B.wm.read_factory_settings(use_empty=True)
    B.import_scene.gltf(filepath=str(path))
    o=next(o for o in C.scene.objects if o.type=='MESH')
    rig=o.find_armature()
    assert rig and rig.animation_data
    images=[n.image for n in o.active_material.node_tree.nodes if n.type=='TEX_IMAGE']
    note('Maps',[(i.name,tuple(i.size)) for i in images])
    assert len(images)>=3 and all(tuple(i.size)==(4096,4096) for i in images)
    error=max(abs(sum(g.weight for g in v.groups)-1) for v in o.data.vertices)
    note('Weights',error)
    assert error<.002
    def pose(t):
        C.scene.frame_set(t)
        me=o.evaluated_get(C.evaluated_depsgraph_get()).data
        co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co)
        return co.reshape(-1,3)
    for track in rig.animation_data.nla_tracks:track.mute=True
    for n in sorted(names):
        a=next(a for a in D.actions if n in a.name)
        rig.animation_data.action=a
        lo,hi=map(round,a.frame_range)
        initial=pose(lo);mid=pose(round((lo+hi)/2));last=pose(hi)
        movement=np.max(abs(mid-initial));drift=np.max(abs(last-initial))
        note(n,lo,hi,'motion',movement,'return',drift,'height',initial[:,2].max(),'floor',initial[:,2].min(),'end height',last[:,2].max())
        assert movement>.01 and (n!='Idle' or drift<.001)
    note('Clean import verified')
