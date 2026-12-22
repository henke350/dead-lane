import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from runner_pipeline import *

setup('spitter','Idle',29,'90739e','494139',(1,-38,134),(-12,6,-5),(1.06,1.08,1.04),
    {s:[(22*s,-8,128),(s*36,0,103),(s*38,-17,82)] for s in sides},
    {s:[(10*s,0,83),(s*15,-8,47),(s*18,3,8)] for s in sides},
    [(0,0,83),(0,-2,99),(0,-8,114),(0,-15,137),(1,-33,144),(0,-38,158)],-36)


def model():
    loft([(83,0,0,14,9),(96,0,0,13,9.3),(106,0,-1,13.4,11.27),
          (116,0,-3,17.4,13.8),(124,0,-5,20,16.3),(129,0,-6,22.94,17.81),
          (135,0,-8,21,17.63),(141,0,-12,16,16),(146,0,-17,10,14),
          (148,0,-24,8.52,14.4),(151,0,-27,4.76,9)],'Skin',64,5)
    for s in sides:
        strand([(s*18,-6,128,5.63),(s*13,-12,137,6),(s*8,-23,142,5.7),(s*6,-34,144,3.8)],'Skin',17,3)
        strand([(s*7,7,111,1),(s*9,8,121,4.7),(s*13,5,131,5.4),(s*11,0,139,3.1)],'Skin',16,4)
        strand([(s*14,-12,119,1),(s*18,-12,130,3.16),(s*10,-24,140,2),(s*7,-35,144,1)],'Skin',14,3)
    for i in range(7):
        z=119+i*4
        blister((0,11-((i-2)*.89)**2,z),3.12-.12*i,'Skin',(1,1.26,.9))
    ripple(W.fuse(.55,4),.53,.29)
    for s in sides:
        for i in range(6):
            x=s*(i*1.95+1)
            strand([(x,-10,rand(91,100),.17),(x+.7,-11,103,rand(.37,.95)),
                    (x,-14,112,1.7),(x+1,-16,116,.7)],'Bile' if i in (0,3) else 'Sac',7,3)
    for s in sides:
        for i in range(4):
            blister((s*(9+i*1.7),6-i*.8,133+i*.95),2.71-i*.38,'Gum',seed=i)
            blister((s*(9+i*1.7),7-i*.78,134+i*.95),1.81-i*.26,'Bile',seed=i)
    finish('Torso',8770,1010)
    # A trilobed gular pouch with thin strands of connective tissue.
    def fold(x,y,z,a,i,j):
        d=(.66*sin(a*7+.09*z)+.27*sin(a*14+.06*z)+.43*ns(x,y,z,.39))*ga(z-120,14)
        return x+d*sin(a),y-d*cos(a),z
    loft([(97,0,-21,2.1,2.7),(99,0,-24,8.29,8.82),(105,1,-26,14.8,14.2),
          (113,1,-29,18.3,17.3),(122,1,-30,19.36,17.45),(129,0,-31,17.64,16),
          (135,1,-32,12.76,13),(141,1,-32,8.2,9.3),(145,0,-31,4,4)],'Bile',56,5,fold)
    for s in sides:
        for j in range(3):
            strand([(s*5,-35,138,1.4),(s*(9+j*2),-46+j*2.7,129,.88),
                    (s*(11+j*3),-45+j*3,119,.66),(s*(9+j*2.7),-42+j*3.48,110,.43),
                    (s*5,-33,101,.15)],'Vein' if j==0 else 'Skin',7,3)
        for i in range(5):
            blister((s*rand(8,13),-42+rand(-2,1),rand(112,126)),rand(.76,2.23),'Pus',seed=i)
    for s in sides:
        for i in range(3):
            strand([(s*(10+i),-45+i,121+i*3,.53),(s*(7+i),-47+i,118+i*3,.47),
                    (s*(4+i),-48+i,117+i*3,.32),(s*(1+i),-47.6+i,113+i*3,.08)],'Vein',6,2)
    finish('Reservoir',4780,604)
    for s in sides:arm(s,1.05)
    trousers(1,16.4)


build(model)
