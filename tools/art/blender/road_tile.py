"""Dusk city kit. Blender -b --factory-startup -P tools/art/blender/road_tile.py -- final [asset ...]"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.dont_write_bytecode=True
from gate_frame import *

def rubble(x,y,z,r,n):
    for i in range(n):
        a=rand(0,tau);d=rand(.03,1);u=x+r*cos(a)*d;v=y+.75*r*sin(a)*d
        s=rand(.067,.234)*r;h=z+r*.27*(1-d)
        pts=[(u+s*rand(.66,1.3)*cos(j*tau/5),v+s*rand(.53,1.14)*sin(j*tau/5),z) for j in range(5)]
        grid([pts,[(x1+s*.27,y1+s*.21,h+s*rand(.41,1.54)) for x1,y1,_ in pts]],pick(['stone','dust','brick','dust','gun']))
def escape(x,z,n):
    for j in range(n):
        h=z+j*2.83
        for y in [-.12,-1.02]:
            box((x,y,h),(3.73,.085,.134),'rust')
        for i in range(14):box((x-1.78+i*.274,-.562,h),(.139,.968,.065),'gun')
        for i in range(12):box((x-1.8+i*.326,-1.02,h+.454),(.046,.047,.92),'steel')
        for s in [-1,1]:
            beam((x+s*1.72,-.99,h),(x+s*1.72,-.08,h-.9),.084,'rust')
            rod((x+s*1.8,0,h+.89),(x+s*1.8,-1.06,h+.89),.038,'gun',6)
        for t in [.36,.91]:box((x,-1.017,h+t),(3.69,.06,.065),'rust')
        if j==n-1:continue
        side=(-1)**j
        def stair(t,y,b=0):return (x+(t-.5)*2.77*side,y,h+2.83*t+b)
        for y in [-.14,-.877]:
            beam(stair(0,y),stair(1,y),.103,'gun')
            if y<-.4:
                beam(stair(0,y,.82),stair(1,y,.82),.056,'rust')
                for i in range(6):beam(stair(i/6,y),stair(i/6,y,.82),.033,'gun')
        for i in range(11):box(stair(i/11,-.48),(.27,.747,.061),'steel')
def window(x,z,kind,lit,board):
    box((x,-.018,z),(1.426,.125,1.936),'coal')
    for s in [-1,1]:
        box((x+.73*s,-.106,z),(.101,.19,2.1),'stone' if kind!=1 else 'gun')
        box((x,-.108,z+s*.988),(1.62,.26,.132),'stone')
    box((x,-.124,z),(.068,.063,1.87),'gun')
    box((x,-.132,z+.244),(1.39,.068,.071),'gun')
    for s in [-1,1]:
        x1=x+s*.342
        for high in [True,False]:
            lo,hi=(z+.29,z+.911) if high else (z-.915,z+.19)
            k='lit!' if lit else pick(['glass','lens','glass','glass'])
            if rand(0,1)<.47:
                pts=[(x1-.302,hi),(x1-.302,lo+rand(.01,.27)),(x1-.163,lo+rand(.14,.46)),(x1-.094,hi-.22),(x1+.017,hi-.396),(x1+.24,hi-.14),(x1+.301,lo+.21),(x1+.301,hi)]
                face([(u,-.092,v) for u,v in pts],k)
                face([(x1-.295,-.092,lo),(x1+.29,-.092,lo),(x1+.27,-.092,lo+.184),(x1+.15,-.092,lo+.053)],'glass')
            else:box((x1,-.094,(lo+hi)*.5),(.608,.018,hi-lo),k)
    if board:
        for i in range(3):
            box((x,-.226-i*.034,z-.39+i*.37),(1.72,.05,.22),pick(['rust','web','dust']),0,(0,rand(-.39,.39),0))
def building(kind):
    m=Model();random.seed(kind*651+5)
    n=[3,4,2][kind];h=3+n*2.83;wall=['brick','stone','teal'][kind]
    # Recessed core with a ripped top storey and exposed floor plates.
    box((0,1.69,(h-2.67)/2),(7.94,3.04,h-2.67),'dust')
    for i in range(n+1):
        z=3+i*2.83
        if i<n:box((0,1.56,z),(8,3.46,.203),'stone')
        if i==n:continue
        for j in range(4):
            x=-3+j*2
            if i==n-1 and j in [[2,3],[0],[1,2]][kind]:
                pts=[(x-1,z),(x+1,z)]+[(x+1-a*.2,z+rand(.08,.58)+.59*abs(cos(j+a*.24))) for a in range(11)]
                plate(pts,.135,.29,wall)
                for k in range(3):
                    a=x+rand(-.8,.8)
                    tube([(a,.12,z+.47),(a,.12,z+1),(a+rand(-.46,.46),rand(-.25,.25),z+rand(1.3,2.34))],.026,'rust',5)
                rubble(x,.89,z+.092,.75,12)
                continue
            box((x,.132,z+1.41),(1.993,.307,2.82),wall)
            if i==n-1:
                box((x,1.477,h),(2,3.37,.18),'stone')
                plate([(x-1,h),(x+1,h)]+[(x+.994-u*.199,h+rand(.2,.8)) for u in range(11)],.032,.367,wall)
                box((x,3,z+1.41),(2,.31,2.8),'dust')
            window(x,z+1.49,kind,(j+i*3+kind)%7==1 or (i==0 and j==3-kind) or (kind==1 and i==1 and j==1),(j*3+i+kind)%7==0)
            if rand(0,1)<.54:
                for t in range(6):
                    a=x+rand(-.71,.71)
                    face([(a,-.026,z+.49),(a+.069,-.026,z+.48),(a+.007,-.026,z+rand(.01,.35))],'dust')
    for s in [-1,1]:
        for j in range(3):
            x=s*(3.92-.24*j)
            box((x,1.72,1.44),(.14,3.18,2.88),'dust')
        box((s*3.89,1.59,(h-2.74)*.5),(.18,3.24,h-2.74),wall)
        for i in range(n-1):
            start=len(m.v);window(0,1.42,kind,False,False);m.transform(start,(s*4,1.65,3+2.83*i),(0,0,s*pi/2))
        rod((s*3.83,-.2,.12),(s*3.83,-.2,h-2.82),.077,'rust')
        for i in range(n):
            box((s*3.84,-.169,1+i*2.83),(.247,.281,.12),'gun')
    # Roll-up shutters and a dented illuminated shop fascia.
    for i in range(3):
        x=(i-1)*2.52
        box((x,0,1.316),(2.46,.267,2.62),'gun')
        for j in range(15):
            if kind==2 and i==1 and j<6:continue
            box((x,-.147,.074+j*.155),(2.31,.1,.132),'dust' if i==1 else 'steel')
        box((x-1.19,-.18,1.23),(.149,.242,2.46),'stone')
    box((0,-.3,2.65),(7.82,.592,.588),['teal','rust','gun'][kind])
    for j in range(11):
        x=-3.51+j*.687
        box((x,-.627,2.65),(.58,.068,.38),'coal')
        if j not in (2,7,8):
            box((x,-.674,2.67),(.465,.029,.078),'lit!' if j%3 else 'bone',0,(0,-.23,0))
    if kind==2:
        for i in range(19):
            box((-3.55+i*.396,-.72,2.37),(.393,1.01,.107),'red' if i%2 else 'bone',0,(.347,0,0))
    if kind==0:
        box((-3.78,-.59,6.51),(.46,.93,4.35),'teal',.063)
        for j in range(5):box((-3.78,-1.07,5+j*.75),(.296,.083,.46),'lit!' if j%3 else 'coal')
    for j in range(3):
        x=rand(-3.42,3.42)
        box((x,-.34,1.13),(.214,.142,2.51),'web',0,(0,rand(-.69,.69),0))
    escape([-1.83,1.82,-1.77][kind],3,n if kind!=2 else 1)
    for i in range(6):
        x=rand(-3.35,3.35);z=rand(3,h-3)
        tube([(x,-.278,z),(x+.166,-.292,z-.24),(x+.131,-.274,z-.5),(x+.51,-.253,z-1.1)], [.037,.021,.032,.006],'coal',4)
    # Exposed services and rusting window units.
    for i in range(n-1):
        x=[2.92,-2.91,2.88][kind]
        z=3.48+i*2.83
        box((x,-.354,z),(1.15,.565,.592),'bone')
        box((x-.243,-.661,z),(.499,.059,.468),'gun')
        for j in range(7):box((x-.24,-.699,z-.172+j*.054),(.451,.021,.022),'steel')
        rod((x+.254,-.66,z),(x+.254,-.701,z),.208,'coal',14)
        for j in range(4):box((x+.254,-.723,z),(.042,.027,.378),'steel',0,(0,j*pi/4,0))
        tube([(x-.51,-.41,z),(x-.76,-.412,z-.22),(x-.76,-.354,z-.56),(x-.956,-.124,z-.721)],.038,'gun',6)
    for j in range(2):
        pts=[(-3.84+i*.47,-.42-.43*sin(pi*i/16),h-3.23-.44*j-1.42*sin(pi*i/16)) for i in range(17)]
        tube(pts,.024,'coal',5)
    if kind==1:
        start=len(m.v)
        for a in [-.66,.66]:
            for b in [-.66,.66]:box((a,b,.44),(.132,.12,.87),'gun')
        lathe([(.75,1.05),(1.92,1.05),(2.24,.15)],'rust',16)
        for z in [.84,1.8]:lathe([(z,1.09),(z+.083,1.09)],'gun',16)
        m.transform(start,(1.86,1.84,h),scale=(.86,.86,.687))
    for x in [-2.9,1.4,3.51]:rubble(x,-.64,0,rand(.46,.79),13)
    return [m.object('building_'+'abc'[kind])]
def building_a():return building(0)
def building_b():return building(1)
def building_c():return building(2)


def vehicle(bus):
    m=Model()
    if not bus:
        # Crumpled sedan with empty cabin, bent roof pillars and a stripped front axle.
        plate([(-2,.28),(-2.04,.58),(-1.83,.77),(-1.36,.74),(-.98,.914),(.95,.918),(1.887,.824),(2,.39),(1.56,.236),(-1.48,.21)],0,1.56,'teal')
        for s in (-1,1):
            y=s*.769
            for x in [-1.25,1.27]:tire(x,y,.347,.345,12)
            for x,dx in [(-1.08,-.51),(.167,.178),(1.4,.861)]:
                beam((x,y,.764),(dx,y*.87,1.437),.1,'gun')
            box((.15,0,1.432),(1.553,1.432,.08),'rust',.037,(.06,-.032,0))
            box((.136,y,.826),(2.77,.091,.065),'steel')
            for x in [-.428,.626]:
                box((x,y,.576),(.91,.065,.398),'rust' if x<0 else 'teal')
                box((x+.312,y*1.061,.726),(.139,.052,.044),'tin')
            for x in [-.031,.666]:
                box((x,.427*s,1.038),(.186,.503,.392),'coal',.028,(0,.24,0))
            face([(-.94,y,.849),(-.472,y*.946,1.353),(-.457,y*.95,1.128),(-.17,y,.911)],'glass')
            rod((-2.021,s*.512,.646),(-2.091,s*.512,.646),.124,'bone' if s>0 else 'coal',12)
        box((-1.524,0,.92),(.922,1.48,.088),'teal',.035,(.075,.193,-.061))
        box((-2.047,0,.358),(.142,1.68,.161),'steel',.035,(.076,0,-.038))
        box((-2.034,0,.595),(.131,.762,.251),'coal')
        for i in range(7):box((-2.116,-.301+i*.1,.59),(.041,.032,.222),'rust')
    else:
        plate([(-1.17,.23),(-1.24,1.12),(-1.18,1.52),(1.18,1.52),(1.25,.36),(.921,.21)],0,1.94,'rust')
        for s in [-1,1]:
            start=len(m.v);tire(0,0,0,.43,12);m.transform(start,(s*1.152,.08,.431),(0,0,pi/2))
            box((s*1.163,-.908,2.139),(.113,.14,1.459),'gun',0,(-.042,0,0))
            box((s*1.155,.845,2.139),(.12,.12,1.47),'rust')
            box((s*.621,-.122,1.629),(.68,.248,.91),'coal',.063,(-.17,0,0))
            box((s*.911,-1,.826),(.459,.135,.257),'gun')
            for x in [.798,1.025]:bolt(x*s,-1.082,.837,.094,'bone' if s>0 else 'coal')
            face([(s*.093,-.948,2.796),(s*1.09,-.948,2.765),(s*1.09,-.971,1.59),(s*.88,-.966,2.08),(s*.826,-.967,1.88),(s*.615,-.965,2.411)],'glass')
            tube([(s*1.16,-.85,2.63),(s*1.432,-1.131,2.58),(s*1.43,-1.158,2.23)],.029,'gun')
            box((s*1.43,-1.158,2.188),(.146,.127,.319),'coal',.023)
        box((0,0,2.953),(2.457,2,.363),'gun',.059)
        box((0,-.951,2.155),(.074,.073,1.326),'steel')
        box((0,-1.003,2.964),(1.779,.045,.244),'coal')
        warning(0,-1.065,1.284,1.28,.157,'gold',.16)
        for x in [-.821,0,.821]:
            box((x,-1.043,3.094),(.132,.073,.063),'amber!')
        for x in [-.47,.47]:beam((x,-1.043,1.51),(x+.34,-1.063,2.087),.038,'steel')
        box((0,-1.01,1.29),(2.343,.073,.197),'gold')
        box((0,-1.034,.434),(2.51,.18,.186),'steel',.025)
        for j in range(6):box((0,-1.013,.649+.072*j),(1.242,.119,.042),'gun')
        for j in range(4):beam((rand(-1,1),.403,3.041),(rand(-1,1),1.186,rand(3,3.39)),.058,'rust')
    return m.object('bus_front' if bus else 'wrecked_car')
def lamp(lit):
    m=Model()
    lathe([(0,.24),(.08,.242),(.14,.154),(.74,.124),(.85,.079),(4.66,.054)],'gun',10)
    tube([(0,0,4.62),(0,0,4.86),(.14,0,5.08),(.377,0,5.212),(1.432,0,5.24)],.059,'steel')
    beam((0,0,4.51),(.795,0,5.232),.031,'gun')
    box((1.51,0,5.199),(.833,.403,.157),'gun',.063)
    box((1.54,0,5.12),(.669,.33,.111),'lit!' if lit else 'glass',.044)
    for z in [.359,.63,2.41]:lathe([(z,.166 if z<1 else .095),(z+.091,.166 if z<1 else .095)],'gold' if z<1 else 'rust')
    return m.object('street_lamp_lit' if lit else 'street_lamp')
def props_roadside():
    objects=[vehicle(False),vehicle(True),lamp(False),lamp(True)]
    m=Model();jersey(0,0,2.49,.961);objects.append(m.object('jersey_barrier'))
    m=Model();lathe([(0,.302),(.898,.303)],'rust',20)
    for z in [.02,.283,.616,.882]:lathe([(z,.317),(z+.039,.317)],'gun',20)
    lathe([(.908,.274),(.943,.253)],'fire!')
    for i in range(10):
        x=rand(-.16,.16);y=rand(-.136,.136)
        loft([(.932,x,y,.095,.089),(1.098,x+.04,y,.062,.054),(rand(1.134,1.51),x-.041,y+.024,.004,.005)],pick(['amber!','fire!']),6)
    objects.append(m.object('oil_drum'))
    m=Model();rubble(0,0,0,1.084,65)
    for i in range(7):box((rand(-.56,.58),rand(-.4,.4),.25),(.62,.152,.166),'stone',0,(rand(-1,1),rand(-.52,.52),rand(0,pi)))
    objects.append(m.object('rubble_pile'))
    for ob,p in zip(objects,[(1.38,-1.72),(-2.15,1.18),(-3.442,2.576),(1.662,2.44),(-2.2,-1.69),(.199,.653),(2.59,.48)]):
        lo,hi=bounds([ob]);ob.data.transform(Matrix.Translation((0,0,-lo.z)))
        ob.location=(*p,0)
    return objects


def streets(items):
    for fn in items:
        if len(args)<2 or fn.__name__ in args[1:]:generate(fn,args[0] if args else 'final','env')
if __name__=='__main__':streets([building_a,building_b,building_c,props_roadside])


def road_tile():
    random.seed(777)
    final=not args or args[0]=='final';n=2048 if final else 768
    rng=np.random.default_rng(1286)
    def f(i,j):return field(n,i,j,rng)
    y,x=(np.indices((n,n),dtype='f')+.5)/n
    x=(x-.5)*10;y*=20
    grit=f(n,n);chips=f(n//2,n//3);grime=.48*f(14,7)+.33*f(32,16)+.28*f(91,44)+.26*chips+.11*grit
    height=.27*chips+.32*grit+.18*grime
    dust=np.clip((abs(x)-3.53)*.92+.19*grime,0,1)
    tirewear=np.zeros_like(x)
    for k in (-4.05,-2.62,-.72,.72,2.62,4.05):
        tirewear+=np.exp(-((x-k-.093*np.cos(y*pi/5))/.163)**2)
    oil=np.maximum(0,np.minimum(1,(-grime-.61)*2.8))
    # Cracked aggregate. Draw short jagged segments on the height field, wrapping Y.
    cracks=np.zeros_like(x)
    def fissure(a,b,angle,length,width,depth):
        for i in range(length):
            angle+=rand(-.64,.64)
            c=a+sin(angle)*rand(.061,.201);d=b+cos(angle)*rand(.082,.209)
            xs=np.arange(max(0,int((min(a,c)/10+.5)*n)-5),min(n,int((max(a,c)/10+.5)*n)+6))
            ys=np.arange(int(min(b,d)*n/20)-4,int(max(b,d)*n/20)+6)
            if not len(xs):return
            u=(xs+.5)*10/n-5-a;v=(ys[:,None]+.5)*20/n-b
            dx=c-a;dy=d-b
            t=np.clip((u*dx+v*dy)/(dx**2+dy**2),0,1)
            dist=((u-t*dx)**2+(v-t*dy)**2)**.5
            idx=np.ix_(ys%n,xs)
            cracks[idx]=np.maximum(cracks[idx],np.exp(-(dist/(width+.003))**1.5))
            if depth and rand(0,1)<.124:fissure(a,b,angle+pick([1,-1])*1.15,random.randint(3,12),width*.56,depth-1)
            a,b=c,d
    for i in range(63):fissure(rand(-4.9,4.9),rand(0,20),rand(0,tau),random.randint(7,32),rand(.012,.036),2)
    wear=np.clip((grime+.55*chips+.22*grit+1.02)*1.3,0,1)
    # Three lanes of 10/3 m: dashed lines between them at x = +-1.667.
    paint=((abs(abs(x)-4.21)<.075)|((abs(abs(x)-10/6)<.082)&((y+.73)%4<1.78)))
    # Short angled shoulder stripes and old double yellow lines.
    yellow=((abs(abs(x)-4.476)<.044)|((abs(x)>4.32)&(abs(x)<4.58)&((y-abs(x))%.85<.19)))
    lines=(paint|yellow)*wear*(1-.79*cracks)
    skid=np.zeros_like(x)
    for y0,x0,rise in [(3.2,-2.24,1.88),(14,2.61,-1.42)]:
        t=(y-y0)/4.3
        for sign in (-1,1):
            delta=abs(x-x0-.76*sign-rise*(np.clip(t,0,1)-.37)**2)
            skid+=((t>0)&(t<1)&(delta<.135))*(.5+.45*np.cos(delta*116))*(1-np.clip(t,0,1)**4)
    patch=np.zeros_like(x)
    for a,b,width,length in [(-2.51,8.4,1.28,1.67),(2.04,3.71,1.02,.52),(-3.731,17.713,.517,1.42)]:
        patch+=np.maximum(abs(x-a)/width,abs(y-b)/length)+.053*grime<1
    h=height-2.27*cracks+.24*lines-.34*patch
    value=.268+.06*grime+.034*grit+.033*chips-.033*tirewear-.055*patch-.114*skid
    rgb=value[:,:,None]*np.array([.88,.94,1.01],'f')
    rgb+=dust[:,:,None]*np.array([.105,.075,.038],'f')
    rgb*=1-.56*oil[:,:,None]-.91*cracks[:,:,None]
    ink=np.where(yellow[:,:,None],np.array([.81,.47,.12],'f'),np.array([.81,.777,.69],'f'))
    rgb+=lines[:,:,None]*(ink-rgb)
    orm=np.stack((1-.55*cracks,.765-.38*oil+.094*grit-.054*tirewear,np.zeros_like(x)),2)
    ims=[image('road_tile_'+k,arr,i!=0) for i,(k,arr) in enumerate([('color',rgb),('normal',normal(h,.328)),('orm',orm)])]
    m=Model();face([(-5,-10,0),(5,-10,0),(5,10,0),(-5,10,0)],'stone')
    asphalt=m.object('asphalt');me=asphalt.data
    me.materials.clear();me.materials.append(material(ims,'Wet macadam',False))
    layer=me.uv_layers.new()
    for l,p in zip(layer.data,[(0,0),(1,0),(1,1),(0,1)]):l.uv=p
    m=Model()
    for s in [-1,1]:
        for i in range(20):
            k='stone' if i%5 else 'dust'
            y0=i-9.5
            grid([[(s*4.8+a,y0+b,z) for a,b in cham(r,d,.023)] for z,r,d in [(0,.2,.495),(.147,.2,.495),(.173,.179,.476)]],k)
        for j in range(14):
            a=s*rand(4.09,4.55);b=rand(-9.45,9.45)
            rubble(a,b,.001,rand(.085,.29),random.randint(3,8))
        for j in range(9):
            box((s*rand(3.21,4.37),rand(-9.47,9.47),.006),(rand(.08,.2),rand(.09,.27),.009),pick(['dust','web','bone']),0,(0,0,rand(-2,2)))
        for j in range(4):
            y0=-7.55+j*5
            box((s*4.443,y0,.008),(.253,.673,.013),'coal')
            for i in range(9):box((s*4.443,y0-.281+i*.07,.021),(.245,.039,.018),'gun')
    curb=m.object('kerbs_and_litter')
    surface([curb],n,'road_tile_kerb',.84)
    return [asphalt,curb]
if __name__=='__main__':streets([road_tile])



