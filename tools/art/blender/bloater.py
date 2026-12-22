import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from runner_pipeline import *

setup('bloater','Waddle',26,'aaa276','463237',(0,-28,173),(3,3,-4),(1.17,1.12,1.15),
    {s:[(42*s,-4,150),(s*58,-9,127),(s*61,-24,107)] for s in sides},
    {s:[(18*s,0,71),(s*22,-4,40),(s*25,2,9.6)] for s in sides},
    [(0,0,71),(0,0,98),(0,-3,128),(0,-9,158),(0,-24,184),(0,-28,200)],-32)

# The vascular network follows the same section contours as the abdomen.
sac=[(57,0,-13,4,6),(62,0,-14,22,22),(73,0,-16,35,34),(92,0,-16,45,43),
     (110,0,-15,49,47),(128,0,-13,46,43),(143,0,-12,39,35),
     (155,0,-15,27,25),(163,0,-15,15,12),(166,0,-15,5,4)]


def surface(t,z,depth=0):
    i=next(i for i in range(len(sac)-1) if z<=sac[i+1][0])
    _,x,y,w,d=W.interp(sac,i+(z-sac[i][0])/(sac[i+1][0]-sac[i][0]))
    return x+(w+depth)*sin(t),y-(d+depth)*cos(t),z


def model():
    loft([(69,0,0,19,14),(83,0,1,29,25),(101,0,3,38,32),(118,0,5,42,35),
          (138,0,6,43,33),(151,0,3,45,31),(161,0,0,39,30),(171,0,-3,30,26),
          (180,0,-10,19,21),(188,0,-17,9,13),(191,0,-19,5,8)],'Skin',64,5)
    for s in sides:
        strand([(s*39,-6,148,9),(s*31,-12,156,12),(s*18,-19,166,12),(s*8,-23,174,10)],'Skin',20,4)
        strand([(s*31,9,134,9),(s*29,12,120,14),(s*27,9,104,13),(s*23,6,91,9)],'Skin',20,4)
    ripple(W.fuse(.87,4),.84,.19)
    for x,y,z,r in [(24,25,145,7),(8,36,124,5),(-12,28,157,6),(-8,37,136,9),(-21,32,129,5),(11,18,169,6),(-26,-15,165,5),(25,-23,162,4)]:
        blister((x,y,z),r,'Pus',(1,.87,1.13))
        blister((x+5,y+2,z+6),r*.48,'Sac')
    finish('Torso',6360,765)
    def membrane(x,y,z,a,i,j):
        d=.53*ns(x,y,z,.2)+.22*ns(x,y,z,.71)+.41*sin(a*8+z*.13)
        return x+d*sin(a),y-d*cos(a),z
    loft(sac,'Sac',72,5,membrane)
    for j in range(13):
        t=-1.85+j*.31
        direction=(-1)**j
        z=rand(139,150) if direction==-1 else rand(70,80)
        path=[]
        for i in range(10):
            t+=rand(-.126,.126)
            z+=direction*rand(3.2,6.52)
            path.append((*surface(t,z,.23),.98-.091*i))
            if i in (2,5):
                strand([(*surface(t+.058*k*direction,z+k*direction*2.56+sin(k),.36),.59-.12*k)
                        for k in range(5)],'Vein',5)
        strand(path,'Vein',6,2)
    for t,z,r in [(-1.28,115,8),(-.78,138,6.9),(-.19,145,4.7),(-.35,152,2.1),(.1,137,2.8),(-.63,94,4.1),(-.26,123,3.8),
                  (.44,132,9),(.66,88,6.3),(1.3,124,5.1),(1.14,146,4.7),(.06,81,3.4),(.94,109,3.8)]:
        blister(surface(t,z,-1.2),r*1.14,'Gum',(1,.72,1.05))
        blister(surface(t,z,r*.24),r*.9,'Pus',(1,.84,1.05))
        blister(surface(t+.19,z+4),r*.36,'Pus')
        for j in range(3):
            blister(surface(t-.11+j*.061,z-r*.69+1.4*sin(j+z),.1),r*rand(.15,.38),'Sac',seed=j)
    finish('Reservoir',7080,914)
    for s in sides:arm(s,1.26)
    trousers(1.2,26.8,True)


build(model)
