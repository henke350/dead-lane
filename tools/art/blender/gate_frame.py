"""Road objectives and equipment. Blender -b --factory-startup -P tools/art/blender/gate_frame.py -- final [asset ...]"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.dont_write_bytecode=True
from survivor_studio import *
import survivor_studio as art

def bolt(x,y,z,r=.035,k='tin'):
    rod((x,y+.018,z),(x,y-.018,z),r,k,6)
def warning(x,y,z,l,h,k='gold',step=.24):
    box((x,y,z),(l,.028,h),'coal')
    for i in range(floor(l/step)):
        a=x-l/2+i*step
        face([(a+u*step,y-.016,z+v*h) for u,v in [(0,-.5),(.51,-.5),(1,.5),(.49,.5)]],k)
def gate_frame():
    m=Model()
    for s in (-1,1):
        x=s*2.26
        for t in (-1,1):
            box((x+.139*t,0,1.42),(.074,.41,2.77),'steel',.013)
            for y in [-.185,.185]:box((x+.139*t,y,1.42),(.09,.07,2.77),'gun')
        box((x,0,1.42),(.32,.23,2.8),'rust')
        box((x,0,.065),(.48,1.22,.13),'gun',.05)
        for t in (-1,1):
            beam((x,t*.49,.14),(x,t*.16,.82),.12,'steel')
            box((x,t*.51,.147),(.34,.14,.08),'rust')
        plate([(x-.22,.13),(x+.22,.13),(x+.22,.87),(x+.12,1.02),(x-.22,1.02)],-.24,.11,'gold')
        warning(x,-.309,.53,.42,.56,'gold',.21)
        for j in range(3):
            z=1.22+j*.4
            box((x,-.179,z),(.23,.075,.34),'coal',.026)
            for t in (-1,1):beam((x+.1*t,-.23,z-.04),(x,-.23,z+.069),.055,'bone',.035)
        for j in range(2):
            box((x-s*.194,0,.96+j*1.04),(.044,.27,.93),'coal')
            box((x-s*.222,-.06,.96+j*1.04),(.029,.17,.85),'ice!')
        plate([(s*u,v) for u,v in [(1.37,2.73),(2.09,2.19),(2.4,2.19),(2.4,2.96),(1.37,2.96)]],0,.38,'gun')
        plate([(s*u,v) for u,v in [(1.53,2.76),(2.12,2.32),(2.36,2.32),(2.36,2.88),(1.53,2.88)]],-.208,.055,'gold')
        beam((s*2.11,-.246,2.44),(s*1.7,-.246,2.76),.08,'coal')
        for z in [.21,.92,2.4,2.79]:
            for t in (-1,1):bolt(x+t*.134,-.305 if z<1 else -.25,z)
        tube([(x+s*.22,-.1,.37),(x+s*.211,-.16,1.32),(x+s*.215,-.04,2.36),(x,-.1,2.975),(s*1.23,0,2.91)],.024,'coal')
    for z in (2.65,2.95):
        box((0,0,z),(4.94,.46,.095),'steel',.022)
    for i in range(12):
        beam((-1.56+i*.26,0,2.65+.3*(i%2)),(-1.3+i*.26,0,2.95-.3*(i%2)),.074,'rust',.23)
    warning(0,-.188,2.805,2.94,.22,'gold',.245)
    for x in [-1.4,-.78,.78,1.4]:
        box((x,-.232,2.81),(.074,.05,.32),'steel')
        for z in [2.713,2.914]:bolt(x,-.275,z,.021)
    for x in [-1,0,1]:
        box((x,-.13,2.62),(.7,.23,.095),'coal',.025)
        box((x,-.22,2.59),(.57,.09,.052),'ice!')
    return [m.object('gate_frame')]
def jersey(x,y,length,h):
    grid([[(x+dx,y+dy,z*h) for dx,dy in cham(length/2,b,.055)] for z,b in
          [(0,.36),(.19,.36),(.45,.207),(.94,.147),(1,.11)]],'stone')
    for s in (-1,1):
        box((x+length*.31*s,y,.059),(.21,.731,.118),'dust')
    warning(x,y-.19,h*.734,length*.9,h*.31,'gold',.27)
def tire(x,y,z,r,n=16):
    start=len(art.current.v)
    lathe([(-.35*r,.8*r),(-.27*r,.98*r),(.26*r,r),(.34*r,.85*r)],'rubber',n)
    for t in (-1,1):
        for h,a,b,k in [(.33,.37,.61,'steel'),(.37,.39,.49,'gun'),(.39,.425,.26,'rust')]:
            rod((0,0,r*t*h),(0,0,r*t*a),r*b,k,n)
        for i in range(6):
            dx=.38*r*cos(tau*i/6);dy=.38*r*sin(tau*i/6)
            rod((dx,dy,r*t*.38),(dx,dy,r*t*.41),.087*r,'coal',6)
    art.current.transform(start,(x,y,z),(pi/2,0,0))
def barrier():
    m=Model()
    jersey(-.93,.01,2.46,.86);jersey(1.18,.06,2.01,.69)
    # Salvage yard grille and buckled bonnet wedged against the blocks.
    start=len(m.v)
    plate([(-1.08,-.24),(-1.09,.12),(-.91,.27),(.65,.32),(1,.19),(1.11,-.21),(.68,-.29)],0,.4,'red')
    box((0,-.228,0),(1.21,.13,.48),'steel',.055)
    box((0,-.294,0),(1.13,.061,.41),'coal',.04)
    for i in range(6):box((0,-.336,-.147+i*.059),(1.07,.04,.019),'steel')
    box((0,-.377,-.258),(.398,.038,.113),'bone')
    for i in range(6):box((-.13+i*.052,-.401,-.26),(.027,.009,.061),'gun')
    for x in [-.84,.83]:
        for y,r,k in [(-.22,.199,'coal'),(-.27,.166,'tin'),(-.3,.141,'bone' if x<0 else 'gun')]:
            rod((x,y,0),(x,y-.039,0),r,k,14)
    box((0,-.278,-.267),(2.28,.19,.12),'steel',.032)
    m.transform(start,(.84,-.36,.62),(.16,.103,-.057))
    start=len(m.v);tire(0,0,0,.41)
    m.transform(start,(-1.48,-.45,.43),(-.32,.08,.23))
    for x in [-2,-.63,1.91]:
        beam((x,.16,.29),(x+.1,.12,1.25),.061,'rust')
        box((x+.095,.12,1.21),(.11,.11,.08),'gold')
    for z in [1.01,1.21]:
        tube([(x,.124,z-.075*abs(sin(i*pi/12))) for i,x in enumerate(np.linspace(-1.94,2,25))],.012,'steel',5)
    pts=[]
    for i in range(150):
        t=i*tau/10;x=-2.06+i*.027
        pts.append((x,.04+.18*cos(t),1.095+.198*sin(t)))
        if i%4==0:
            for s in (-1,1):
                u,v,h=pts[-1];rod((u-.04,v,h-.048*s),(u+.04,v,h+.048*s),.009,'rust',4)
    tube(pts,.013,'gun',5)
    for i in range(6):beam((-1.12+i*.22,-.4,.15),(-.83+i*.22,-.4,.91),.046,'rust')
    return [m.object('barrier')]
def cage():
    m=Model()
    box((0,0,.075),(2.2,2.2,.15),'gun',.052)
    box((0,0,.163),(2.01,2.01,.075),'rust',.035)
    for i in range(13):box((0,-.91+i*.15,.202),(1.95,.072,.016),'steel')
    for s in (-1,1):
        warning(0,1.109*s,.076,1.93,.128,'gold',.16)
    base=m.object('cage_base')
    m=Model()
    for i in range(4):
        start=len(m.v)
        box((-1.027,-1.027,1.15),(.114,.114,2.08),'rust',.018)
        for j in range(7):
            x=(j-3)*.286
            rod((x,-1.04,.15),(x,-1.04,2.145),.026,'steel' if j%2 else 'gun',8)
            for z in [.36,1.83]:rod((x,-1.04,z),(x,-1.04,z+.092),.046,'rust',6)
        for z in [.25,.49,1.81,2.14]:
            box((0,-1.032,z),(2.14,.095,.092),'gun')
        for s in (-1,1):
            beam((s*.6,-1.03,2.14),(s*1.03,-1.03,1.69),.078,'steel')
            plate([(s*x,z) for x,z in [(.76,.19),(1.08,.19),(1.08,.65)]],-1.08,.033,'gold')
            for z in [.29,.47]:bolt(s*1.01,-1.104,z)
        m.transform(start,rot=(0,0,i*pi/2))
    for i in range(-3,4):rod((i*.28,-1.03,2.132),(i*.28,1.03,2.132),.032,'gun',7)
    for s in (-1,1):
        for i in range(9):
            t=i/8;p=V((s*(.049+.945*t),-1.138,1.015+.65*t*t))
            u=V((s,0,1.38*t)).normalized();v=V((-u.z,0,u.x)) if i%2 else V((0,1,0))
            tube([p+u*(.107*cos(j*pi/4))+v*(.054*sin(j*pi/4)) for j in range(9)],.017,'tin',5,False)
    tube([(.137*cos(i*pi/10),-1.23,1+.209*sin(i*pi/10)) for i in range(11)],.042,'steel',9)
    box((0,-1.23,.84),(.44,.19,.36),'gold',.045)
    for s in (-1,1):
        for z in (.72,.96):bolt(s*.158,-1.33,z,.018,'gun')
    rod((0,-1.327,.875),(0,-1.343,.875),.062,'coal',12)
    plate([(-.049,.744),(.049,.744),(0,.875)],-1.345,.012,'coal')
    return [base,m.object('cage_bars')]


def drum(x,x2,r,k,n=20,y=0,z=.48):
    rod((x,y,z),(x2,y,z),r,k,n)
def grip(x,z=.41):
    plate([(x-.08,z),(x+.062,z),(x-.024,z-.228),(x-.13,z-.22)],0,.103,'coal')
    for j in range(4):box((x-.069+.013*j,0,z-.182+j*.037),(.109,.109,.016),'gun')
def handle(x,z,k):
    for s in (-1,1):
        beam((x+s*.165,0,z),(x+s*.115,0,z+.135),.045,'gun',.074)
    drum(x-.135,x+.135,.039,'coal',12,z=z+.14)
    drum(x-.071,x+.071,.041,k,12,z=z+.14)
def pu_minigun():
    m=Model()
    for x,x2,r,k in [(-.59,-.54,.169,'gun'),(-.54,-.48,.2,'gold'),(-.48,-.45,.203,'amber!'),(-.45,-.08,.208,'gun'),(-.09,-.015,.226,'gold'),(-.02,.022,.19,'coal'),(.087,.139,.165,'steel'),(.42,.49,.171,'gold'),(.49,.516,.167,'amber!'),(.52,.56,.165,'gun')]:drum(x,x2,r,k)
    for i in range(6):
        a=tau*i/6;y=.106*cos(a);z=.48+.106*sin(a)
        for x,x2,r,k in [(0,.6,.046,'steel'),(.16,.396,.048,'gun'),(.569,.599,.049,'tin'),(.6,.608,.035,'coal')]:
            drum(x,x2,r,k,12,y,z)
        box((-.26,.211*cos(a),.48+.211*sin(a)),(.287,.047,.098),'gold',.011,(a,0,0))
        box((-.26,.236*cos(a),.48+.236*sin(a)),(.21,.015,.037),'amber!',0,(a,0,0))
    drum(.31,.331,.164,'amber!')
    handle(-.26,.68,'gold');grip(-.41,.331)
    for i in range(11):
        a=pi*.95-i*.12
        y=.28*cos(a);z=.48-.29*sin(a)
        drum(-.245,-.06,.023,'brass',8,y,z);drum(-.254,-.229,.024,'gold',8,y,z)
    return [m.object('pu_minigun')]
def pu_rocket():
    m=Model()
    for a,b,r,k in [(-.63,-.565,.19,'coal'),(-.57,-.46,[.181,.117],'steel'),(-.475,.255,.119,'green'),(-.416,-.39,.14,'lime!'),(-.333,-.071,.13,'gun'),(-.05,.14,.128,'green'),(.14,.213,.145,'lime!'),(.202,.28,.158,'gun'),(.25,.34,.071,'steel'),(.32,.44,[.085,.152],'green'),(.42,.47,.151,'lime!'),(.465,.642,[.151,.016],'gold')]:drum(a,b,r,k)
    for i in range(6):drum(-.308+i*.039,-.294+i*.039,.139,'steel',16)
    for x in (-.248,.058):drum(x,x+.029,.063,'green',14,z=.714)
    grip(-.196);grip(.095)
    box((-.11,0,.629),(.19,.084,.093),'gun',.012)
    for a,b,r,k in [(-.288,.081,.054,'coal'),(-.31,-.23,.072,'steel'),(.031,.114,.077,'gun'),(.11,.118,.059,'lime!')]:
        drum(a,b,r,k,14,z=.714)
    for s in [-1,1]:
        for i in range(3):box((-.26+i*.072,.144*s,.48),(.034,.019,.097),'lime!',0,(0,.27,0))
    return [m.object('pu_rocket')]
def pu_flame():
    m=Model()
    for a,b,r,k in [(-.51,.021,.129,'gun'),(-.434,-.25,.134,'red'),(-.16,-.12,.14,'hot!'),(-.032,.408,.051,'steel'),(.33,.56,[.072,.174],'red'),(.51,.561,.18,'coal'),(.561,.57,.155,'hot!'),(.57,.579,.112,'coal')]:drum(a,b,r,k)
    grip(-.056);handle(-.288,.578,'hot!')
    for s in (-1,1):
        start=len(m.v)
        lathe([(0,.076),(.037,.117),(.328,.117),(.38,.083),(.4,.046)],'red')
        for z in [.023,.258,.36,.404]:lathe([(z,.12 if z<.36 else .084),(z+.034,.12 if z<.36 else .084)],'hot!' if z==.258 else 'gun')
        m.transform(start,(-.367,s*.125,.004))
        tube([(-.38,s*.15,.06),(-.19,s*.213,.044),(.014,s*.145,.085),(.125,s*.065,.254),(.127,0,.48)],.024,'coal',9)
    rod((0,0,.38),(.576,0,.309),.023,'brass')
    tube([(.576,0,.309),(.607,0,.314),(.654,0,.352)],[.016,.031,.003],'amber!',10)
    for s in (-1,1):
        for i in range(3):box((-.34+i*.046,s*.247,.171),(.023,.011,.084),'gold',0,(0,.21,0))
    for i in range(7):drum(.031+i*.043,.048+i*.043,.066,'steel',12)
    for i in range(8):
        a=i*pi/4
        beam((.376,.089*sin(a),.48+.089*cos(a)),(.487,.144*sin(a),.48+.144*cos(a)),.022,'coal')
    return [m.object('pu_flame')]
def pu_reinforce():
    m=Model()
    box((0,0,.312),(1.04,.68,.622),'ink',.07)
    for z in [.081,.558]:
        box((0,0,z),(1.09,.73,.079),'blue',.038)
        box((0,0,z+.039),(1.05,.715,.023),'cyan!')
    for s in (-1,1):
        box((s*.36,0,.344),(.117,.77,.682),'gun',.026)
        box((s*.36,-.4,.405),(.131,.074,.183),'steel',.02)
        box((s*.36,-.44,.408),(.078,.024,.093),'coal')
        for j in range(2):beam((0,-.367,.306+j*.14),(s*.208,-.367,.183+j*.14),.078,'cyan!',.04)
    handle(0,.623,'blue')
    for j in range(2):
        start=len(m.v)
        plate([(-.121,.05),(-.076,0),(.076,0),(.121,.05),(.121,.339),(.062,.389),(-.062,.389),(-.121,.34)],0,.027,'steel')
        for i in range(3):box((0,-.018,.076+i*.047),(.141,.015,.019),'ink')
        rod((0,-.016,.318),(0,-.022,.318),.032,'coal',10)
        m.transform(start,(.381+j*.045,-.459-j*.033,.116),(.12,j*.51-.4,0))
        tube([(.29,0,.68),(.29,-.38,.67),(.29,-.48,.598),(.256+j*.198,-.52,.43)],.014,'tin')
    return [m.object('pu_reinforce')]
def pu_airstrike():
    m=Model()
    box((0,0,.32),(.68,.43,.64),'green',.056)
    for s in [-1,1]:
        box((s*.301,0,.341),(.095,.477,.68),'gun',.028)
        box((s*.301,-.242,.49),(.051,.014,.254),'hot!')
    box((0,-.22,.462),(.455,.056,.223),'coal',.024)
    box((0,-.254,.463),(.385,.017,.155),'amber!')
    for i in range(9):box((-.157+i*.039,-.266,.45),(.016,.01,.049+.034*sin(i*1.72)),'coal')
    for j in range(4):box((-.067,-.225,.083+j*.057),(.321,.039,.029),'steel')
    for s in (-1,1):
        for z in [.07,.27,.624]:bolt(s*.297,-.244,z,.022,'steel')
        rod((s*.246,0,.692),(s*.246,0,.712),.059,'amber!')
    for z in [.13,.251]:
        bolt(.18,-.24,z,.054,'steel')
        box((.18,-.267,z),(.054,.021,.014),'bone',0,(0,-.55,0))
    for x in [-.259,.246]:
        rod((x,0,.64),(x,0,.749),.05,'coal')
        tube([(x,0,.74),(x*1.21,0,1.31 if x<0 else .981)],[.024,.012],'steel')
    lathe([(.63,.167),(.694,.17),(.73,.137)],'coal')
    lathe([(.727,.134),(.871,.129),(.92,.094),(.943,.034)],'hot!')
    for i in range(6):
        a=i*tau/6;tube([(.144*cos(a),.144*sin(a),.69),(.141*cos(a),.141*sin(a),.91),(0,0,.972)],.011,'gun',6)
    return [m.object('pu_airstrike')]
def pu_shield():
    m=Model()
    contour=[(-.25,0),(.25,0),(.439,.172),(.439,1.058),(.306,1.2),(-.306,1.2),(-.439,1.058),(-.439,.172)]
    for s in (-1,1):
        plate([(s*x,z) for x,z in [(0,.04),(.24,.04),(.41,.19),(.41,1.04),(.29,1.163),(0,1.163)]],0,.107,'ink')
        plate([(s*x,z) for x,z in [(.031,.091),(.219,.091),(.362,.223),(.362,.68),(.031,.517)]],-.062,.06,'gun')
        for j in range(2):beam((0,-.12,.289+j*.171),(s*.244,-.12,.421+j*.171),.068,'violet!',.032)
        for z in [.23,.593,1.041]:bolt(s*.318,-.099,z,.023)
        tube([(s*.18,.04,.32),(s*.18,.172,.41),(s*.18,.172,.73),(s*.18,.04,.845)],.034,'rubber')
    for y,r,k in [(0,.05,'steel'),(-.05,.033,'violet!')]:
        tube([(x,y,z) for x,z in contour+[contour[0]]],r,k,10)
    for y,a,b,k in [(-.062,.695,.28,'steel'),(-.087,.646,.218,'coal'),(-.119,.576,.147,'lens')]:
        box((0,y,.891),(a,.05,b),k,.028)
    for z in [.84,.936]:box((0,-.148,z),(.537,.008,.017),'violet!')
    for s in (-1,1):
        box((s*.296,-.106,1.017),(.054,.024,.056),'bone')
        beam((s*.076,-.108,.149),(s*.261,-.108,.229),.052,'steel',.025)
        for j in range(3):box((s*.326,-.121,.359+j*.076),(.056,.026,.032),'steel')
    return [m.object('pu_shield')]

props=[gate_frame,barrier,cage,pu_minigun,pu_rocket,pu_flame,pu_reinforce,pu_airstrike,pu_shield]
def generate(fn,mode,folder='props'):
    reset();tag=fn.__name__;objects=fn()
    end=mode=='final'
    if tag.startswith('pu_'):
        for o in objects:
            if tag in ('pu_minigun','pu_rocket','pu_flame'):
                o.data.transform(Matrix.Rotation(-.22,4,'Y'))
            lo,hi=bounds(objects)
            o.data.transform(Matrix.Translation((-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z)))
    if folder=='props' and not tag.startswith('pu_'):
        lo,hi=bounds(objects);d=hi-lo
        width,height={'gate_frame':(5,3),'barrier':(4.4,1.3),'cage':(2.2,2.2)}[tag]
        scale=Matrix.Diagonal((width/d.x,2.2/d.y if tag=='cage' else 1,height/d.z,1))
        for o in objects:o.data.transform(scale@Matrix.Translation((-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z)))
    lo,hi=bounds(objects);span=max(hi-lo)
    note(tag,hi-lo,sum(map(tri,objects)))
    if tag!='road_tile':surface(objects,1024 if end else 384,tag,span*.48)
    if end:
        _,counts=export(objects,root/'assets/models'/folder/(tag+'.glb'))
        assert sum(counts.values())<(8000 if folder=='props' else 12000 if tag.startswith('building') else 100000)
    studio(span*1.19)
    B.object.light_add(type='AREA',location=(0,-1.03*span,.55*span))
    fill=C.object;fill.data.energy=span**2*64;fill.data.shape='DISK';fill.data.size=span*1.34
    fill.rotation_euler=V((0,1,-.13)).to_track_quat('-Z','Y').to_euler()
    fill.data.color=(.72,.84,1)
    a,t={'road_tile':(-10,54),'props_roadside':(-24,29),'pu_minigun':(36,24),'pu_rocket':(19,22),'pu_flame':(23,19),'barrier':(18,19),'gate_frame':(-15,19)}.get(tag,(-24,18))
    path=root/'assets/renders'/folder/(tag+'.png') if end else tmp/(tag+'_'+mode+'.png')
    view(path,objects,a,t,1024 if end else 296,5 if end else 2)
def batch(items):
    for fn in items:
        if len(args)<2 or fn.__name__ in args[1:]:generate(fn,args[0] if args else 'final')
if __name__=='__main__':batch(props)




