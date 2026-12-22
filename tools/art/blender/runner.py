import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from runner_pipeline import *

setup('runner','Run',12,'d1d1b4','513339',(0,-32,150),(1,-6,5),(.93,1,1.04),
    {s:[(20*s,-14,145),(s*29,-6,112),(s*34,-25,88)] for s in sides},
    {s:[(8*s,0,92),(s*10,-3,51),(s*11,2,7.36)] for s in sides},
    [(0,0,92),(0,-2,111),(0,-8,129),(0,-15,147),(0,-28,159),(0,-32,175)],-39)


def model():
    def ribbed(x,y,z,a,i,j):
        u=abs(x)
        ribs=ga(z-132,10)*ga(abs(a)-.86,.8)
        d=.91*cos((z-.41*u)*2)*ribs+.2*ns(x,y,z,.51)
        d+=ga(a,.65)*ga(z-115,10)*(.54*cos(z*1.38)-.85*ga(x,1.14))
        d+=ga(abs(a)-pi,.3)*ga(z-134,22)*(.62+.52*sin(z*1.67))
        return x+d*sin(a),y-d*cos(a),z
    loft([(94,0,0,10,7),(103,0,0,11.73,8.48),(111,0,-1,9.3,7.63),
          (120,0,-3,10.6,7.98),(127,0,-7,14.2,9.72),(134,0,-10,16.9,10.97),
          (140,0,-13,17,10.86),(146,0,-14,18.86,8.49),(150,0,-14,14.1,7.9),
          (154,0,-16,8.8,7.1),(157,0,-21,6.43,8.8),(160,0,-26,5.93,7.21),(164,0,-28,4,4)],
          'Skin',86,6,ribbed)
    for s in sides:
        strand([(s*1,-22,141,.67),(s*7,-22,145,1.34),(s*13,-20,146,1.93),(s*20,-17,147,1.74)],'Skin',12,4)
        strand([(s*1,-22,145,1),(s*3,-23,151,1.32),(s*5.2,-28,157,1.25),(s*6,-31,160,.8)],'Skin',12,4)
        strand([(s*3,-6,136,1),(s*8,-3.6,141,3.8),(s*12,-6,146,3.6),(s*19,-11,146,3.8)],'Skin',16,4)
        strand([(s*2,-20,137,1),(s*7,-20,140,2.74),(s*13,-19,141,2.64),(s*19,-16,144,1.7)],'Skin',16,3)
    ripple(W.fuse(.475,3),.19)
    finish('Torso',11100,1230)
    # Torn fascia and exposed costal ends on the right rib cage.
    for i in range(4):
        z=125.4+3.06*i
        y=-14.3-1.6*i
        strand([(4,y,z,.46),(6,y+.31,z+.1,.66),(10,y+2,z+1.6,.64),(13.8,y+4.57,z+3.72,.47)],'Scute',10,3)
        for j in range(3):
            x=rand(5,11)
            d=y-.6+.38*(x-4)
            strand([(x,d+.62,z-1,.37),(x+.46,d,z+1,.18),(x+.68,d-.71,z+3.5,.4)],'Raw',6,2)
    finish('Wound',2100,230)
    for s in sides:
        # Frayed remnants of a racing stripe.
        strand([(s*x,y,z,w,.35) for x,y,z,w in [(14,-1,96,1.14),(16.35,0,89,1.67),
                (16.52,-.6,80,1.49),(16.3,-1,69,1.31),(16,-1.7,65,.36)]],'Stripe',10,4,ref=(s,0,0))
    finish('Trousers stripe',493,106)
    for s in sides:arm(s,.83)
    trousers(.92,14.86)


build(model)
