"""Deadlane / Walker. From repository root run blender -b --factory-startup --python-exit-code 1 -P tools/art/blender/walker.py -- final
Other modes: draft, bake, render, verify. No external Python dependencies."""
import bpy, bmesh, sys, random, math, time, json, struct
from math import *
from mathutils import Vector as V, Matrix, Euler, noise
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[3]
models=root/'assets/models/walker'
renders=root/'assets/renders/walker'
work=Path(__file__).parent
for d in (models,renders): d.mkdir(parents=True,exist_ok=True)
mode=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'draft'
def note(*msg):print(time.strftime('%H:%M:%S'),*msg,flush=True)
B=bpy.ops
C=bpy.context
D=bpy.data
B.wm.read_factory_settings(use_empty=True)
C.preferences.filepaths.save_version=0
scene=C.scene
random.seed(47)
noise.seed_set(47)
rand=random.uniform
def sat(x):return min(1,max(0,x))
def ga(x,w):return exp(-(x/w)**2)
def sg(x):return 1 if x>=0 else -1
def power(x,n):return sg(x)*abs(x)**n
def mix(a,b,t):return a+(b-a)*t
def ns(x,y,z,f=1):return noise.noise(V((x*f,y*f,z*f)),noise_basis='PERLIN_NEW')
def interp(rows,u):
    i=min(len(rows)-2,int(u))
    t=u-i
    return tuple(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a))) for a,b,c,d in zip(rows[max(0,i-1)],rows[i],rows[i+1],rows[min(len(rows)-1,i+2)]))
def samples(rows,n):
    return [interp(rows,i/n) for i in range(n*(len(rows)-1)+1)]
def active(o):
    B.object.select_all(action='DESELECT')
    o.select_set(True)
    C.view_layer.objects.active=o
def apply(o,mod):
    active(o)
    B.object.modifier_apply(modifier=mod.name)
def simplify(o,budget):
    me=o.data
    me.calc_loop_triangles()
    if len(me.loop_triangles)>budget:
        dec=o.modifiers.new('Contour conservation','DECIMATE')
        dec.ratio=budget/len(me.loop_triangles)
        dec.use_collapse_triangulate=True
        apply(o,dec)
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(me)
    bm.free()
    me.update()
    me.validate()
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
parts=[]
mats={}
def mat(k):
    if k not in mats:
        m=D.materials.new('Source | '+k)
        m.use_nodes=True
        m.use_fake_user=True
        mats[k]=m
    return mats[k]
def mesh(v,f,k,flip=False):
    me=D.meshes.new(k)
    me.from_pydata(v,[],[p[::-1] for p in f] if flip else f)
    me.materials.append(mat(k))
    me.update()
    o=D.objects.new(k,me)
    scene.collection.objects.link(o)
    parts.append(o)
    return o
def grid(rings,k,cap=False,cut=None,flip=False,closed=True):
    n=len(rings[0])
    f=[]
    for j in range(len(rings)-1):
        for i in range(n if closed else n-1):
            a=j*n+i;b=j*n+(i+1)%n
            if cut and cut(i,j):continue
            f.append((a,b,b+n,a+n))
    if cap:f.extend([tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))])
    return mesh([v for r in rings for v in r],f,k,flip)
def loft(rows,k,n=32,steps=2,shape=None,cap=True,e=1,cut=None):
    rings=[]
    for j,(z,x,y,w,d) in enumerate(samples(rows,steps)):
        ring=[]
        for i in range(n):
            a=tau*(i/n-.5)
            p=(x+w*power(sin(a),e),y-d*power(cos(a),e),z)
            ring.append(shape(*p,a,i,j) if shape else p)
        rings.append(ring)
    return grid(rings,k,cap,cut)
def strand(rows,k,n=8,steps=1,ref=(0,-1,0),cap=True):
    rows=samples(rows,steps)
    rings=[]
    last=V(ref)
    for i,r in enumerate(rows):
        axis=(V(rows[min(i+1,len(rows)-1)][:3])-V(rows[max(i-1,0)][:3])).normalized()
        if abs(last.dot(axis))>.99:last=axis.orthogonal()
        bx=last.cross(axis).normalized()
        by=axis.cross(bx)
        last=by
        rings.append([V(r[:3])+bx*(cos(a*tau/n)*r[3])+by*(sin(a*tau/n)*r[-1]) for a in range(n)])
    return grid(rings,k,cap)
def merge(objs,name):
    active(objs[0])
    for o in objs:o.select_set(True)
    if len(objs)>1:B.object.join()
    o=C.object
    o.name=name
    return o
def fuse(vox,it=4):
    o=merge(parts,'Anatomy')
    parts[:]=[o]
    o.data.remesh_voxel_size=vox
    B.object.voxel_remesh()
    sm=o.modifiers.new('Relax fascia','SMOOTH')
    sm.factor=.68;sm.iterations=it
    apply(o,sm)
    return o
pieces=[]
def finish(name,hi,lo,transform=None):
    o=merge(parts,name)
    parts.clear()
    if transform:o.data.transform(transform)
    simplify(o,hi)
    o['budget']=lo
    o.data.transform(Matrix.Scale(.01,4))
    pieces.append(o)
    note(name,len(o.data.polygons))
    return o

# Face in centimetres. Section widths, front and rear cranial planes.
skull=[(-.25,.65,-7.3,-5.7),(.1,2.4,-8.7,-3.3),(1.1,4.1,-9.6,.4),(2.6,5.7,-9.5,2.1),(4.2,6.6,-9.0,3.8),(6.1,6.9,-9.5,5.6),(8.2,7.25,-9.45,7.6),(10,7.9,-9.35,8.75),(12,7.95,-9.0,9.3),(14.2,7.95,-9.6,9.7),(16.4,8.26,-9.4,9.9),(18.7,8.15,-8.65,9.4),(21,7.25,-7.1,8.5),(22.7,5.4,-5.4,6.8),(23.9,3,-2.8,4.5),(24.4,.4,.4,1.3)]
def profile(z):
    for i,row in enumerate(skull[1:]):
        if z<=row[0]:
            return interp(skull,i+sat((z-skull[i][0])/(row[0]-skull[i][0])))[1:]
    return skull[-1][1:]
def scar(x,z):
    return (z-17.4+.67*(x+3)+.29*sin(3*x)+.12*sin(9*x))
def face(x,z):
    w,fr,bk=profile(z)
    u=abs(x);s=sg(x)
    y=(fr+bk)/2-(bk-fr)/2*sqrt(max(0,1-(x/w)**2))
    def g(X,Z,W,H):return ga(u-X,W)*ga(z-Z,H)
    y+=1.02*g(5.15,7.1,1.72,2.02)+.52*g(6.7,13.8,1,1.95)
    y-=1.4*g(5.15,10.05,1.95,1.05)+.37*g(5.68,4.2,.85,1.6)
    y-=.43*g(0,1.53,2.26,.84)
    y+=.38*g(0,2.67,1.8,.31)
    # orbit, corrugator, forehead grain
    y+=1.63*g(3.21,12.32,2.06,1.08)+.44*g(3.3,11.8,2.7,2.04)
    y-=1.33*g(2.94,13.57+.32*(u-2)+.18*s,2.7,.74)+.86*g(.4,13.46,.86,1.25)
    y+=.22*g(1.05,14.7,.17,1.14)+.15*g(.39,14.4,.15,1.2)
    y+=.18*g(3.2,10.58+.14*(u-3)**2,1.82,.14)
    y+=.115*ga(z-16,1.15)*ga(u,4.5)*sin(z*8+.47*u*u+sin(3*x)*.28)
    # nose tip, sidewalls and nostril wings
    y-=g(0,11.14,.91,2.25)*1.96+g(0,9.57,1.05,.82)*2.12+g(1.23,9.12,.59,.56)*1.45
    y+=.43*g(1,8.85,.44,.28)
    y+=.38*g(2.1+.73*(8.9-z),7.45,.24,1.81)
    y-=.32*g(2.55+.72*(8.9-z),7.4,.46,1.73)
    y-=.24*g(.47,8.21,.25,.7)
    y+=.53*ga(scar(x,z),.36)*ga(x+3.45,2.28)
    y-=.2*ga(abs(scar(x,z))-.53,.18)*ga(x+3.45,2.38)
    return y
def lips(x):
    u=abs(x)
    c=5.1+.32*sin(x*1.22)+.73*ga(x+4,2)+.45*ga(x-4,2)
    h=(1.87-.045*u*u+.48*ga(x+4.4,1.21))*sqrt(sat((1-(x/(5.9 if x<0 else 4.65))**2)*3))
    return c,h*(1+.09*sin(5*x)+.053*sin(13*x))
headmat=Matrix.Translation((1.1,-20.8,147.85))@Euler((radians(10),radians(10),radians(-6))).to_matrix().to_4x4()
def head():
    rings=[]
    for j in range(125):
        z=-.22+24.57*j/124
        w,fr,bk=profile(z)
        rr=[]
        for i in range(132):
            a=tau*(i/132-.5)
            x=w*sin(a);y=(fr+bk)/2-(bk-fr)/2*cos(a)
            if cos(a)>0:y=face(x,z)
            amp=.115*ns(x,y,z,1.76)+.16*ns(x,y,z,.54)
            rr.append((x+amp*sin(a),y-amp*cos(a),z+.34*sin(x*.93)*ga(z-4,4)+amp*.3))
        rings.append(rr)
    grid(rings,'Skin',True)
    # Oral cavity conforms to facial planes. Scalloped, stripped lip edges.
    for sign in (-1,1):
        rr=[[] for i in range(6)]
        for i in range(71):
            x=-5.88+10.52*i/70
            c,h=lips(x)
            h=max(.07,h)
            z=c+sign*h
            for row,(dz,dy) in enumerate([(.53,.21),(.25,-.23),(0,-.52),(-.17,-.37),(-.33,-.18),(-.48,-.13)]):
                zz=z+sign*dz*min(1,h)
                rr[row].append((x,face(x,zz)+dy+rand(-.09,.09),zz))
        grid(rr,'Raw',flip=sign>0,closed=False)
    grid([[(x,face(x,z)-.135,z) for x in [-5.88+i*10.52/70 for i in range(71)] for c,h in [lips(x)] for z in [c+h*(j/13-1)]] for j in range(27)],'Maw',closed=False)
    for sign in (-1,1):
        for i in range(-6,7):
            if (sign,i) in [(1,-4),(-1,2),(-1,-5)]:continue
            x=i*.653+.1*sign
            c,h=lips(x)
            z=5.24+sign*(1.31-.029*x*x)+.14*x+.11*sin(i*3.4)
            y=face(x,z)-.41
            l=rand(.63,1.1) if sign>0 else rand(.41,.89)
            if i==3:l*=1.24
            if i==-1 and sign>0:l*=.5
            w=rand(.26,.349)
            rows=[(z-sign*l*t,x+t*.146*sin(i*7+1),y-.12*t,w*f,.24*f) for t,f in [(-.68,.54),(-.12,1),(.78,.93),(1,.54)]]
            loft(sorted(rows),'Teeth',8,1,e=.62)
    for s in (-1,1):
        # Contain the cornea inside orbital tissue. Upper and lower lid follow the eye.
        xc=3.19*s;zc=12.19+.13*s
        yc=-6.91
        radius=1.255
        loft([(zc-radius*cos(a),xc,yc,max(.04,radius*sin(a)),max(.04,radius*sin(a))) for a in [pi*i/16 for i in range(17)]],'Eye',24,1)
        iris=[]
        for r in (.014,.131,.178,.325,.392,.409):
            iris.append([(xc+dx,yc-sqrt(radius**2-dx**2-dz**2)-.024,zc+dz)
                         for i in range(18) for dx,dz in [(cos(tau*i/18)*r-s*.12,sin(tau*i/18)*r-.066)]])
        grid(iris,'Cornea',flip=True)
        for t in (-1,1):
            rr=[[] for _ in range(6)]
            for j in range(29):
                u=j/14-1
                x=xc+s*1.51*u
                h=(.61 if t>0 else .44)*sqrt(1-u*u)*(.95+.13*s)
                z=zc+.22*u+t*h
                for a,(dz,dy) in enumerate([(-.07,.05),(.04,-.09),(.22,-.13),(.44,-.13),(.65,-.035),(1.09,.15)]):
                    zz=z+t*dz
                    front=min(face(x,zz),yc-sqrt(max(0,radius**2-(x-xc)**2-(zz-zc)**2)))
                    rr[a].append((x,front+dy,zz))
            grid(rr,'Lid',flip=s*t<0,closed=False)
        # Nares
        strand([(s*.48,-11.43,8.98,.043),(s*.88,-10.65,8.87,.24),(s*1.33,-10.18,8.94,.18),(s*1.52,-9.99,9.23,.035)],'Maw',9,2,ref=(0,0,1))
        # Pinna helix, concha and tragus
        ear=[(7.43*s,-.6,8.98,.48),(8.41*s,-.17,9.74,.65),(8.94*s,.19,11.82,.71),(8.62*s,.09,13.51,.64),(7.53*s,-.52,13.19,.55)]
        strand(ear,'Skin',10,3)
        strand([(7.7*s,-.49,9.4,.34),(8.22*s,-.3,11.69,.75,.22),(8.12*s,-.58,13,.4)],'Lid',10,3)
        strand([(7.57*s,-.69,10.05,.23),(8.31*s,-.66,11.05,.24),(8.49*s,-.69,12.24,.15),(8*s,-.92,12.52,.04)],'Skin',7,2)
    # Torn strips of cheek bridge the open bite
    for x in (-5.35,-4.88,-4.5,3.88,4.27):
        c,h=lips(x)
        strand([(x+.14*sin(i*2+x),face(x,z)-.63,z,w) for i,(z,w) in enumerate([(c-h-.27,.24),(c-h*.5,.135),(c,.086),(c+h*.5,.17),(c+h+.17,.34)])],'Raw',6,1)
    finish('Skull',13880,995,headmat)


# Local pigments in sRGB. Store paint, stain coverage and material response independently.
palette={
 'Skin':('a7a48a',.54),'Lid':('6b4c42',.42),'Raw':('71241c',.29),'Maw':('1b080b',.5),
 'Cornea':('9ba688',.18),'Eye':('d7e4c9',.18),'Teeth':('d4bd87',.47),'Bone':('976d4f',.44),
 'Shirt':('a84321',.8),'Canvas':('48555a',.81),'Tape':('d4cda6',.55),'Trim':('683421',.74),
 'Leather':('46342d',.56),'Sole':('221e1c',.7),'Cord':('918062',.66),'Steel':('948271',.38),
 'Nail':('817044',.5),'Hair':('28201a',.68)}
def rgb(h):return V(tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4]))
colors={k:rgb(v[0]) for k,v in palette.items()}
def paint(o):
    me=o.data
    cols=me.color_attributes.new(name='Underpaint',type='FLOAT_COLOR',domain='CORNER')
    params=me.color_attributes.new(name='Condition',type='FLOAT_COLOR',domain='CORNER')
    cols=me.color_attributes['Underpaint']
    cache={}
    inv=headmat.inverted()
    names=[m.name.split(' | ')[-1] for m in me.materials]
    for poly in me.polygons:
        k=names[poly.material_index]
        for l in poly.loop_indices:
            i=me.loops[l].vertex_index
            if (i,k) not in cache:
                p=me.vertices[i].co*100
                x,y,z=p
                col=colors[k].copy()
                rough=palette[k][1]
                blood=0
                n=ns(x,y,z,.32)
                if o.name=='Skull':
                    x,y,z=inv@p
                    u=abs(x)
                    if k=='Skin':
                        orbit=ga(u-3.2,2.52)*ga(z-12.14,1.88)
                        hollow=ga(u-4.9,1.91)*ga(z-7.3,1.78)
                        beard=sat((6-z)*.5)*sat((-y+1)*.35)
                        col*=1-.56*beard
                        col*=1-.83*sat((y+.62)*.51)*sat((z-12)*.51)*sat((24-z)*.73)
                        if y < -3:
                            col=col.lerp(rgb('312129'),sat(orbit*1.65+hollow*.78))
                            col*=1-.38*ga(z-14.11-.26*(u-2),.49)*ga(u-3,2.4)
                            col=col.lerp(rgb('491c19'),sat(ga(scar(x,z),1.2)*ga(x+3.45,3)+ga(z-5.3,3.8)*ga(u,6)*1.13))
                            blood=max(ga(scar(x,z),.75)*ga(x+3.45,2.65)*1.57,ga(z-5.3,2.9)*ga(u,5.5)*1.38)
                            for dx,top,bottom in [(-4.51,18.1,10.3),(-3.92,16.9,12.4),(2.97,11.95,6),(3.69,11,8),(-2.44,4,0),(1.6,4,.34),(.91,4,1.67)]:
                                blood=max(blood,ga(x-dx+.17*sin(z*1.45),.23)*sat(z-bottom)*sat(top-z)*1.4)
                    elif k=='Cornea':
                        d=hypot(u-3.07,z-12.124-.13*sg(x))
                        col=rgb('637567') if d<.15 else (rgb('6d8070') if d>.365 else rgb('bac5a1'))
                    elif k=='Eye':
                        d=hypot(u-3.08,z-12.12-.13*sg(x))
                        col*=1-.71*sat((d-.41)*1.7)
                        col=col.lerp(rgb('809276'),ga(d-.42,.08))
                        col=col.lerp(rgb('4e5e49'),ga(d,.18))
                                            
                        col=col.lerp(rgb('431717'),sat(blood*1.25))
                    elif k=='Raw':blood=.88
                    elif k=='Teeth':col*=1-.67*sat((abs(z-5.26)-.69)*1.5)
                else:
                    col,blood=body_paint(k,col,x,y,z,n)
                col*=max(.18,1+.57*n)
                cache[i,k]=((*col,1),(sat(blood),rough,0,1))
            cols.data[l].color,params.data[l].color=cache[i,k]
def shaders():
    for k,m in mats.items():
        nt=m.node_tree
        no=nt.nodes;links=nt.links
        bs=no.get('Principled BSDF')
        bs.location=(860,100)
        no.get('Material Output').location=(1160,100)
        def node(kind,x,y,**kwargs):
            a=no.new('ShaderNode'+kind)
            a.location=(x,y)
            for name,value in kwargs.items():setattr(a,name,value)
            return a
        def put(v,s):
            if isinstance(v,bpy.types.NodeSocket):links.new(v,s)
            else:s.default_value=v
        def op(kind,a,b,x,y,clamp=False):
            q=node('Math',x,y,operation=kind,use_clamp=clamp)
            put(a,q.inputs[0]);put(b,q.inputs[1]);return q.outputs[0]
        def blend(kind,f,a,b,x,y):
            q=node('MixRGB',x,y,blend_type=kind)
            for i,v in enumerate((f,a,b)):put(v,q.inputs[i])
            return q.outputs[0]
        def texture(f,d,x,y,warp=.2):
            q=node('TexNoise',x,y)
            for name,val in [('Scale',f),('Detail',d),('Roughness',.69),('Distortion',warp)]:put(val,q.inputs[name])
            put(coord,q.inputs[0])
            return q.outputs[0]
        coord=node('TexCoord',-1830,50).outputs['Object']
        color=node('Attribute',-800,730,attribute_name='Underpaint').outputs[0]
        cond=node('Attribute',-1640,820,attribute_name='Condition').outputs[0]
        sep=node('SeparateXYZ',-1440,820)
        put(cond,sep.inputs[0])
        flesh=k in ('Skin','Lid','Raw')
        fine=texture(748 if flesh else 480,2,-1600,-590)
        patch=texture(19,5,-1600,345,1.1)
        grain=texture(127,4,-1600,-75,.53)
        q=node('ValToRGB',-1100,280)
        ramp=q.color_ramp
        ramp.elements[0].position=.25
        ramp.elements[0].color=(.05,.014,.025,1)
        ramp.elements[1].position=.71
        ramp.elements[1].color=(1.52,1.47,1.16,1)
        ramp.elements.new(.41).color=(.37,.22,.21,1) if flesh else (.21,.17,.14,1)
        ramp.elements.new(.53).color=(.87,.91,.75,1)
        put(patch,q.inputs[0])
        base=blend('MULTIPLY',.91 if flesh else (.14 if k=='Eye' else .68),color,q.outputs[0],-473,710)
        if flesh:
            vein=node('TexVoronoi',-1100,-580,feature='DISTANCE_TO_EDGE')

            put(coord,vein.inputs['Vector'])
            put(41,vein.inputs['Scale'])
            # Perturb the vascular network
            offset=node('VectorMath',-1310,-840,operation='SCALE')
            put(patch.node.outputs['Color'],offset.inputs[0]);put(.061,offset.inputs['Scale'])
            warp=node('VectorMath',-1100,-910,operation='ADD')
            put(offset.outputs[0],warp.inputs[0]);put(coord,warp.inputs[1])
            put(warp.outputs[0],vein.inputs['Vector'])
            b=op('MULTIPLY',vein.outputs[0],23,-840,-480)
            base=blend('MULTIPLY',op('SUBTRACT',.63,b,-630,-420,True),base,(.34,.09,.19,1),-212,729)
            bs.inputs['Subsurface Weight'].default_value=.068
            bs.inputs['Subsurface Scale'].default_value=.004
        micro=op('MULTIPLY',grain,3.54,-960,-56)
        speck=op('SUBTRACT',micro,.84,-708,22)
        base=blend('MULTIPLY',.76 if flesh else .54,base,speck,4,708)
        wet=op('ADD',sep.outputs[0],op('MULTIPLY',grain,.99,-1100,1010),-843,1033)
        wet=op('MULTIPLY',op('SUBTRACT',wet,1.02,-631,1033),3.75,-420,1033,True)
        gore=blend('MIX',grain,(.008,.001,.003,1),(.117,.004,.002,1),-170,980)
        if k=='Shirt':
            # Weathered twin chevron transfer over the heart.
            xyz=node('SeparateXYZ',-1570,1610)
            put(coord,xyz.inputs[0])
            cx=op('SUBTRACT',xyz.outputs[0],.089,-1380,1740)
            dist=op('ABSOLUTE',cx,0,-1180,1750)
            local=op('ADD',xyz.outputs[2],op('MULTIPLY',dist,.62,-980,1750),-780,1720)
            for j,h in enumerate((1.343,1.368)):
                band=node('Math',-574,1750-200*j,operation='COMPARE')
                for i,v in enumerate((local,h,.0067)):put(v,band.inputs[i])
                if j:mark=op('ADD',mark,band.outputs[0],-369,1720)
                else:mark=band.outputs[0]
            clip=op('LESS_THAN',dist,.039,-368,1490)
            clip=op('MULTIPLY',clip,op('LESS_THAN',xyz.outputs[1],-.105,-685,1300),-149,1470)
            ink=op('MULTIPLY',op('MULTIPLY',mark,clip,34,1520),speck,215,1450,True)
            base=blend('MIX',ink,base,(.57,.49,.32,1),243,1168)
        out=blend('MIX',wet,base,gore,282,756)
        put(out,bs.inputs['Base Color'])
        r=blend('MIX',wet,sep.outputs[1],(.215,.215,.215,1),120,225)
        put(blend('MULTIPLY',.3,r,speck,432,195),bs.inputs['Roughness'])
        bump=node('Bump',524,-271)
        put(.00085 if flesh else .00068,bump.inputs['Distance'])
        put(.52 if k not in ('Eye','Cornea') else .04,bump.inputs['Strength'])
        put(blend('MIX',.49,grain,fine,162,-289),bump.inputs['Height'])
        put(bump.outputs[0],bs.inputs['Normal'])
def studio():
    scene.render.engine='CYCLES'
    scene.cycles.samples=6
    scene.cycles.max_bounces=3
    scene.cycles.use_denoising=True
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=D.worlds.new('After rain')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.001,.001,.001,1)
    B.mesh.primitive_plane_add(size=500,location=(0,0,-.002))
    floor=C.object;floor.name='Asphalt'
    m=D.materials.new('Slate')
    m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.008,.012,.017,1)
    floor.data.materials.append(m)
    m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.79
    B.object.camera_add()
    scene.camera=C.object
    scene.camera.data.clip_end=500
    for name,p,energy,size,col in [('Window',(-1.75,-1.59,3.22),245,1.32,(1,.82,.62)),('Storm',(1.66,-1.48,2.35),105,1.52,(.43,.68,1)),('Sodium',(1.3,1.1,2.72),380,1.12,(1,.54,.27)),('Sky',(-.8,1,3.75),235,1.86,(.56,.81,1))]:
        B.object.light_add(type='AREA',location=p)
        a=C.object;a.name=name
        a.data.energy=energy*(.48 if name=='Window' else .74);a.data.color=col;a.data.shape='DISK';a.data.size=size
        a.rotation_euler=(V((0,0,1.17))-a.location).to_track_quat('-Z','Y').to_euler()
def view(name,angle=0,close=False,res=640):
    cam=scene.camera
    cam.data.lens=83 if close else 72
    target=V((.015,-.288,1.565) if close else (0,-.085,.846))
    a=radians(angle)
    cam.location=target+V((sin(a),-cos(a),-.025 if close else .26))*(.78 if close else 4.05)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.resolution_x=scene.render.resolution_y=res
    scene.render.filepath=str(renders/(name+'.png'))
    B.render.render(write_still=True)
    note(name)
def proof():
    head()
    for o in pieces:paint(o)
    shaders();studio()
    view('test',9,True,720)
if mode=='head':proof()



# Sternum, sternocleidomastoids and exposed costal wall
def trunk():
    def skin(x,y,z,a,i,j):
        ribs=ga(z-124,10)*ga(abs(a)-.86,.76)
        wave=cos(2.16*(z-2.8*sin(abs(a)*1.6-.81)))
        d=.53*wave*ribs+.14*ns(x,y,z,.67)
        return x+d*sin(a),y-d*cos(a),z
    loft([(101,0,-1,12,8),(112,0,-1,13,9.3),(120,-.3,-2,15,10.2),(128,-.4,-3.6,17,11.3),(135,0,-5,16.3,10.5),(141,0,-6,17,9.6),(145,0,-6,12,8.5),(149,0,-7,6.8,7.25),(152,.3,-12,6.86,7.46),(156,1,-16,6.5,6.75),(159,1,-18,5.8,5.1),(162,1,-19,3.8,3.86)],'Skin',64,7,skin)
    for s in (-1,1):
        strand([(s*1,-14.5,142,.76),(s*2.7,-14.5,149,1.36),(s*4.4,-16.25,152,1.5),(s*5.6,-19.2,157,1.21)],'Skin',12,4)
        
    fuse(.59,4)
    for i in range(4):
        z=119.6+2.88*i
        r=i*.52
        strand([(-4.3,-12.1-r,z-1,.38),(-6.3,-12.7-r,z-.13,.7),(-10.7,-10.65-r,z+.69,.69),(-14.21-r,-7.76,z+2.21,.68),(-15.27-r,-4.13,z+3.46,.21)],'Bone',9,3)
    for i in range(13):
        x=rand(-13,-5)
        z=rand(118,127)
        y=-13.6-.197*(z-120)+.48*(-x-6)
        strand([(x,y,z,rand(.13,.41)),(x+.5,y-.56,z+2,.16),(x+.6,y-.38,z+rand(3.2,5.2),.32)],'Raw',5,2)
    finish('Thorax',3110,393)

arms={1:[(20,-6,142),(32,-17,116),(35,-42,109)],-1:[(-20,-6,142),(-28,.5,112),(-31,-12,88)]}
def arm(s):
    sh,el,wr=map(V,arms[s])
    d=(el-sh).normalized();f=(wr-el).normalized()
    def along(a,b,rows):
        return [(*(a.lerp(b,t)+V((s*dx,dy,0))),w,h) for t,dx,dy,w,h in rows]
    upper=along(sh,el,[(-.16,0,0,3.8,3.45),(.02,.22,0,6.12,6.65),(.26,0,0,6.06,5.63),(.43,0,.24,4.44,5.35),(.61,0,0,4.29,5.46),(.82,-.38,0,3.58,4.5),(.96,0,0,3.66,3.74),(1.08,0,0,2.7,2.67)])
    strand(upper,'Skin',24,3,ref=(s,0,0))
    strand(along(el,wr,[(-.095,0,0,2.82,3.1),(.04,0,0,3.64,3.56),(.22,.2,.11,4.26,4.3),(.39,.25,0,3.74,4.06),(.62,0,0,3,3.19),(.84,0,0,2.4,2.45),(.96,0,0,2.57,2.2),(1.08,0,0,2.4,1.92)]),'Skin',24,3,ref=(s,0,0))
    # Hand frame. Fan the fingers, turn the thumb and flex both distal joints.
    down=V((.15,-.68,-.72) if s==1 else (-.06,-.32,-.945)).normalized()
    side=V((.94,.26,0) if s==1 else (-.48,.88,0))
    side=(side-down*side.dot(down)).normalized()
    up=side.cross(down).normalized()*(-1 if s==1 else 1)
    if s<0 and up.x>0:up=-up
    def hp(u,v,h):return wr+side*u+down*v+up*h
    strand([(*hp(0,v,0),w,h) for v,w,h in [(-1.9,1.88,1.62),(.2,2.87,1.83),(3.3,3.56,1.94),(6.85,3.98,1.61),(8.64,3.55,1.24),(9.16,2.6,.68)]],'Skin',16,3,ref=up)
    nails=[]
    for i,(l,r) in enumerate([(7.44,.925),(8.75,1),(8.2,.91),(6.19,.76)]):
        u=(i-1.5)*1.91
        v=8.75-.28*(i-1)**2
        curl=[.64,.8,1.2,1.52][i]+(.33 if s<0 else 0)
        row=[]
        for t,h,w in [(-.29,.12,.92),(0,.14,1.04),(.24,.02,.875),(.445,-.21,.95),(.59,-.34,.74),(.74,-.62,.8),(.96,-1,.71),(1,-1.05,.44)]:
            p=hp(u*(1+t*.39)+.26*t*sin(i*8+s),v+l*(t-.21*curl*t**3),h*l*.54*curl)
            row.append((*p,r*w))
        strand(row,'Skin',10,3)
        nails.append([(*(V(q[:3])+up*.53+down*.35),w,.17) for q,w in zip(row[-3:],[.23,.54,.27])])
        strand([(*hp(u*.37,-2,1.63),.21),(*hp(u*.73,4,1.83),.38),(*hp(u,v,1.12),.31)],'Skin',7,3)
    strand([(*hp(x,v,h),w) for x,v,h,w in [(-1,1,-.3,1.68),(-2.87,3.9,-.49,1.87),(-4.85,5,-1.39,1.39),(-6,6.33,-2.36,1.02),(-6.56,8.52,-3.05,.99),(-6.31,9.92,-3.83,.58)]],'Skin',12,3)
    o=fuse(.32,4)
    for v,normal in zip(o.data.vertices,[vert.normal.copy() for vert in o.data.vertices]):
        x,y,z=v.co
        v.co+=normal*(.154*ns(x,y,z,.58)+.078*ns(x,y,z,1.64))
    for row in nails:strand(row,'Nail',6,1,ref=up)
    finish('Fingers & arm '+str(s),3280,321)
def distress(a,seed):
    return .66*sin(7*a+.5*seed)+.61*sin(14*a+seed)+.43*sin(35*a-1.3*seed)+.27*sin(53*a+seed)
def rags():
    rows=[(92,.4,0,18.72,13.54),(100,0,0,17.92,12.83),(106,.12,0,16.31,11.23),(113,-.16,-.87,15.1,10.51),(122,-.55,-2,16.9,11.9),(130,-.31,-3.5,18.45,12.59),(137,0,-5,20.23,13.07),(142,0,-6,22.43,11.73),(145,0,-6,21.1,10.1),(148.34,0,-7,14.61,9.92),(148.87,0,-8,8.7,8.4)]
    def cloth(x,y,z,a,i,j):
        fr=cos(a)
        hem=ga(z-92,6)
        top=ga(z-149,2.5)
        z+=hem*(2.36*distress(a,2)+2.5*sin(a*3)-3.5*ga(a-1.1,.21)-4*ga(a+.31,.16))-top*(3.28*ga(a,.81)+.61*sin(3*a))
        folds=.7*sin(10*a+.12*z+sin(z*.39+a*4))+.46*cos(15*a-.31*z)+.27*sin(29*a+sin(z*.22))
        folds*=.44+.67*ga(z-101,11)+.34*ga(z-138,6)
        folds+=.46*ga(z-101,9)*sin(1.48*z+4*sin(2*a))+.49*ga(z-133,10)*sin(1.24*z+12*abs(a))
        folds+=.19*ns(x,y,z,.73)
        return x+sin(a)*folds,y-fr*folds,z
    n=96
    def hole(i,j):
        a=tau*((i+.5)/n-.5)
        z=interp(rows,(j+.5)/6)[0]
        return (hypot((a+.86)/.67,(z-125+4*sin(a*3))/10)<1+.13*distress(a*2,z) or
            (abs(a-.45)<.14+.09*sin(z) and 102<z<109) or (abs(a-2.69+.02*(z-131))<.095+.07*sin(z) and 123<z<139) or (j<3 and i in (27,39,51,61,72)))
    top=loft(rows,'Shirt',n,6,cloth,False,cut=hole)
    def band(o,sel):
        o.data.materials.append(mat('Tape'))
        for p in o.data.polygons:
            if sel(p):p.material_index=1
    band(top,lambda p:108<p.center.z<111.6 or 112.6<p.center.z<113.6)
    # Rib-knit collar binding
    rim=[V(v.co) for v in top.data.vertices[-n:]]
    grid([[p+V((sin(tau*i/n-pi)*d,-cos(tau*i/n-pi)*d,h)) for i,p in enumerate(rim)] for d,h in [(.65,-1.05),(.48,.08),(.29,.64),(-.28,.44),(-.42,-.49)]],'Trim')
    for s in (-1,1):
        sh,el,wr=map(V,arms[s])
        axis=(el-sh).normalized()
        bx=V((0,-1,0)).cross(axis).normalized()
        by=axis.cross(bx)
        rings=[]
        for j,(t,w) in enumerate(samples([(-.237,.026),(-.151,5.63),(-.012,7.6),(.18,7.19),(.36,6.74),(.48,6.54),(.59 if s>0 else .51,6.63)],3)):
            ring=[]
            for i in range(48):
                a=tau*i/48
                rip=distress(a,s)
                h=(j/18)**5*((1.5 if s>0 else 3.27)*rip+1.52*sin(3*a+s))
                r=w+sat(j/7)*(.46*sin(8*a+sin(18*t))+.34*cos(t*31+3*sin(a))+.23*sin(19*a+t*7))
                ring.append(sh.lerp(el,t)+axis*h+(bx*cos(a)+by*sin(a))*r)
            rings.append(ring)
        sleeve=grid(rings,'Shirt',False,lambda i,j:j>14 and i in (12,22,23,41))
        band(sleeve,lambda p:10*48<=p.index<13*48)
    finish('High visibility',7420,803)


def legs():
    loft([(79,0,1.8,9.3,7.7),(84,0,1,14.4,11.06),(92,0,0,15.95,11.3),(99,0,0,14.24,10.7)],'Canvas',36,4)
    for s in (-1,1):
        def row(x,y,z,w,d):return (z,s*x,y,w,d)
        cuff=13 if s<0 else 31
        rows=[row(13,2,cuff,6.37,6.7),row(13,2,cuff+3.4,6.6,6.87)]
        if s<0:rows+=[row(13,2,23,5.63,6.12),row(12.61,1.73,34,6.39,7.61)]
        rows+=[row(12,0,41,6.16,7.23),row(11.57,-1.7,48,6.55,7.1),row(11.34,-2,52,6.28,7.36),row(10.91,-1.37,57,6.86,7.69),row(10.31,0,66,7.11,8.27),row(9.46,.63,76,8.34,9.68),row(8.42,.89,86,8.66,10.4),row(7.36,0,95,7.3,9.72)]
        def hem(x,y,z,a,i,j):
            return x,y,z+ga(z-cuff,3.54)*(distress(a,s)*(1.02 if s<0 else 2.71)+sin(2*a)*1.5)
        loft(rows,'Canvas',44,5,hem)
    o=fuse(.68,3)
    for v,normal in zip(o.data.vertices,[vert.normal.copy() for vert in o.data.vertices]):
        x,y,z=v.co
        a=atan2(abs(x)-11,-y)
        w=.42*sin(9*a+.132*z+.71*sin(z*.47))+.24*cos(15*a-.23*z)
        w+=(.86*ga(z-51,8)+.68*ga(z-18,8)+.51*ga(z-82,7))*sin(z*1.35+3.4*sin(2*a)+.4*sin(6*a+z))
        w+=.32*ns(x,y,z,.42)
        v.co+=normal*w
    for s in (-1,1):
        # patch pocket and flap
        for z,h in [(69,6.79),(74,2.1)]:
            loft([(z+h*t,s*(17.45-t*.32),.58,1.28*w,5.86*w) for t,w in [(-1,.8),(-.83,1),(.85,1),(1,.92)]],'Canvas',16,1,e=.43)
        strand([(s*18.6,0,73.6,.59),(s*19.1,0,73.6,.48)],'Steel',8)
        strand([(s*(17.5-abs(z-51)*.028),-.75+.36*sin(.66*z),z,.23) for z in range(39,62,2)],'Canvas',5)
    finish('Fatigues',6000,790)
    # Bare shin, ankle bones, arch and splayed toes
    loft([(2,13,2,2.5,3),(6,13,2,3.87,4.23),(9,13,2,3.61,3.73),(13,13,2,2.95,3.66),(22,12.85,2,3.66,4.51),(31,12.55,2,4.52,5.5),(37,12,1,4.89,5.64)],'Skin',22,4)
    strand([(13,6,3.66,1.7,2.29),(13,3,4,3.48,3.89),(13,-1,4.48,3.61,4.09),(13.5,-6,3.74,3.76,3.04),(13.46,-11,2.68,5.02,2.26),(13,-14,2.28,4.85,1.96),(13,-15,2.21,3.5,1.55)],'Skin',20,3,ref=(0,0,1))
    for i in range(5):
        x=9.41+1.98*i
        w=1.27-i*.11
        strand([(x,-12,2.1,w),(x,-15.5+.32*i,1.88,w),(x+.25,-18.34+.65*i,1.52,w*.91),(x+.18,-19.11+.78*i,1.44,.64*w)],'Skin',9,2)
    fuse(.36)
    finish('Exposed tibia',1340,154)
    def boot(rows,k):
        return loft([(z,-13,y,w,d) for z,y,w,d in rows],k,28,2,e=.74)
    boot([(.28,-6.2,5.1,13.4),(.5,-6.2,5.51,13.92),(2.38,-6.2,5.52,13.94),(2.68,-6.2,5.21,13.64)],'Sole')
    boot([(2.32,-6.2,5.28,13.65),(3,-6.2,5.29,13.55),(5.5,-6,5.12,13.16),(6.67,-5.43,4.84,12.55),(7.36,-2.06,4.53,9.23),(10.2,.23,4.41,6.56),(13,1.1,4.77,6.06),(17,1.26,4.9,5.89)],'Leather')
    boot([(2.15,-6.16,5.55,13.96),(2.68,-6.16,5.47,13.82)],'Cord')
    for i in range(4):
        for s in (-1,1):
            strand([(-13+s*3.1,-8.51+1.04*i,7+i*1.41,.21),(-13,-9.3+1.08*i,8+i*1.41,.245),(-13-s*3,-7.61+1.04*i,8.5+i*1.41,.21)],'Cord',6,2)
    finish('Left boot',1480,188)
def body_paint(k,c,x,y,z,n):
    blood=0
    if k in ('Shirt','Tape','Trim'):
        wound=ga(x+11,8.72)*ga(z-124,12.57)*sat((2-y)*.34)
        blood=max(wound*1.42,ga(x-23,5.5)*ga(z-132,6.3),ga(z-147,4)*ga(x-3,6.31)*sat(-y*.23))
        for dx,b in [(-13,99),(-8,105),(-6,101),(-4,115),(6,133)]:
            blood=max(blood,ga(x-dx+.55*sin(.4*z),.66)*sat((z-b)*.42)*sat((124-z)*.59)*sat(-y*.23))
        c*=.93-.54*sat((106-z)/13)-.27*sat(n*3)
        c=c.lerp(rgb('3e1713'),sat(blood*1.23))
    if k=='Canvas':
        c*=.78+.38*ga(z-51,6)-.48*sat((42-z)/22)
        blood=.82*ga(z-70,16)*ga(x+14,4.77)
    if k=='Skin':
        if abs(x)<18 and 110<z<137:
            blood=ga(x+10,9.21)*ga(z-125,10)*1.56
        blood=max(blood,ga(x+30,9)*sat((101-z)/23),ga(x-35,12)*sat((-y-36)/19),ga(z-18,4)*ga(x-13,5.9),ga(z-152,4.2)*ga(x,9)*.81)
        c=c.lerp(rgb('42211f'),sat(blood*1.01))
        if z<10:c*=.51
    if k=='Bone':blood=.83*sat((abs(x)-10)/4)+.44*sat(n*3)
    return c,blood
def sculpt():
    head();trunk()
    for s in (-1,1):arm(s)
    rags();legs()
    for o in pieces:paint(o)
    shaders()
    note('Sculpt',sum(len(o.data.polygons) for o in pieces))
if mode=='body':
    sculpt();studio()
    view('body',0,False,800);view('turn',-45,False,800);view('test',10,True,720)



# A shared atlas with extra texel density in the skull and hands.
def atlas():
    for o in pieces:
        active(o)
        scale=2.47 if o.name=='Skull' else 1.18 if 'arm' in o.name else 1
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
            start=V((3+count*.3,2))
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
    B.uv.pack_islands(rotate=True,rotate_method='CARDINAL',margin_method='FRACTION',margin=.00165,shape_method='CONVEX')
    B.object.mode_set(mode='OBJECT')
    note('Unwrapped')
def skeleton():
    ad=D.armatures.new('Biped')
    rig=D.objects.new('Walker',ad)
    scene.collection.objects.link(rig)
    active(rig)
    B.object.mode_set(mode='EDIT')
    def bone(name,p,q,parent=None):
        b=ad.edit_bones.new(name);b.head=V(p)*.01;b.tail=V(q)*.01
        if parent:b.parent=ad.edit_bones[parent]
    bone('Root',(0,0,0),(0,0,14))
    bone('Hips',(0,0,88),(0,0,104),'Root')
    bone('Spine',(0,0,104),(0,-2,121),'Hips')
    bone('Chest',(0,-2,121),(0,-7,146),'Spine')
    bone('Neck',(0,-7,146),(1,-17,155),'Chest')
    bone('Head',(1,-17,155),(2,-21,175),'Neck')
    for s,side in [(1,'.L'),(-1,'.R')]:
        sh,el,w=arms[s]
        bone('Clavicle'+side,(0,-6,144),sh,'Chest')
        bone('UpperArm'+side,sh,el,'Clavicle'+side)
        bone('Forearm'+side,el,w,'UpperArm'+side)
        bone('Hand'+side,w,(37,-50,101) if s==1 else (-32,-16,77),'Forearm'+side)
        hip=(s*9,0,88);knee=(s*11.5,-2,50);ankle=(s*13,2,8)
        bone('Thigh'+side,hip,knee,'Hips')
        bone('Shin'+side,knee,ankle,'Thigh'+side)
        bone('Foot'+side,ankle,(s*13,-14,3),'Shin'+side)
    B.object.mode_set(mode='OBJECT')
    return rig
def weights(o,rig):
    # Automatic partition of unity along anatomical chains. Keep rigid teeth and hardware.
    groups={b.name:o.vertex_groups.new(name=b.name) for b in rig.data.bones}
    def chain(distance,start,*knots):
        last=start
        for at,span,key in knots:
            t=sat(.5+(distance-at)/span)
            if t==0:return {last:1}
            if t<1:
                t=t*t*(3-2*t)
                return {last:1-t,key:t}
            last=key
        return {last:1}
    for v in o.data.vertices:
        p=v.co*100;x,y,z=p
        s=sg(x);side='.L' if s==1 else '.R'
        if o.name=='Skull':w={'Head':1}
        elif o.name in ('Fatigues','Exposed tibia','Left boot'):
            w=chain(z,'Foot'+side,(9,10,'Shin'+side),(50,19,'Thigh'+side),(86,19,'Hips'))
        elif 'arm' in o.name or (o.name=='High visibility' and abs(x)>16.3 and z>118):
            sh,el,wr=map(V,arms[s])
            a=(p-el).dot((el-sh).normalized()+(wr-el).normalized())*.52
            if a>6:
                w=chain((p-wr).dot((wr-el).normalized()),'Forearm'+side,(0,9,'Hand'+side))
            else:
                w=chain(a,'Clavicle'+side,(-21,17,'UpperArm'+side),(0,16,'Forearm'+side))
            if o.name=='High visibility':
                t=sat((abs(x)-16.3)/5.7)
                w={k:v*t for k,v in w.items()}
                w['Chest']=1-t
        else:
            w=chain(z,'Hips',(104,16,'Spine'),(121,24,'Chest'),(149,7,'Neck'),(155,7,'Head'))
        for key,val in w.items():
            if val>0:groups[key].add([v.index],val,'REPLACE')
    o.parent=rig
    o.modifiers.new('Skin','ARMATURE').object=rig
def animate(rig):
    scene.render.fps=24
    scene.frame_start=1;scene.frame_end=25
    def turn(b,x=0,y=0,z=0):
        p=rig.pose.bones[b]
        q=p.bone.matrix_local.to_quaternion()
        p.rotation_quaternion=q.inverted()@Euler(tuple(map(radians,(x,y,z)))).to_quaternion()@q
        p.keyframe_insert('rotation_quaternion',frame=frame,group=b)
    for frame in range(1,26):
        t=tau*(frame-1)/24;c=cos(t);h=sin(t)
        turn('Hips',0,1.8*h,-4*c)
        turn('Spine',3+1.6*sin(2*t),-4+3*h,4*c)
        turn('Chest',2*cos(2*t),1.5*sin(t-.4),5*cos(t-.26))
        turn('Neck',-4+2*sin(2*t-.3),1,-3*c)
        turn('Head',-3+3*cos(2*t-.91),3*cos(t-.63),5*sin(t))
        for s,side in [(1,'.L'),(-1,'.R')]:
            bend=max(0,-s*h)**1.35*(26 if s>0 else 17)
            thigh=-s*13*c-4-.56*bend
            knee=6+bend
            turn('Thigh'+side,thigh,-1.2*h)
            turn('Shin'+side,knee)
            turn('Foot'+side,-thigh-knee+max(0,s*h)*2+.28*bend)
            turn('Clavicle'+side,0,0,2.4*sin(t))
            turn('UpperArm'+side,s*10*cos(t-.37)-4,2*s*sin(t),-4*s)
            turn('Forearm'+side,-6+4*s*sin(t-.8))
            turn('Hand'+side,8*s*sin(t-.9),4*c)
        p=rig.pose.bones['Hips']
        p.location=p.bone.matrix_local.to_quaternion().inverted()@V((.022*h,.008*sin(2*t),-.018-.015*cos(2*t)))
        p.keyframe_insert('location',frame=frame,group='Hips')
    rig.animation_data.action.name='Shamble'
    scene.frame_set(2)


if mode=='draft':
    sculpt()
    atlas()
    rig=skeleton()
    for o in pieces:weights(o,rig)
    animate(rig);studio()
    view('pose',0,False,820);view('pose_turn',-42,False,800);view('profile',83,False,750);view('test2',14,True,740)



def bake():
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
    for typ in ['Albedo','Normal','ORM']:
        note('Start',typ)
        im=D.images.new('Walker_'+typ,2048,2048,alpha=False)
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
                ao.inputs['Distance'].default_value=.072
                ao.samples=12
                nt.links.new(ao.outputs['AO'],combine.inputs[0])
                nt.links.new(bs.inputs['Roughness'].links[0].from_socket,combine.inputs[1])
                combine.inputs[2].default_value=0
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
    m=D.materials.new('Walker | Road crew')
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



def build():
    sculpt();atlas()
    images=bake()
    for im in images:im.use_fake_user=True
    B.wm.save_as_mainfile(filepath=str(work/'transfer.blend'))
if mode in ('final','bake'):build()


def ground(rig):
    for frame in range(1,26):
        scene.frame_set(frame)
        deps=C.evaluated_depsgraph_get()
        h=min(v.co.z for o in pieces if o.name in ('Exposed tibia','Left boot') for v in o.evaluated_get(deps).data.vertices)
        p=rig.pose.bones['Hips']
        p.location+=p.bone.matrix_local.to_quaternion().inverted()@V((0,0,-h+.001))
        p.keyframe_insert('location',frame=frame,group='Hips')
    scene.frame_set(2)
def export(rig,objects,name):
    active(rig)
    for o in objects:o.select_set(True)
    path=models/(name+'.glb')
    B.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_animations=True,
        export_animation_mode='ACTIONS',export_frame_range=True,export_force_sampling=True,
        export_vertex_color='NONE',export_tangents=True,export_image_format='AUTO',export_leaf_bone=False)
    check(path)
def check(path):
    with open(path,'rb') as f:
        assert f.read(4)==b'glTF'
        f.seek(12)
        length,kind=struct.unpack('<I4s',f.read(8))
        doc=json.loads(f.read(length))
    prim=[p for m in doc['meshes'] for p in m['primitives']]
    count=sum(doc['accessors'][p['indices']]['count']//3 for p in prim)
    m=doc['materials'][0]
    note(path.name,count,'triangles',len(doc['skins'][0]['joints']),'joints',len(prim),'draws',m,[(a['name'],len(a['channels'])) for a in doc['animations']])
    assert count < (4000 if 'lod' in path.name else 40000)
    assert all({'WEIGHTS_0','JOINTS_0','TEXCOORD_0','TANGENT'}<=set(p['attributes']) for p in prim)
    assert all('bufferView' in i for i in doc['images'])
    assert 'normalTexture' in m and 'occlusionTexture' in m and 'metallicRoughnessTexture' in m['pbrMetallicRoughness']
    return doc
def refine_lod_uv(low):
    # Edge collapse occasionally folds UVs back at a seam. Contract only those
    # triangles inside their original painted neighbourhood, leaving UV0 on
    # the full-resolution mesh and the common texture images unchanged.
    active(low)
    scene.tool_settings.use_uv_select_sync=True
    for attempt in range(16):
        B.object.mode_set(mode='EDIT')
        B.mesh.select_mode(type='FACE')
        B.mesh.select_all(action='DESELECT')
        B.uv.select_overlap()
        B.object.mode_set(mode='OBJECT')
        faces=[p for p in low.data.polygons if p.select]
        note('Distance UV folds',len(faces))
        if not faces:break
        uv=low.data.uv_layers.active.data
        for p in faces:
            pts=[uv[i].uv.copy() for i in p.loop_indices]
            center=sum(pts,V((0,0)))/3
            for i,pt in zip(p.loop_indices,pts):uv[i].uv=pt.lerp(center,.22)
    scene.tool_settings.use_uv_select_sync=False
    low.data.update()
def assemble():
    global scene
    if mode!='final':
        B.wm.open_mainfile(filepath=str(work/'transfer.blend'))
        scene=C.scene
        pieces[:]=[o for o in scene.objects if o.type=='MESH']
    m=baked_material([D.images['Walker_'+k] for k in ('Albedo','Normal','ORM')])
    rig=skeleton()
    lod=[]
    for o in pieces:
        o.data.materials.clear()
        o.data.materials.append(m)
        copy=duplicate(o)
        simplify(copy,o['budget'])
        weights(copy,rig)
        weights(o,rig)
        lod.append(copy)
    animate(rig);ground(rig)
    high=merge(pieces,'Road crew | Walker')
    low=merge(lod,'Road crew | Distance')
    for o in (high,low):
        o.data.materials.clear()
        o.data.materials.append(m)
        active(o)
        B.object.vertex_group_normalize_all(lock_active=False)
    refine_lod_uv(low)
    m.node_tree.nodes.active=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name=='Walker_Albedo')
    note('Triangles',len(high.data.polygons),len(low.data.polygons))
    export(rig,[high],'walker')
    export(rig,[low],'walker_lod')
    low.hide_render=True;low.hide_set(True)
    studio()
    active(rig)
    rig.data.display_type='OCTAHEDRAL'
    for ob in scene.objects:
        if ob.type in ('LIGHT','CAMERA'):ob.hide_set(True)
    for screen in D.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.region_3d.view_distance=2.95
                space.region_3d.view_location=(0,0,.87)
                space.region_3d.view_rotation=Euler((radians(77),0,radians(-25))).to_quaternion()
                space.shading.color_type='TEXTURE'
                space.overlay.show_overlays=False
    scene.cycles.samples=16
    scene.render.resolution_x=scene.render.resolution_y=1024
    cam=scene.camera
    cam.data.lens=72
    target=V((0,-.085,.846))
    cam.location=target+V((sin(radians(-32)),-cos(radians(-32)),.26))*4.05
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    B.wm.save_as_mainfile(filepath=str(models/'walker.blend'))
    return high,low
def gallery(high,low,preview=False):
    n=680 if preview else 1024
    prefix='check_' if preview else ''
    scene.cycles.samples=5 if preview else 16
    high.hide_render=False;low.hide_render=True
    for name,angle in [('front',0),('three_quarter',-32),('side',90),('back',180),('face_closeup',-4)]:
        view(prefix+name,angle,name=='face_closeup',n)
    low.hide_render=False;high.hide_render=True
    view(prefix+'lod_three_quarter',-32,False,n)
    low.hide_render=True;high.hide_render=False
def verify():
    for name in ('walker','walker_lod'):
        B.wm.read_factory_settings(use_empty=True)
        path=models/(name+'.glb')
        check(path)
        B.import_scene.gltf(filepath=str(path))
        mesh=next(o for o in C.scene.objects if o.type=='MESH')
        rig=mesh.find_armature()
        assert rig and len(rig.data.bones)>=20
        assert rig.animation_data and D.actions
        action=next(a for a in D.actions if 'Shamble' in a.name)
        assert action.frame_range[1]-action.frame_range[0]>=23
        tex=[n.image for n in mesh.active_material.node_tree.nodes if n.type=='TEX_IMAGE']
        assert len(tex)>=3 and all(tuple(i.size)==(2048,2048) for i in tex)
        note('Fresh scene',name,mesh.name,[(i.name,tuple(i.size)) for i in tex],action.name,tuple(action.frame_range))
        rig.animation_data.action=action
        def pose(t):
            C.scene.frame_set(t)
            me=mesh.evaluated_get(C.evaluated_depsgraph_get()).data
            co=np.empty(len(me.vertices)*3,dtype=np.float32)
            me.vertices.foreach_get('co',co)
            return co
        start=pose(round(action.frame_range[0]))
        change=np.max(abs(start-pose(round(action.frame_range[0]+12))))
        drift=np.max(abs(start-pose(round(action.frame_range[1]))))
        note('Motion',change,'loop error',drift)
        assert change>.1 and drift<.001
if mode in ('final','assemble','check','distance'):
    high,low=assemble()
    if mode=='distance':
        view('face_closeup',-4,True,1024)
        high.hide_render=True;low.hide_render=False
        view('lod_three_quarter',-32,False,1024)
    elif mode!='assemble':gallery(high,low,mode=='check')
if mode=='render':
    B.wm.open_mainfile(filepath=str(models/'walker.blend'))
    scene=C.scene
    gallery(D.objects['Road crew | Walker'],D.objects['Road crew | Distance'])
if mode in ('final','verify','distance'):verify()





