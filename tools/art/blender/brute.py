import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from runner_pipeline import *

setup('brute','Stomp',34,'a47a70','373531',(-7,-41,248),(4,-8,3),(1.54,1.48,1.53),
    {-1:[(-48,-14,245),(-68,-7,189),(-77,-40,145)],1:[(56,-10,253),(85,0,188),(95,-21,119)]},
    {s:[(20*s,0,151),(s*28,-6,82),(s*33,6,16)] for s in sides},
    [(0,0,151),(0,-2,179),(0,-8,216),(0,-14,253),(-6,-33,264),(-7,-41,285)],31)


def chain(path,count,radius):
    pts=[V(W.interp(path,i*(len(path)-1)/count)) for i in range(count+1)]
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        axis=(b-a).normalized()
        u=axis.cross(V((0,-1,.1))).normalized()
        v=axis.cross(u)
        angle=.28+1.57*(i%2)
        across=u*cos(angle)+v*sin(angle)
        strand([(*((a+b)*.5+(b-a)*.73*cos(t)+across*radius*sin(t)),radius*.32)
                for t in (tau*j/14 for j in range(15))],'Steel',6,1,ref=axis.cross(across),cap=False)


def model():
    loft([(149,0,0,29,21),(169,0,-1,34,25),(187,0,-4,36,29),(203,1,-7,39,30),
          (221,2,-9,48,32),(238,4,-10,55,33),(252,6,-10,58,32),(265,9,-7,46,29),
          (277,12,-2,29,22),(284,12,-1,15,12),(286,12,0,5,6)],'Skin',72,5)
    for s in sides:
        r=1.38 if s>0 else 1
        strand([(s*3,-32,211,4),(s*16,-34,226,11*r),(s*31,-32,235,14*r),(s*48,-17,248,13*r)],'Skin',24,4)
        strand([(s*4,-1,274,9),(s*21,2,272,18*r),(s*41,-2,261,21*r),(s*56,-8,249,12*r)],'Skin',24,4)
        strand([(s*4,17,195,5),(s*11,21,220,10*r),(s*24,15,242,14*r),(s*29,5,266,11*r)],'Skin',22,4)
        for j in range(3):
            strand([(s*23,-28,193+10*j,2.4),(s*33,-22,201+10*j,6.35),
                    (s*40,-9,211+9*j,5.51),(s*31,10,224+8*j,2.5)],'Skin',16,3)
    for i in range(9):
        x=rand(24,56)
        blister((x,rand(-16,9),rand(262,277)),rand(9,17),'Skin',(1,1.2,1.12),i)
    ripple(W.fuse(1.03,4),1.04,.21)
    finish('Torso',12500,1590)
    arm(-1,2.57)
    arm(1,3.98,True)
    trousers(2,34.4,True)
    # A stained hide bib, frayed skirt and heavy shoulder straps.
    rows=[(102,1,-33,49,10),(131,0,-31,47,10),(158,0,-29,42,10),(176,0,-26,38,12),
          (195,1,-30,34,13),(211,1,-37,31,11),(231,0,-43,28,12),(241,0,-44,27,12)]
    rings=[]
    for j,(z,x,y,w,d) in enumerate(W.samples(rows,5)):
        ring=[]
        for i in range(65):
            t=i/32-1
            hem=ga(z-102,14)*(W.distress(t*1.77,3)*5.7+sin(t*6)*6-10*ga(t-.37,.12))
            ring.append((x+w*t,y-d*(1-t*t)+1.4*sin(19*t+.04*z)+.61*sin(t*34-z*.21),
                         z+hem+3*sin(t*2)*ga(z-241,9)))
        rings.append(ring)
    grid(rings,'Apron',closed=False,cut=lambda i,j:(j<5 and i in (9,10,31,52)) or hypot(i-50,j-12)<2.54)
    for s in sides:
        strand([(s*20,-51,232,3.4,1.48),(s*24,-53,244,3.7,1.74),(s*30,-39,260,3.6,2.1),
                (s*32,-20,273+9*s,3.68,1.6),(s*30,5,279+9*s,3.62,1.65),(s*27,33,260,4,1.6),
                (s*19,34.4,236,4,1.43),(s*4,31,207,3.62,1.6),(-s*14,28,186,3.48,1.63),(-s*31,17,166,3.7,1.3)],'Leather',10,3)
        blister((s*20,-53.7,235),1.86,'Steel',(1,.51,1))
    loft([(z,0,-5,40,35.67) for z in (164,171)],'Leather',52,2,e=.76,cap=False)
    finish('Apron',6140,723)
    chain([(-33,-39,241),(-19,-56,218),(8,-56,205),(34,-45,227),(53,-37,254)],19,3.1)
    chain([(-31,-31,166),(-12,-44,147),(18,-45,141),(38,-32,158)],12,3.23)
    finish('Chains',2820,680)
    chain([(95+32*cos(t),-15+32*sin(t),134-9*sin(t)) for t in (tau*i/14 for i in range(15))],22,4.52)
    finish('Manacle 1',1800,638)


build(model)
