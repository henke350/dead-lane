"""Deadlane / shared mesh, texture and look development tools for the survivor and street."""
import sys, random, json, struct, time
from pathlib import Path
from math import *
import bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
# Load Walker's library without entering any of its command modes.
saved=sys.argv
sys.argv=['blender','--','library']
import walker as w
sys.argv=saved
root=here.parents[2]
tmp=here/'tmp_survivor'
tmp.mkdir(exist_ok=True)
B,C,D=bpy.ops,bpy.context,bpy.data
note=w.note
rand=random.uniform
pick=random.choice
def reset():
    B.wm.read_factory_settings(use_empty=True)
    C.preferences.filepaths.save_version=0
    w.scene=C.scene
    w.mats.clear();w.parts.clear()
    noise.seed_set(33);random.seed(33)

def grid(rings,k,cap=True,smooth=False,closed=True):
    n=len(rings[0])
    f=[]
    for j in range(len(rings)-1):
        for i in range(n if closed else n-1):
            a=j*n+i;b=j*n+(i+1)%n
            f.append((a,b,b+n,a+n))
    sides=len(f)
    if cap:f.extend([tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))])
    return push([v for r in rings for v in r],f,k,sides if smooth else 0)

def cham(a,b,r):
    r=min(a*.92,b*.92,r)
    if not r:return [(-a,-b),(a,-b),(a,b),(-a,b)]
    return [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]

class Model:
    def __init__(self):
        global current
        current=self
        self.v=[];self.f=[];self.k=[];self.sm=[]
    def transform(self,start,p=(0,0,0),rot=(0,0,0),scale=(1,1,1)):
        m=Matrix.Translation(p)@Euler(rot).to_matrix().to_4x4()@Matrix.Diagonal((*scale,1))
        self.v[start:]=[m@V(pt) for pt in self.v[start:]]
    def object(self,name):
        me=D.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        keys=list(dict.fromkeys(self.k))
        for k in keys:me.materials.append(w.mat(k))
        me.polygons.foreach_set('material_index',np.array([keys.index(k) for k in self.k],dtype=np.int32))
        me.polygons.foreach_set('use_smooth',np.array(self.sm,dtype=bool))
        me.update()
        ob=D.objects.new(name,me);C.scene.collection.objects.link(ob)
        return ob
def push(v,f,k,sides=0):
    m=current;n=len(m.v);m.v.extend(v)
    m.f.extend([tuple(i+n for i in face) for face in f])
    m.k.extend([k]*len(f));m.sm.extend([i<sides for i in range(len(f))])
    return n
def face(pts,k):return push(pts,[list(range(len(pts)))],k)
def box(p,d,k,r=0,rot=None):
    a,b,c=[x*.5 for x in d]
    t=min(r*.48,c*.38,a*.35,b*.35)
    rings=[[(p[0]+x,p[1]+y,p[2]+z) for x,y in cham(a-u,b-u,max(0,r-u))] for z,u in
           ([(-c,t),(-c+t,0),(c-t,0),(c,t)] if r else [(-c,0),(c,0)])]
    start=grid(rings,k)
    if rot:
        m=Euler(rot).to_matrix()
        current.v[start:]=[V(p)+m@(V(v)-V(p)) for v in current.v[start:]]
    return start
def plate(points,y,d,k):
    # Profile in XZ, counterclockwise as seen from the road.
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]+points[:1]))<0:points=points[::-1]
    return grid([[(x,y+j*d*.5,z) for x,z in points] for j in (1,-1)],k)
def tube(points,r,k,n=8,cap=True):
    pts=list(map(V,points));rings=[]
    last=(pts[1]-pts[0]).orthogonal().normalized()
    for i,c in enumerate(pts):
        axis=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        a=last.cross(axis).normalized();last=axis.cross(a)
        radius=r[i] if isinstance(r,(tuple,list)) else r
        rings.append([c+radius*(a*cos(t*tau/n)+last*sin(t*tau/n)) for t in range(n)])
    return grid(rings,k,cap,n>=7)
def rod(a,b,r,k,n=8,cap=True):return tube([a,b],r,k,n,cap)
def beam(a,b,width,k,d=None):
    a,b=V(a),V(b);z=(b-a).normalized()
    u=z.cross(V((0,1,0)) if abs(z.y)<.98 else V((1,0,0))).normalized()
    v=z.cross(u)
    return grid([[p+u*x+v*y for x,y in cham(width/2,(d or width)/2,0)] for p in (a,b)],k)
def loft(rows,k,n=16,e=1,smooth=True):
    return grid([[(x+a*w.power(cos(t*tau/n),e),y+b*w.power(sin(t*tau/n),e),z) for t in range(n)]
                 for z,x,y,a,b in rows],k,True,smooth)
def lathe(rows,k,n=16):
    return loft([(z,0,0,r,r) for z,r in rows],k,n)
def bevel(ob,amount):
    mod=ob.modifiers.new('Broken edges','BEVEL');mod.width=amount;mod.segments=1
    mod.angle_limit=.73;mod.use_clamp_overlap=False;mod.harden_normals=True
    w.apply(ob,mod)
def tri(ob):
    me=ob.data;me.calc_loop_triangles()
    return len(me.loop_triangles)
def bounds(objects):
    C.view_layer.update()
    pts=[o.matrix_world@V(v) for o in objects for v in o.bound_box]
    return [V(list(map(fn,zip(*pts)))) for fn in (min,max)]

# Colours are specified in sRGB. Last fields are roughness and metallic fraction.
palette={
 'coal':('242932',.69,.13),'gun':('495662',.47,.72),'steel':('86929b',.4,.85),
 'tin':('c4cac6',.33,.83),'rust':('91462c',.76,.49),'red':('c7331e',.48,.46),
 'gold':('ffad19',.42,.45),'bone':('e0ddbd',.56,.26),'brass':('c68638',.36,.74),
 'blue':('0663f7',.38,.35),'azure':('239bff',.33,.4),'ink':('102541',.63,.32),
 'denim':('485773',.85,0),'web':('756856',.84,0),'vest':('1358cc',.72,0),
 'rubber':('36363c',.85,0),'lens':('448198',.16,.65),'clay':('90412b',.82,0),
 'stone':('87847c',.84,0),'dust':('524d47',.89,0),'brick':('704233',.86,0),
 'teal':('266b6c',.54,.45),'green':('607250',.68,.37),'glass':('283641',.27,.55),
 'cyan!':('29dbff',.24,.1),'ice!':('9efaff',.24,.1),'amber!':('ff9d29',.34,0),
 'hot!':('ff3714',.36,.05),'lime!':('b1ff22',.28,.05),'violet!':('d355ff',.32,.1),
 'lit!':('ffa861',.35,.04),'fire!':('ff5610',.38,.08),'sky!':('1c73ff',.35,.19)}
def field(n,h,w,rng):
    # Periodic value noise.
    def axes(m):
        u=np.arange(n,dtype='f')*(m/n)
        i=u.astype(int);t=u-i;t=t*t*(3-2*t)
        return i%m,(i+1)%m,t.astype('f')
    a,b,x=axes(w);c,d,y=axes(h);y=y[:,None]
    p=rng.standard_normal((h,w),dtype='f')
    p=p[:,a]*(1-x)+p[:,b]*x
    return p[c]*(1-y)+p[d]*y
def normal(h,strength):
    x,y=[(np.roll(h,1,i)-np.roll(h,-1,i))*strength for i in (1,0)]
    a=np.stack([x,y,np.ones_like(h)],2)
    return .5+.5*a/np.linalg.norm(a,axis=2,keepdims=True)
def image(name,arr,linear=False):
    h,n=arr.shape[:2];im=D.images.new(name,n,h,alpha=False)
    if linear:im.colorspace_settings.name='Non-Color'
    arr=np.clip(arr,0,1)
    # Byte image pixels already use the target colour space.
    if not linear and not name.endswith('_glow'):arr=arr**1.15
    data=np.ones((h,n,4),'f');data[:,:,:3]=arr
    im.pixels.foreach_set(data.ravel())
    im.filepath_raw=str(tmp/(name+'.png'));im.file_format='PNG';im.save();im.pack()
    return im

def maps(keys,size,tag):
    rng=np.random.default_rng(349)
    div=ceil(sqrt(len(keys)));n=size//div
    maps=[np.zeros((size,size,3),'f') for i in range(4)]
    for i,k in enumerate(keys):
        hx,rough,metal=palette[k]
        color=np.array([int(hx[j:j+2],16)/255 for j in (0,2,4)],'f')
        def f(a,b=None):return field(n,a,b or a,rng)
        cloth=k in ('denim','web','vest','ink');stone=k in ('stone','dust','brick','clay')
        grime=f(5)*.51+f(18)*.32+f(32)*.27+f(5,63)*.22
        fine=f(n);pit=f(81)*.53+fine*.45+grime
        h=pit*.29+fine*.22
        wear=np.clip((pit-1.42)*2,0,1)
        if cloth:
            x,y=np.indices((n,n));h+=.72*np.sin((x+y)*2.1)*np.sin((x-y)*1.48)
            wear*=.16
        if stone:
            h+=grime*.72;wear*=.4
        if k=='brick':
            x,y=np.indices((n,n));joint=((x%(n/19)<2)|((y+np.floor(x/(n/19))*n/17)%(n/8.5)<2))
            grime+=joint*1.1;h-=joint*2
        if k in ('lens','glass') or k.endswith('!'):wear*=0;h*=.05;grime*=.33;fine*=.13
        elif metal>.2:
            y,x=np.indices((n,n))
            for _ in range(34):
                dx=x-rng.integers(n);dy=y-rng.integers(n);ang=rng.random()*tau
                scratch=(abs(dx*cos(ang)+dy*sin(ang))<.56)&(dx*dx+dy*dy<rng.random()*n*.73)
                wear[scratch]=.83;h[scratch]-=1
        factor=1+(.23 if stone or k=='rust' else .116)*grime+.072*fine
        base=color*factor[:,:,None]
        stain=(.29,.17,.092) if k in ('steel','stone','red','gold','teal','tin','bone') else (.57,.54,.49)
        base=base*(1-wear[:,:,None]) + np.array(stain)*wear[:,:,None]
        orm=np.stack((1-np.clip(-h*.17,0,.33),rough+.072*pit,metal+wear*.06),2)
        x=i%div*n;y=i//div*n
        for dest,src in zip(maps,(base,normal(h,.27 if stone else .145),orm,base if k.endswith('!') else 0)):
            dest[y:y+n,x:x+n]=src
    return [image(tag+'_'+typ,a,i in (1,2)) for i,(typ,a) in enumerate(zip(('color','normal','orm','glow'),maps)) if i<3 or np.max(a)>0]
def material(ims,name,ao=True):
    m=w.baked_material(ims[:3]);m.name=name
    nt=m.node_tree;no=nt.nodes;bs=no.get('Principled BSDF')
    if ao:
        p=bs.inputs['Base Color'];src=p.links[0].from_socket
        vc=no.new('ShaderNodeVertexColor');vc.layer_name='Wear';vc.location=(-875,680)
        mix=no.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.location=(-452,453)
        nt.links.new(src,mix.inputs[1]);nt.links.new(vc.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],p)
    if len(ims)>3:
        t=no.new('ShaderNodeTexImage');t.image=ims[3];t.location=(-798,-785)
        nt.links.new(t.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=3.4
    no.active=next(n for n in no if n.type=='TEX_IMAGE' and n.image==ims[0])
    return m

def surface(objects,size,tag,scale=.65,atlas=None):
    keys=sorted({m.name.split(' | ')[-1] for ob in objects for m in ob.data.materials})
    if atlas is None:
        ims=maps(keys,size,tag);mat=material(ims,tag)
    else:keys,mat,ims=atlas
    div=ceil(sqrt(len(keys)));cell=(size//div)/size
    verts=[];faces=[]
    for ob in objects:
        me=ob.data;n=len(verts)
        faces.extend(tuple(i+n for i in p.vertices) for p in me.polygons)
        verts.extend(v.co.copy() for v in me.vertices)
    tree=BVHTree.FromPolygons(verts,faces)
    # Cosine-weighted hemisphere, baked to the mesh so repeated atlas details retain local contact.
    for ob in objects:
        me=ob.data;uv=me.uv_layers.new().data
        color=me.color_attributes.new(name='Wear',type='BYTE_COLOR',domain='POINT').data
        for vert,c in zip(me.vertices,color):
            v=vert.co;z=vert.normal.normalized();x=z.orthogonal().normalized();y=z.cross(x)
            origin=v+z*.001
            shade=0
            for j in range(10):
                a=j*2.39996;u=(j+.5)/10
                hit=tree.ray_cast(origin,(x*cos(a)+y*sin(a))*sqrt(u)+z*sqrt(1-u),scale*.36)[3]
                if hit is not None:shade+=1-hit/(scale*.36)
            val=(1-.074*shade)*(.95+.14*noise.noise(v*(4/scale)))
            c.color=(val,val,val,1)
        slots=[keys.index(m.name.split(' | ')[-1]) for m in me.materials]
        normals=[p.normal.copy() for p in me.polygons]
        for p,nrm in zip(me.polygons,normals):
            i=slots[p.material_index];axis=max(range(3),key=lambda j:abs(nrm[j]))
            a,b=[j for j in range(3) if j!=axis]
            pts=[me.vertices[v].co for v in p.vertices]
            span=max(max(v[j] for v in pts)-min(v[j] for v in pts) for j in (a,b))
            zoom=.91/max(span,scale)
            center=[(max(v[j] for v in pts)+min(v[j] for v in pts))*.5 for j in (a,b)]
            off=[.5+(.9-span*zoom)*.49*sin(q*37) for q in center]
            for l,v in zip(p.loop_indices,pts):
                uv[l].uv=((i%div+off[0]+(v[a]-center[0])*zoom)*cell,(i//div+off[1]+(v[b]-center[1])*zoom)*cell)
        me.materials.clear();me.materials.append(mat);me.update()
    return keys,mat,ims

def export(objects,path,animated=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    w.active(objects[0])
    for o in objects:o.select_set(True)
    B.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_animations=animated,
       export_animation_mode='ACTIONS',export_frame_range=True,export_force_sampling=True,
       export_vertex_color='ACTIVE',export_tangents=True,export_image_format='AUTO',export_leaf_bone=False)
    return read(path)
def read(path):
    with path.open('rb') as f:
        f.seek(12);size,kind=struct.unpack('<I4s',f.read(8));doc=json.loads(f.read(size))
    counts={m['name']:sum(doc['accessors'][p['indices']]['count']//3 for p in m['primitives']) for m in doc['meshes']}
    note(path.name,counts,sum(counts.values()))
    assert all('bufferView' in im for im in doc['images'])
    for mat in doc['materials']:
        assert 'normalTexture' in mat and 'occlusionTexture' in mat and 'baseColorTexture' in mat['pbrMetallicRoughness'],mat
    return doc,counts

def studio(span=2,hero=False):
    w.studio()
    s=C.scene;s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.092,.123,.175,1)
    D.objects['Asphalt'].scale=(2,2,2)
    nt=s.world.node_tree
    sky=nt.nodes.get('Background')
    ray=nt.nodes.new('ShaderNodeLightPath')
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value=(.24,.32,.45,1)
    mix.inputs[2].default_value=(.002,.004,.008,1)
    nt.links.new(ray.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],sky.inputs[0])
    for o in s.objects:
        if o.type=='LIGHT':
            if hero:o.location.x*=-1;o.location.y*=-1
            if hero and o.name=='Storm':o.location=V((1.1,2.4,1.9))
            o.location*=span*.5
            o.data.energy*=(span*.5)**2*(1.82 if o.name in ('Window','Storm') else .86)
            o.data.size*=span*.5
            o.rotation_euler=(V((0,0,span*.36))-o.location).to_track_quat('-Z','Y').to_euler()
    return s
def view(path,objects,angle=-25,tilt=19,res=384,samples=3,focus=None,frame=None):
    s=C.scene;cam=s.camera;cam.data.lens=64
    a,t=map(radians,(angle,tilt));dir=V((sin(a)*cos(t),-cos(a)*cos(t),sin(t)))
    q=(-dir).to_track_quat('-Z','Y')
    cam.rotation_euler=q.to_euler()
    C.view_layer.update()
    pts=[ob.matrix_world@v.co for ob in objects for v in ob.evaluated_get(C.evaluated_depsgraph_get()).data.vertices]
    pts=[q.inverted()@v for v in pts]
    lo,hi=[V(list(map(fn,zip(*pts)))) for fn in (min,max)]
    target=q@((lo+hi)*.5)
    dist=max(3.95*max(abs(p.x-(hi.x+lo.x)*.5),abs(p.y-(hi.y+lo.y)*.5))+p.z-(hi.z+lo.z)*.5 for p in pts)
    if focus:target=V(focus);dist=frame*64/36
    cam.location=target+dir*dist
    s.render.resolution_x=s.render.resolution_y=res;s.cycles.samples=samples
    path.parent.mkdir(parents=True,exist_ok=True)
    s.render.filepath=str(path)
    B.render.render(write_still=True)
    note(path.name)






