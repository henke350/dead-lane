"""Run with Blender 5.3 -b --factory-startup -P this_file.py -- final"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from warden_pipeline import *
def queen():
    tx=headpiece((0,-32,145),(1.2,1.36,1.41),(-9,8,7))
    # Bone spurs and a veil of torn tendons radiating from a stripped skull
    for s in sides:
        for i in range(4):
            x=s*(4.4+i*1.1);z=21-i*2.7
            tube([(x,-4,z-3,1.5),(x*1.24,-3,z,1.26),(x*1.54,1,z+2,1),(x*2.21,6,z+3.1,.65),(x*(2.5+.24*sin(i*7+s)),9,z+6+i+.94*sin(3*i+s),.07)],'Bone',9,3)
        for i in range(5):
            x=s*rand(5,9);z=rand(7,16)
            tube([(x,-1,z,1.25),(x*1.6,-4,z-3,.93),(x*1.86,-7,z-12,.52),(x*2,-6,z-18-i,.28),(x*2.04,-4,z-20-i,.05)],'Wet' if i%2 else 'Vein',7,3)
        for i in range(3):
            tube([(s*(5-i),-7,7,.6),(s*(6-i),-9,3,.54),(s*(5-i),-9.2,-1,.42),(s*(4-i),-9,-1-i*2.1+s,.05)],'Bone',8)
    end('Crown of marrow',4800,'Head',tx)
def body():
    loft([(36,0,-1,18,19),(45,0,-6,39,33),(66,0,-7,54,41),(86,0,-7,58,44),(103,0,-6,54,42),(118,0,-4,45,36),(132,0,-1,33,26),(145,0,1,29,21),(151,0,1,21,17),(158,0,1,13,12)],'Skin',54,4)
    tube([(0,-3,142,17),(0,-18,151,12),(0,-30,154,10)],'Skin',20,3)
    for s in sides:
        bulb((s*32,0,140),(15,15,12))
        tube([(s*33,-5,137,9),(s*19,-15,144,6),(s*9,-24,145,4),(s*6,-34,155,2)],'Skin',15,3)
        for i in range(6):
            z=113+4.4*i
            tube([(s*1,-33+i*.92,z-3,2),(s*12,-34+i*1.4,z,3.8),(s*26,-24+i,z+4,3.7),(s*33,-10,z+6,3)],'Skin',12,3)
    for i in range(93):
        a=rand(-pi,pi);b=rand(-1,1.08)
        bulb((54*sin(a)*cos(b),-6-40*cos(a)*cos(b),86+48*sin(b)),rand(5,10),'Skin',10,7)
    unify(.91,1.21)
    end('Hive',21700,'body')
    for s in sides:
        for i in range(5):
            z=119+i*4.6
            tube([(s*2,-36+i*1.5,z-5,1.25),(s*14,-34+i*1.5,z-1,2.1),(s*28,-24+i*.8,z+4,1.76),(s*32,-9,z+8,.51)],'Bone',10,3)
        for i in range(8):
            x=s*rand(4,17)
            tube([(x,-21,145,1.75),(x,-30,135,1),(x*.78,-35,124,.51),(x*.95,-34,113,1.32)],'Wet',7,2)
    for i in range(14):
        z=60+i*6.8
        y=-5+43*sqrt(max(.08,1-((z-87)/75)**2))
        bulb((0,y,z),(6,4,4),'Muscle',10,6)
        tube([(0,y,z,2.3),(0,y+6,z+2,1.67),(2*sin(i),y+12+2*cos(i),z+7,.09)],'Bone',7)
    for i in range(32):
        t=rand(-1.41,1.41)
        z=rand(47,113);row=[]
        for j in range(7):
            a=t+.045*sin(j*1.5+z)+.065*j
            h=z+j*3
            f=sqrt(max(.18,1-((h-86)/56)**2))
            row.append(((58*f+1)*sin(a),-7-(44*f+1)*cos(a),h,rand(.43,1.66)))
        tube(row,'Muscle' if i%2 else 'Vein',6,1)
    end('Exposed ribs',8400,'body')
def pod(i,a,z,r):
    t=radians(a);b=asin((z-86)/56)
    center=V(((58*cos(b)+1)*sin(t),-7-(44*cos(b)+1)*cos(t),z))
    tx=tr(center)@rot(-degrees(b)*.8,rand(-43,43),a)@stretch(r,r,r)
    # Pear-shaped chorion, curled grub silhouette and vascular threads
    loft([(-1.22,0,0,.09,.13),(-1.02,0,0,.63,.54),(-.56,0,0,.94,.81),(-.16,.03,0,1,.91),(.46,.02,0,.88,.84),(1,.11,0,.56,.52),(1.36,.18,0,.07,.07)],'Egg',18,2)
    j0=len(parts)
    bulb((-.21,-.808,.23),(.3,.103,.33),'Pupa',12,8)
    tube([(-.32,-.8,.21,.21),(-.36,-.843,-.13,.19),(-.18,-.812,-.4,.155),(.18,-.796,-.44,.15),(.39,-.815,-.15,.095),(.21,-.88,.01,.015)],'Pupa',8,3)
    for j in range(3):
        tube([(-.33,-.886,-.11-j*.076,.043),(-.15,-.923,.02-j*.103,.044),(.07,-.925,-.1-j*.11,.017)],'Pupa',5)
    if i%3==1:
        for obj in parts[j0:]:
            for v in obj.data.vertices:v.co.x*=-1
            obj.data.flip_normals()
    for s in sides:
        tube([(0,-.17,-1.23,.26),(s*.68,-.38,-.88,.19),(s*.93,-.33,-.13,.21),(s*.8,-.25,.62,.14),(.16,-.16,1.44,.09)],'Muscle',8)
        tube([(s*.77,-.32,-.81,.09),(s*.56,-.68,-.52,.055),(s*.61,-.738,-.1,.036),(s*.49,-.77,.35,.028),(s*.22,-.62,.92,.012)],'Vein',6)
        tube([(s*.87,-.38,.34,.11),(s*.68,-.6,.59,.056),(s*.32,-.56,.91,.021)],'Wet',5)
    end('Lantern',1120,'Pod'+str(i),tx)
def pods():
    layout=[(-3,87,15),(-30,94,11),(26,91,12),(5,116,6),(-17,112,7),(26,112,6),(-51,112,9),(51,106,10),(-23,67,10),(17,66,8),(2,53,6),(-50,77,8),(46,73,11),(-73,94,12),(76,87,12),(-82,66,7),(80,114,7),(-106,117,10),(119,103,10),(150,71,12),(-150,98,11),(155,113,7),(-121,70,7),(115,77,6)]
    for i,p in enumerate(layout):pod(i,*p)
def grasp(s,n,sh,el,wr,r):
    limb(sh,el,wr,r)
    hand=tr(wr)@rot(-22 if n else -42,15*s if n!=1 else -18*s,s*15)@stretch(s,1,1)
    first=len(parts)
    bulb((0,0,-4),(5.6,3.8,7.6))
    for j in range(4):
        x=(j-1.5)*2.63;l=[13,16,14,10][j]*rand(.88,1.14)
        tube([(x*.34,-2,1,1.1),(x,-2,-7,1.51),(x*1.14,-1,-10,1.69),(x*1.55,-1,-10-l*.51,1.24),(x*1.61,1,-10-l*.83,.87),(x*1.41,4,-10-l,.63)],'Skin',9,2)
    tube([(-3,-1,-1,2.4),(-7,-1,-6,2.2),(-10,1,-10,1.5),(-10,3,-14,1)],'Skin',10)
    transform_parts(hand,first)
    if s<0:
        for o in parts[first:]:o.data.flip_normals()
    bulb(wr,(4.9,4.7,5.6))
    unify(.48,.45)
    for i in range(3):
        tube([(*(V(el).lerp(V(wr),t)+V((s*(i-1)*1.6,-r*u,0))),d) for t,d,u in [(0,1.16,.71),(.27,.75,.98),(.82,.43,.65),(1,.81,.41)]],'Muscle' if i%2 else 'Bone')
    end('Grasp',4270,'arm'+str(s)+str(n))
def lower():
    for s in sides:
        x=40;y=s*9
        tube([(s*25,1,71,17),(s*36,0,50,16),(s*41,y-8,34,11),(s*42,y,22,10),(s*40,y,8,7)],'Skin',20,3)
        foot(s,x,y,1.28)
        unify(.59,.65)
        for i in range(3):tube([(s*(38+i*2),y-6,9,1.3),(s*(40+i*2),y-10,23,1.8),(s*(38+i*2),y-18,34,2),(s*37,y-15,44,.81)],'Bone' if i==1 else 'Muscle')
        end('Shank',4920,'leg'+str(s))
        for i in range(13):
            x=s*rand(14,53);y=rand(-15,27);z=rand(61,98);u=rand(1,2.82);a=rand(3,26);b=rand(2,20)
            row=[(x*.84,y,z,u*1.9),(x,y+5,55,u*1.45),(x+s*a*.43,y+b,29,u),(x+s*a*.84,y+27,8,u*.62),(x+s*a,y+37,2,u*.49),(x+s*(a-6),y+46,1.4,u*.38),(x+s*(a-9)+7*sin(i*3),y+52+11*cos(i*4),3+i%4,.07)]
            tube(row,['Vein','Wet','Muscle','Skin'][i%4],7,3)
        end('Trailing roots',3560,'Fringe'+str(s))
if start((0,-28,148,88)):
    queen();body();pods();lower()
    for s in sides:
        for n,(sh,el,wr,r) in enumerate([((33*s,0,141),(63*s,3,152-10*s),(81*s,-17,130+6*s),7.3),((42*s,-4,115),(65*s,-20,101),(75*s,-40,81+9*s),6.2),((31*s,-13,133),(52*s,-40,121),(47*s,-53,108-9*s),5)]):
            grasp(s,n,sh,el,wr,r)
run()
