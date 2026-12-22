"""Run with Blender 5.3 -b --factory-startup -P this_file.py -- final"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from warden_pipeline import *
def helmet():
    tx=headpiece((0,-27,138),(1.6,1.53,1.51),(-14,-6,-4))
    loft([(14.9,0,-.8,10.48,12.58),(15.6,0,-.86,10.7,12.77),(17,0,-.55,10.3,12.2),(21,0,0,9.96,11.31),(24,0,.1,8.05,9.4),(26.05,0,.12,4.6,5.33),(26.63,0,0,.5,.5)],'Enamel',48,3,e=.84)
    loft([(14.85,0,-.9,10.62,12.7),(15,0,-.9,10.92,12.94),(15.7,0,-.9,10.91,12.95),(16,0,-.9,10.43,12.57)],'Rim',48,1,e=.84)
    loft([(16.5,0,-.57,10.48,12.35),(17.36,0,-.51,10.4,12.31)],'Ochre',48,1,cap=False,e=.84)
    for s in sides:
        box((9.08*s,1.1,10.34),(2.8,9,10.85),'Plate',1.22,(-13,0,0))
        pin((s*9.5,-1,14),(s*11.6,-1,14),2.24,'Black',20)
        pin((s*11.6,-1,14),(s*11.84,-1,14),1.31,'Rim')
        pin((s*11.84,-1,14),(s*12,-1,14),.71,'Steel',6)
        tube([(9*s,-1,10,.64),(7.5*s,-4,4,.63),(5*s,-6,1,.54),(s*2,-6.8,-.4,.51)],'Black')
        # Torn laminate follows the curvature of the brow.
        rr=[[] for _ in range(4)]
        for i in range(29):
            t=i/28;a=.08+1.41*t
            top=15.25-.77*t
            bottom=top-((.26 if i<9 else 1.15)+rand(-.24,.98)+10*t**3+(3.1 if s==1 and i in (9,10,12,17,18) else 0))
            for j in range(4):
                z=mix(bottom,top,j/3)
                rr[j].append((s*(10.78*sin(a)+.11*(top-z)), -1-13.27*cos(a)-.13*(top-z),z))
        grid(rr,'Glass',closed=False,flip=s<0)
        strand([(*p,.104) for p in rr[0]],'Edge',5)
        for i in (11,20,24):
            strand([(*rr[j][i+j%2],.058) for j in range(4)],'Edge',4)
    for sign in (-1,1):
        for i in range(4):
            a=.68+i*.135
            tube([(sign*(8.7-.41*i),-4.1,21,.14),(sign*(8.45-.4*i),-3.72,22,.15),(sign*(8-.45*i),-3.21,23,.09)],'Black',6)
    for dx in (0,.25):
        tube([(3+dx,-13.22,15.77,.16),(2+dx,-12.7,17.92,.17),(3.8+dx,-11.57,19.93,.19),(3+dx,-11.29,21.5,.14),(4+dx,-9.6,23.1,.07)],'Black' if not dx else 'Rim',5,1)
    end('Shattered laminate',8200,'Head',tx,True)
def legs():
    for s in sides:
        y=-s*6;x=21*s
        def folds(x,y,z,a,i,j):
            d=(.83*sin(8*a+.27*z)+.58*sin(15*a-.15*z)+1.2*sin(1.19*z+3*sin(a*3+z*.15)))*(.4+.51*ga(z-51,14)+.46*ga(z-26,6))
            return x+d*sin(a),y-d*cos(a),z
        loft([(18,x,y,8,9),(26,x,y,10,10),(37,s*20,y-3,9.5,9.9),(46,s*19,y-5,10,11),(56,s*18,y-4,10.8,12),(69,s*15,y*.57,13.7,14),(80,s*13,1,14,15),(88,s*12,1,13,14)],'Canvas',42,5,folds)
        end('Fatigues',4400,'leg'+str(s))
        def boot(rows,k):
            loft([(z,x,y+j,a,b) for z,j,a,b in rows],k,32,2,e=.59)
        boot([(.63,-7,9,17),(1,-7,9.34,17.5),(4,-7,9.34,17.52),(4.5,-7,9.05,17)],'Black')
        boot([(4,-7,9,17),(7,-7,9,17),(9,-6.5,8.89,16.56),(11,-5.7,8.57,15.2),(14,-1,8.51,10.7),(22,0,9.1,10),(26,0,9.5,10.5)],'Leather')
        for i in range(7):box((x,y-21+i*4.5,.62),(16,2.9,1.24),'Black')
        for i in range(4):
            for h in sides:
                pin((x-4*h,y-16+i*1.38,12+i*2.7),(x+4*h,y-14.5+i*1.38,14.7+i*2.7),.51,'Cord',7)
        for z in (24,33,48):
            boot([(z,-3,9.96,11.25),(z+3,-3,10.25,11.65)],'Black')
        for z,d,h in [(32,14,12),(44,16,15)]:
            box((x-s,y-d,z),(16,5,h),'Plate',2.24)
            box((x-s,y-d-2.4,z),(9,2.1,h*.69),'Enamel',.84)
            for a in sides:pin((x-s+6*a,y-d-2,z),(x-s+6*a,y-d-3,z),.73,'Rim',7)
        end('Patrol boots',4300,'Shin'+str(s),flat=True)
def torso():
    loft([(74,0,2,20,14),(84,0,1,24,17),(93,0,-3,27,22),(102,-2,-3,29,25),(115,0,-2,32,22),(128,0,-1,36,23),(136,0,1,34,21),(143,0,1,25,18),(151,0,0,13,14)],'Skin',38,3)
    bulb((-12,-18,100),(19,13,13))
    bulb((10,-17,98),(16,13,12))
    tube([(0,-3,137,19),(0,-14,146,16),(0,-24,151,12)],'Skin',20)
    for s in sides:
        bulb((s*24,-2,107),(9,19,12))
        for i in range(5):bulb((s*rand(14,26),rand(-22,-16),rand(95,109)),rand(3,7))
    unify(.82,.83)
    for i in range(14):
        x=rand(-23,19)
        tube([(x,-26,112,1.23),(x+1,-30,105,.65),(x+4,-31,101,.36),(x+3,-29,94,.07)],'Vein' if i%2 else 'Raw',7)
    for s in sides:
        for i in range(3):
            tube([(s*(6+i),16,142,1.52),(s*(4+i),12,149,1.19),(s*(5+i),2,152,.89),(s*(6+i),-9,151,.21)],'Muscle',8)
    end('Breach',13400,'body')
    loft([(78,0,0,27,19),(80,0,0,29,21),(90,0,0,29,22),(91,0,0,27,20)],'Black',32,2,e=.68)
    box((0,-23,85),(13,4,8),'Steel')
    box((0,-25,85),(9,1,5),'Black')
    for s in sides:
        for i in range(5):
            a=s*(.47+i*.53)
            t=len(parts)
            box((0,0,0),(10,7,14),'Canvas',1)
            box((0,-3.5,4),(10,2,5),'Plate')
            box((0,-4,0),(2,1.3,8),'Black')
            pin((0,-4,-1),(0,-5,-1),.79,'Rim')
            transform_parts(tr((30*sin(a),-22*cos(a),82))@rot(0,0,degrees(a)),t)
    end('Webbing',4700,'Hips',flat=True)
    for i,(z,r,d) in enumerate([(108,34,29),(116,37,29),(125,39,30),(137,34,26)]):
        def bend(x,y,h,a,u,j):
            dip=(abs(sin(a))*7-4)*cos(a)**2
            return x,y,h+dip+(.8*sin(a*4) if i==0 else 0)
        loft([(z,0,-2,r-2,d-2),(z+1,0,-2,r,d),(z+8,0,-2,r-.8,d-1),(z+11,0,-2,r-3,d-3)],'Plate' if i%2==0 else 'Enamel',44,2,bend,e=.63)
        loft([(z+1,0,-2,r+.26,d+.25),(z+1.73,0,-2,r+.2,d+.23)],'Rim',44,1,bend,False,e=.63)
    for s in sides:
        for i in range(3):
            box((s*22,-28,118+10*i),(7,5,7.5),'Black',.81,(0,-s*12,s*22))
            box((s*22,-31,118+10*i),(5,1.7,3),'Ochre',.38,(0,-s*12,s*22))
        for i in range(5):pin((s*17,-28,110+i*6),(s*17,-32,110+i*6),.83,'Steel',8)
    box((0,-32,128),(31,3,10),'Black')
    for i in range(3):box((0,-32.6,108+i*3),(12,2,1.3),'Steel')
    for s in sides:
        box((s*13,26.6,125),(6,4,34),'Black',.6,(4,s*6,-s*12))
        for i in range(4):box((s*13,28,112+i*7),(7,3,2),'Steel')
        for i in range(3):box((s*6,28,120+i*5),(13,2,2),'Tape',.3,(0,s*21,0))
    end('Ballistic cuirass',9000,'Chest',flat=True)
def marking(word,p,h):
    font=D.curves.new('Stamp','FONT');font.body=word;font.align_x='CENTER';font.align_y='CENTER';font.size=h;font.offset=h*.014;font.extrude=.07;font.resolution_u=4
    o=D.objects.new('Mark',font);scene.collection.objects.link(o);active(o);B.object.convert(target='MESH')
    o.data.transform(tr(p)@rot(90));o.data.materials.append(mat('Tape'));parts.append(o)
def shield():
    tx=tr((50,-62,77))@rot(-4,7,9)
    def panel(x,y,z,b,d,h,k):
        o=box((x,y,z),(b,d,h),k,1.31)
        if b>25:
            bm=bmesh.new();bm.from_mesh(o.data)
            bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>24 and abs(e.verts[0].co.x-e.verts[1].co.x)>20],cuts=10,use_grid_fill=True)
            bm.to_mesh(o.data);bm.free()
    panel(0,0,0,57,4,109,'Enamel')
    for s in sides:
        panel(s*27,-2,0,3.8,5.5,108,'Steel')
        panel(0,-2,s*53,51,5,4,'Rim')
        for z in range(-48,52,9):pin((27*s,-4,z),(27*s,-5.7,z),.94,'Rim',7)
        for z in [-39,-20,0,22,44]:
            panel(21*s,-2,z,4,3,14,'Plate')
        for i in range(3):
            box((s*10.4,-3.15,-29-i*6),(23,1.35,3.7),'Ochre',.15,(0,-s*23,0))
    panel(0,-3,32,44,5,16,'Rim')
    panel(0,-5,32,40,2,12,'Black')
    panel(0,-6.8,32,38,1,9,'Glass')
    for x in [-15,-5,5,15]:panel(x,-7.7,32,1.61,2.4,11,'Steel')
    panel(0,-3.1,13,48,3,13,'Black')
    marking('POLICE',(0,-4.72,13),11)
    marking('09',(0,-2.16,-9),21)
    for s in sides:
        for i in range(3):
            pin((s*20,-5,27+i*5),(s*20,-7,27+i*5),.7,'Steel',8)
        box((s*12,4,0),(6,4,83),'Plate')
        for z in range(-38,42,12):pin((s*12,5,z),(s*12,7,z),1.2,'Rim',7)
    for i in range(36):
        x=rand(-23,23);z=rand(-48,48)
        if 5<z<42:continue
        pin((x,-2.11,z),(x+rand(-6,4),-2.14,z+rand(-4,8)),rand(.06,.27),'Rim',5)
    for x,z in [(-15,-4),(-12,-7),(18,1),(14,-19),(17,0),(-19,19),(-20,-23)]:
        pin((x,-2,z),(x,-2.65,z),1.46,'Rim')
        pin((x,-2.6,z),(x,-3,z),1.14,'Black')
    # Torn fascia curls over the edge of the shield
    for i in range(10):
        z=rand(-24,17)
        tube([(-3,15,z*.42,4),(-23,12,z,3.1),(-29,6,z-3,2.3),(-30,-4,z-6,1.64),(-25,-6,z-8,1.17),(-17,-2,z-12,.12)],'Wet' if i%3 else 'Fat')
    for o in parts:
        for v in o.data.vertices:
            x,y,z=v.co
            v.co.y+=.009*x*x+.23*ns(x,y,z,.16)
    end('Barricade 09',14600,'Fore1',tx,True)
def arms_build():
    for s in sides:
        sh,el,wr=joints[s]
        limb(sh,el,wr,14)
        fist(wr,s,1.13)
        unify(.63,.77)
        for i in range(5):
            p=V(el).lerp(V(wr),rand(.12,.6))
            bulb(p+V((s*11,-5,1)),(2.4,2.5,2.6),'Wet',9,6)
        end('Oedema',10400,'arm'+str(s))
        if s<0:
            for t,r in [(.25,14.4),(.38,14.1),(.72,11.3),(.84,10)]:
                chain(el,wr,[(t-.06,r*.94,1.01),(t-.045,r,1.02),(t+.041,r,1.02),(t+.06,r*.93,1)],'Black' if t in (.38,.84) else 'Steel')
            for i in range(3):
                box((-69+i*4,-22,86),(3.8,5,21),'Enamel',.8,(-41,12,-16))
            end('Bracer',3400,'Fore-1',flat=True)
        for i in range(3 if s<0 else 2):
            x=s*(39+4*i);z=141-i*9
            loft([(z-5,x,0,18-i,21-i),(z-3,x,0,19-i,22-i),(z+6,x-s*2,0,17-i,20-i),(z+11,x-s*5,0,10,12),(z+12,x-s*6,0,3,4)],'Plate' if i!=1 else 'Enamel',28,2,e=.76)
            loft([(z-5,x,0,18.3-i,21.3-i),(z-3,x,0,19.3-i,22.3-i)],'Ochre' if i==0 else 'Rim',28,1,cap=False,e=.76)
            for a in range(6):
                t=a*.49+.2
                pin((x+s*(14-i)*sin(t),-(17-i)*cos(t),z),(x+s*(18.6-i)*sin(t),-(21.6-i)*cos(t),z),.91,'Rim',8)
        end('Pauldrons',5020,'Upper'+str(s),flat=True)
    for i,(z,r,h,k) in enumerate([(-19,3,39,'Black'),(-21,4,3,'Rim'),(16,6.6,4,'Steel'),(20,5,59,'Black'),(78,5.4,5,'Rim')]):
        loft([(z,0,0,r*.91,r*.91),(z+.54,0,0,r,r),(z+h-.48,0,0,r,r),(z+h,0,0,r*.96,r*.96)],k,20,1)
    for z in [-15,-12,25,30,35,62,70,75]:pin((0,0,z),(0,0,z+1),3.3 if z<0 else 5.2,'Ochre' if z in (25,30) else 'Steel',20)
    end('Compliance',3400,'Fore-1',tr(joints[-1][2])@rot(32,-19,0),True)
joints={1:((37,0,133),(54,-5,99),(49,-47,86)),-1:((-37,0,133),(-55,0,97),(-63,-26,69))}
if start((0,-26,147,80)):
    helmet();torso();legs();arms_build();shield()
    marking('POLICE',(0,-33.7,128),7)
    end('Badge',1100,'Chest',flat=True)
run()
