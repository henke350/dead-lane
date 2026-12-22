"""Run with Blender 5.3 -b --factory-startup -P this_file.py -- final"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from warden_pipeline import *
def core():
    headpiece((0,-34,131),(1.85,1.66,1.62),(-9,-12,-6))
    # A ruptured brow and paired rows of broken mandibular splinters
    for s in sides:
        for i in range(5):
            x=s*(4+i*.86)
            tube([(x,-7.7+.66*i,7,.76),(x,-8+.68*i,4,.53),(x*.9,-7+.7*i,-1+rand(-1,4),.26)],'Muscle',8)
        tube([(s*.81,-10,13,.4),(s*2.7,-9.87,14,.68),(s*5.61,-7.75,15,.71),(s*8.46,-5,16+s,.17)],'Skin',10,3)
    for i in range(6):
        x=-5+i*.86
        tube([(x,-7.9,17-i*.32,.7),(x-1,-8.14,19-i*.35,.87),(x-1.6,-7.47,22-i*.54,.32)],'Bone',7)
    end('Splintered jaw',2200,'Head',w.headmat)
    loft([(60,0,3,22,17),(72,0,4,30,22),(93,0,3,29,21),(110,0,1,39,26),(134,0,2,47,29),(148,0,6,40,26),(157,0,10,26,21),(163,0,9,13,14)],'Skin',46,4)
    tube([(0,3,135,24),(0,-18,141,19),(0,-31,143,15)],'Skin',22)
    for s in sides:
        bulb((s*24,-12,128),(24,17,17),angle=(0,s*21,s*30))
        tube([(s*4,5,150,13),(s*20,3,153,15),(s*34,3,149,18),(s*47,3,136,18)],'Skin',18,3)
        for i in range(6):
            z=88+i*6
            tube([(s*1,-16-i, z-6,5),(s*15,-18-i,z,6),(s*(26+i*2),-9,z+8,7.3),(s*27,6,z+12,5)],'Skin',13)
        for j in range(3):
            tube([(s*(6+j*4),20,72,6),(s*(12+j*4),23,109,7),(s*(14+j*6),24,137,9),(s*(10+j*5),11,150,6)],'Skin',12,3)
    unify(.91,1.35)
    end('Ossuary',15600,'body')
    for s in sides:
        for i in range(5):
            z=84+6*i
            tube([(s*1,-21-i,z-3,1.4),(s*13,-24-i,z+1,2.4),(s*(28+i),-17,z+7,2.5),(s*(29+i),-6,z+12,1.2)],'Muscle' if i%2 else 'Bone',9,3)
        for i in range(9):
            x=s*rand(5,16)
            tube([(x,-31,139,2.21),(x*.71,-32,128,1.49),(x*.81,-28,118,.72),(x*1.1,-21,101,2.43)],'Raw' if i%2 else 'Muscle')
    for i in range(13):
        z=73+i*6.86;y=24+9*sin(i*.19)-max(0,i-10)**2*2.7;x=2.7*sin(i*.63)
        bulb((x,y,z),(7.7+1.4*cos(i*4),6,4.3+.64*sin(i)),'Bone',10,6,.71)
        tube([(x,y+3,z,3.8),(x,y+9,z+2,2.69),(x+2*sin(i*7),y+12+2*cos(i*2),z+5,.53)],'Bone',7)
        for s in sides:tube([(x,y+1,z,3),(s*8,y+1,z+2,2.3),(s*14,y-5,z+4,1)],'Bone',6)
    for s in sides:
        for i in range(7):
            x=s*(4+i*1.72)
            tube([(x,21,79,2),(x,30,101,1.3),(x+3*s,32,118,1.66),(x,30,144,2),(x*.72,19,155,.53)],'Raw' if i%2==0 else 'Muscle',8,3)
    end('Fused vertebrae',10000,'body')
def prisoner(p,angles,r,bind):
    old=w.headmat
    tx=tr(p)@rot(*angles)@stretch(r,r*.85,r)
    w.headmat=tx;w.head()
    o=pieces[-1];o.name='Captive';o['bind']=bind
    simplify(o,2120)
    w.headmat=old
    # Sunken pectorals, ribs and a single arm emerging through host tissue
    loft([(-30,0,8,7,5),(-19,0,6,10,6),(-10,0,4,13,8),(-5,0,4,14,9),(-2,0,4,10,8),(5,0,3,5,6)],'Muscle',15,2)
    for s in sides:
        for i in range(4):
            z=-10-i*3.2
            tube([(s,-2,z-3,.65),(s*6,-3.3,z-1,1.24),(s*10,1,z+2,1.12)],'Bone',6)
        tube([(s*4,0,7,2.3),(s*5,-3,-1,1.64),(s*12,-1,-5,2.6)],'Skin')
    s=sg(p[0]);y=rand(-15,-8)
    mark=len(parts)
    tube([(s*9,2,-6,4.7),(s*14,0,-8,4.13),(s*19,-3,-15,3.32),(s*21,-5,-22,2.49),(s*17,-9,-24,3),(s*9,y,-23,1.9),(s*6,y,-22,2.51)],'Skin',10,3)
    for i in range(5):
        z=-25+i*1.62
        tube([(s*8,y,-22,1.6),(s*4,y-1,z,.91),(-s,y+.43,z+i*.4,.79),(-s*rand(2,5),y+3,z+i*.72,.41)],'Skin',6)
    if bind.startswith('Upper') or p[0]<-70:
        for obj in parts[mark:]:
            for v in obj.data.vertices:
                x,y,z=v.co
                if y<-4:v.co+=V((s*13,1,-11))*sat((-y-4)/6)
    if p[0]>14 and bind=='Chest':
        transform_parts(tr((s*10,0,-6))@rot(-11,36,0)@tr((-s*10,0,6)),mark)
    for i in range(5):
        x=rand(-8,8)
        tube([(x,-5,-6,1.76),(x,-6,-12,1.01),(x,-4,-19,.54),(x+1,3,-32,2.42)],'Wet',6)
    end('Prisoner',1870,bind,tx)
def rubble(p,r,angle,bind,count):
    # Broken aggregate with bent, ribbed reinforcement
    for i in range(4):
        t=rand(.38,.72) if i else 1
        x,y,z=(rand(-6,6),rand(-4,5),rand(-6,6)) if i else (0,0,0)
        o=bulb((x,y,z),(9*t,8*t,11*t),'Concrete',9,6,.45,(rand(-20,25),rand(-40,40),rand(-23,23)))
        for v in o.data.vertices:
            v.co+=V([rand(-1.72,1.72)*t for j in range(3)])
    for i in range(count):
        x=rand(-7,7);y=rand(-4,4);h=rand(14,22)
        a=V((x,y,4));b=V((x+rand(-5,6),y+rand(-4,5),h))
        c=b+V((rand(-9,9),rand(-5,5),rand(2,10)))
        tube([(*a,.88),(*b,.86),(*c,.84)],'Rust',8,2)
        for j in range(7):
            u=.32+j*.098
            pin(a.lerp(b,u),a.lerp(b,u+.024),1.04,'Steel',6)
    o=end('Wreckage',1660,bind,tr(p)@rot(*angle)@stretch(r,r,r),True)
    for poly in o.data.polygons:
        if 'Concrete' in o.data.materials[poly.material_index].name:poly.use_smooth=False
def limbs(s):
    sh=(s*47,1,136);el=(s*68,0,94);wr=(s*72,-29,46)
    limb(sh,el,wr,20)
    fist(wr,s,2.52)
    for i in range(7):
        a=i*.89
        tube([(s*68+12*cos(a),10*sin(a),95,5),(s*71+18*cos(a),-11+16*sin(a),75,5.85),(s*72+12*cos(a),-26+13*sin(a),50,4)],'Skin',10)
    unify(.82,1.08)
    for i in range(4):
        x=s*(72+(i-1.5)*9.93)
        tube([(s*69,-28,68,1.28),(x,-36,58,1.83),(x,-45,50-i,2.1),(x,-47,43-i,.19)],'Muscle',8)
    end('Hammer',12750,'arm'+str(s))
    y=-s*6
    tube([(s*15,4,82,17),(s*24,2,66,17),(s*29,y-6,43,12.42),(s*34,y,29,13),(s*34,y,11,8)],'Skin',24,3)
    foot(s,34,y,1.72)
    bulb((s*29,y-12,44),(10,9,11))
    unify(.73,1.12)
    for i in range(5):
        x=s*(29+i*2)
        tube([(x,y-8,11,1.73),(x,y-11,23,1.4),(x,y-18,39,2.28),(x,y-13,49,1.11)],'Bone' if i in (0,3) else 'Muscle')
    end('Pillar',6530,'leg'+str(s))
if start((0,-26,138,99)):
    core()
    def rags(x,y,z,a,i,j):
        h=sin(9*a+z*.12)*.76+sin(25*a+z*.11)*.54
        return x+h*sin(a),y-h*cos(a),z+(w.distress(a,3)*4.7+6*sin(4*a))*ga(z-55,6)
    loft([(55,0,0,43,29),(66,0,0,42,27),(72,0,0,39,26),(79,0,0,34,25)],'Canvas',86,6,rags,False,cut=lambda i,j:j<9 and i%9 in (0,1))
    loft([(74,0,0,37.7,27),(76,0,0,37,27),(80,0,0,35,26)],'Leather',40,2,e=.88)
    box((-5,-27,76),(12,3,7),'Rust')
    box((-5,-28.5,76),(9,2,4),'Black')
    end('Tattered denim',4410,'Hips')
    for s in sides:
        limbs(s)
        prisoner((s*24,-25,117+6*s),(-7,12*s+18,24*s),1.04 if s<0 else .87,'Chest')
        prisoner((s*60,-16,117-9*s),(0,29*s-16,28*s),.83,'Upper'+str(s))
        prisoner((s*76,-34,68+7*s),(-27,-28*s+17,24*s),.82,'Fore'+str(s))
        rubble((s*45,-6,153),1.09,(9,s*32,7),'Upper'+str(s),3)
        rubble((s*85,-21,75),1.11,(-23,s*68,11),'Fore'+str(s),2)
        rubble((s*26,18,98),.77,(-36,s*49,-11),'body',2)
        rubble((s*37,-8,45),.61,(-14,s*78,2),'Shin'+str(s),1)
    prisoner((-19,31,132),(4,-18,151),.88,'Chest')
run()
