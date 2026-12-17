"""Original Red Mile characters, in metres. Local axes: camera right, down, towards camera.
Meshes are clothing, armour, and full protective headgear. No extracted game models.
"""
from gear import *
from math import exp,atan2,radians
import random
import gear
V=tuple
def AtoB(a,b,v):return add(mul(a,1-v),mul(b,v))
def power(x,n):return copysign(abs(x)**n,x)
def bell(x):return exp(-x*x)
def profile(v,keys):
    v=clamp(v)*(len(keys)-1)
    i=int(min(len(keys)-2,v))
    return mix(keys[i],keys[i+1],v-i)
def loop(u):return (u-.5)*tau
def film(u,v):return .132+.52*u,.845-.36*v
def soft(u,v):return .053+.891*u,.952-.865*v
def tape(u,v):return .022+.95*u,.829-.285*v
def pick(u,v):return .212+.085*u,.830-.135*v
def linen(u,v):return .12+.416*u,.72-.56*v
def lens(u,v):return .32+.53*u,.47-.13*v
def plateuv(u,v):return .024+.931*u,.96-.79*v
def wear(u,v):return .11+.078*u,.916-.124*v
def straight(a,b):return lambda t:AtoB(a,b,t)
def cord(k,mat,name,a,b,r,guide=ez,uv=tape,n=7):
    tube(k,mat,name,straight(a,b),r,1,n,guide,uv)
def ball(k,m,name,p,rad,A=(ex,ey,ez),n=18,h=11,softness=1,tex=film):
    def fn(u,v):
        a=loop(u);t=(v-.5)*pi*.99995;r=cos(t)**softness
        return at(p,A,rad[0]*r*power(sin(a),softness),rad[1]*power(sin(t),softness),rad[2]*r*power(cos(a),softness))
    grid(k,m,name,n,h,fn,tex)
def block(k,m,name,p,sz,curve=.27,A=(ex,ey,ez),tex=film,n=16):
    ball(k,m,name,p,mul(sz,.5),A,n,8,curve,tex)
def washer(k,m,name,p,A,r,deep,uv=spot,n=20):
    def shape(u,v):
        a=u*tau;rr=r*profile(v,[.95,1,1,.93])
        return at(p,A,rr*cos(a),rr*sin(a),deep*(v-.5))
    grid(k,m,name,n,3,shape,tape)
    for sign in [-1,1]:
        grid(k,m,name,n,1,lambda u,v:at(p,A,r*(.93-.929*v)*cos(u*tau),r*(.93-.929*v)*sin(u*tau),sign*.5*deep),uv,flip=sign<0)
def point(p,A,u,v,w):return at(p,A,u,v,w)
def panelset(k,m,title,fun,n=28,h=14,tex=soft,edge='Soot',thick=.002,seams=(),double=False):
    grid(k,m,title,n,h,fun,tex,double=double)
    if edge:
        for i in (0,1):tube(k,edge,title+' / кант',lambda u:fun(u,i),thick,n,5,ey)
    for a in seams:tube(k,edge or m,title+' / шов',lambda v:fun(a,v),thick*.77,h,4,ez)
def pouch(k,name,p,A,w,h,d,cloth='Cinder',tag=True):
    block(k,cloth,name,p,(w,h,d),.267,A,linen)
    block(k,'Soot',name+' / шов',at(p,A,0,-h*.246,.29*d),(w*1.032,h*.491,d*.59),.22,A,tape,12)
    block(k,'Leather',name+' / клапан',at(p,A,0,-h*.244,.41*d),(w*1.014,h*.44,d*.432),.23,A,tape,12)
    block(k,'Soot',name+' / застёжка',at(p,A,0,-h*.082,.51*d),(w*.304,h*.679,d*.28),.22,A,tape,12)
    if tag:dome(k,'Brass',name+' / кнопка',at(p,A,0,h*.093,.67*d),A,min(.0065,w*.094),.003,10,3)
def detailplate(k,m,name,p,A,w,h,rise,wearUV=film):
    def fn(u,v):
        x=(u-.5)*w*(1-.157*abs(2*v-1)**6)
        y=(v-.5)*h*(1-.14*abs(2*u-1)**4)
        return at(p,A,x,y,rise*(1-.854*(2*u-1)**2-.242*(2*v-1)**2))
    panelset(k,m,name,fn,10,7,wearUV,'Soot',.003,[0,1],True)
    for u in [.113,.887]:
        for v in [.1,.9]:dome(k,'Brass','Заклёпка',fn(u,v),A,.0047,.0028,8,2)
    return fn
def headset(role):
    k='Head';leader=role in ('Cashier','RoadCaptain')
    cloth=profiles[role][1];light=profiles[role][0] in ('Light','Medium')
    hood=role in ('Marksman','Sentry','Runner')
    breathing=role in ('Cashier','Breacher','RoadCaptain','Bruiser')
    pilot=role in ('Cashier','Lookout')
    # Close-fitting fire hood, with a separate lower jaw.
    ball(k,'Rubber','Подшлемник',(0,-.019,.009),(.085,.116,.106),n=28,h=16,softness=.88,tex=linen)
    ball(k,'Duck','Челюсть',(0,.042,.035),(.078,.075,.079),n=19,h=11,softness=.79,tex=linen)
    # Curved lenses with a rubber gasket, rolled rim and nose notch.
    glass='Amber' if role in ('Cashier','Marksman','Lookout','Breacher') else 'Smoke'
    twin=role in ('Bruiser','RoadCaptain','Sentry')
    if not twin:
        def visor(u,v,inflate=0):
            t=u*2-1;s=v*2-1
            a=t*(.99 if pilot else .938)*(1-.101*abs(s)**5)
            r=.110+.0045*(1-s*s)+inflate
            bridge=.017*bell(t/.18)*cubic(v/.96)
            return r*sin(a),-.020+.0305*s*(1-.11*t*t)-.005*abs(t)+.005*t*t-bridge,.022+r*cos(a)
        def lensuv(u,v):return u,1-v
        grid(k,glass,'Баллистическое стекло',31,9,visor,lensuv)
        for edge,n in ((lambda u:(u,0),28),(lambda u:(u,1),28),(lambda u:(0,u),7),(lambda u:(1,u),7)):
            tube(k,'Rubber','Обтюратор',lambda t:visor(*edge(t),-.003),.0091,n,7,ez,wear)
            tube(k,'Iron','Защитная рамка',lambda t:visor(*edge(t),.0042),.0029,n,5,ez)
        for i in (-1,1):
            A=frame((i,.02,.49),(i*.49,0,-1))
            p=i*.089,-.014,.066
            block(k,'Soot','Резинка',p,(.082,.046,.014),.31,A,tape)
            block(k,'Iron','Скоба очков',at(p,A,0,0,.009),(.025,.035,.012),.19,A,plateuv,12)
            for v in [-.011,.011]:dome(k,'Brass','Винт скобы',at(p,A,0,v,.014),A,.0035,.0017,8,2)
    else:
        for s in [-1,1]:
            A=frame((s*.239,-.006,1))
            p=s*.041,-.021,.113
            washer(k,'Rubber','Резиновый наглазник',p,A,.043,.038,spot,22)
            q=at(p,A,0,0,.019)
            torus(k,'Iron','Очки сварщика',q,A,.036,.0057,22,6)
            torus(k,'Brass','Кольцо',at(q,A,0,0,.003),A,.0322,.0014,22,4)
            dome(k,glass,'Сферическое стекло',at(q,A,0,0,.002),A,.032,.009,20,7,lambda u,v:(.5+.45*(1-v)*cos(tau*u),.5-.47*(1-v)*sin(tau*u)))
            cord(k,'Soot','Ремень оправы',(s*.072,-.017,.099),(s*.086,-.02,.004),.014,ey)
    if breathing:
        def guard(u,v):
            t=2*u-1;w=.083-.023*v
            y=.025-.034*bell(t/.31)+v*(.086+.026*bell(t/.6))+.006*cos(pi*t)
            z=.118+.036*bell((v-.39)/.63)-.080*abs(t)**1.32-.008*v**4
            return (t*w,y,z)
        panelset(k,'Iron' if leader or role=='Bruiser' else 'Mile','Челюсть / щиток',guard,22,12,plateuv,'Soot',.005,[0,1],True)
        for j in [-1,1]:
            for v in (.2,.82):
                p=guard(.5+j*.41,v);A=frame((j*.77,0,1))
                dome(k,'Brass','Винт',add(p,(0,0,.002)),A,.0047,.0024,10,3)
            for i in range(3):
                x=.5+j*(.04+i*.069)
                a=guard(x,.35+.055*i);d=guard(x,.76-.021*i)
                q=add(mul(add(a,d),.5),(0,0,.006))
                A=frame((.54*j,0,1))
                block(k,'Rubber','Прорезь',q,(.007,.037-.005*i,.005),.44,A,wear,10)
                cord(k,'Steel','Кромка вентиляции',at(q,A,-.004,-.012,.002),at(q,A,-.004,.012,.002),.00092)
            if role in ('Breacher','RoadCaptain') or (role=='Cashier' and j==1):
                A=frame((j*.85,.12,.57))
                p=(j*.071,.065,.083)
                washer(k,'Iron','Коробка фильтра',p,A,.041,.036,tape)
                for delta,col in [(.013,'Rubber'),(.022,'Iron'),(.016,'Brass')]:
                    torus(k,col,'Обод фильтра',at(p,A,0,0,delta),A,.037,.003,19,5)
                washer(k,'Rubber','Вкладыш',at(p,A,0,0,.02),A,.033,.004,wear)
                for dx in [-2,-1,0,1,2]:
                    r=.024-.002*abs(dx)
                    cord(k,'Iron','Перемычка',at(p,A,-r,dx*.009,.023),at(p,A,r,dx*.009,.023),.0018,ez,spot,5)
        if role=='Bruiser':
            for j in (-1,1):
                p=(.061*j,.027,.082);A=frame((.7*j,0,1))
                block(k,'Mile','Нащёчник',p,(.047,.101,.033),.37,A,plateuv)
    else:
        def veil(u,v):
            t=loop(u);f=max(0,cos(t));r=.085+.010*v+.004*sin(14*v+sin(3*t))+.002*cos(21*v-5*t)
            return (r*sin(t),.029+.098*v+.031*v*f**3-.023*bell(t/.42)+.005*sin(t*5+v*4),.028+(r+.023*f)*cos(t)+.006*sin(v*24-2*t)*f)
        panelset(k,'Kerchief' if role in ('Lookout','Runner') else 'Dune','Лицевая косынка',veil,36,13,lambda u,v:(u,1-.73*v),'Leather',.0022,double=True)
    if not hood:
        # Rim rises over the goggles; the shell wraps the back of the head.
        def helmet(u,v):
            a=loop(u);front=clamp(cos(a))
            h=(1-v)*1.57
            x=(.103+.002*cos(a*7))*cos(h)**.89*sin(a)
            y=-.05-.098*sin(h)+.068*(1-front**.76)*v*v-.018*front**5*v
            z=.009+.128*cos(h)*cos(a)+.017*front**4*v**5
            return x,y,z
        shell={'Lookout':'Mile','Breacher':'Pine','Bruiser':'Iron','Cashier':'Iron','RoadCaptain':'Cinder'}[role]
        panelset(k,shell,'Шлем',helmet,38,15,lambda u,v:(u,1-v),'Rubber',.0043,[.22,.78],True)
        for i in range(12):
            a=(i+.5)/12
            p=helmet(a,.862);A=frame((sin(loop(a)),-.13,cos(loop(a))),ey)
            dome(k,'Steel' if i%3 else 'Brass','Заклёпка шлема',p,A,.0045,.0023,8,3)
        for s in [-1,1]:
            a=(s*.103,.003,.008)
            A=frame((s,0,0),ez);d=at(a,A,0,0,.017)
            washer(k,'Rubber','Защита слуха',a,A,.050,.028,tape,22)
            washer(k,'Iron','Радиогарнитура',d,A,.039,.016,tape,20)
            torus(k,'Steel','Контур',at(d,A,0,0,.009),A,.033,.002,22,5)
            dome(k,'Brass' if leader else 'Rubber','Контакт',at(d,A,0,0,.008),A,.016,.003,14,3)
            cord(k,'Iron','Скоба наушников',at(d,A,0,0,.011),(.096*s,-.083,.024),.0052,ez,tape)
            if leader:
                cord(k,'Rubber','Антенна',at(d,A,-.022,0,-.005),(.129*s,-.137,-.092),.0029,ex,tape)
        if role in ('Cashier','Breacher'):
            p=(0,-.091,.126);A=frame((0,-.07,1))
            block(k,'Iron','Кронштейн фары',(0,-.091,.115),(.056,.051,.031),.24,A,plateuv)
            washer(k,'Rubber','Налобный фонарь',p,A,.022,.051,tape)
            torus(k,'Steel','Отражатель',at(p,A,0,0,.027),A,.020,.0025,18,5)
            dome(k,'Smoke','Стекло фары',at(p,A,0,0,.026),A,.018,.0041,16,4,soft)
            dome(k,'Steel','Центр лампы',at(p,A,0,0,.030),A,.006,.0012,10,3)
        if role=='Cashier':
            for j in [-1,1]:
                def stroke(u,v):
                    a=.5+j*(.076+u*.031+.08*(1-v))
                    return add(helmet(a,.27+.72*v),(j*.001,-.0016,.0016))
                grid(k,'Mile','Полоса старой краски',4,12,stroke,lambda u,v:(.22+.18*u,.79-.41*v),double=True)
    else:
        # Separate lined cowl. The frame follows the head, the mantle follows the chest.
        color='Dune' if role!='Runner' else 'Pine'
        def cowl(u,v):
            a=loop(u)
            front=clamp(cos(a))
            f=front**1.28
            q=pi*.5*min(1,v*1.77)
            ripple=.0048*sin(9*a+v*4)+.0022*sin(17*a-v*8)
            w=(.113+.013*v+.023*v**3+ripple)*sin(q)
            x=w*sin(a);z=-.001+(.136+.025*v+ripple)*sin(q)*cos(a)+.019*f*v
            y=-.149+.131*(1-cos(q))+.207*cubic((v-.54)/.51)
            y-=f*(.238*v**2.6+.012)+.007*sin(a*6)*v*v
            return x,y,z
        panelset(k,color,'Капюшон',cowl,48,24,soft,color,.0045,[.24,.76],True)
        tube(k,'Leather','Край капюшона',lambda t:cowl(t,.963),.0028,45,5,ey,wear)
        rng=random.Random(535)
        for sign in (-1,1):
            for j in range(14):
                a=.5+sign*(.108+.302*rng.random())
                v=.965+.035*rng.random();p=cowl(a,v)
                length=.017+rng.random()*.082
                width=.002+rng.random()*.011
                def fringe(u,v):
                    return add(p,(sign*(.013*v+.004*sin(v*4)+width*(2*u-1)*(1-.73*v)),length*v,.009*v+.004*sin(4*v+u)))
                grid(k,color,'Бахрома',2,5,fringe,linen,double=True)
            if role=='Sentry':
                for j in range(3):
                    a=.5+sign*(.149+.043*j)
                    tube(k,'Kerchief','Перевязь',lambda t:cowl(a+.014*t,.34+.65*t),.003,11,5,ex,linen)
def top(role):
    k='Spine3';fit,color,*_=profiles[role];light=fit in ('Light','Medium')
    leader=role in ('Cashier','RoadCaptain')
    w=.162 if light else .186
    d=.155 if light else .167
    # Panelled jacket with allowance at the waist. Skull, collar and hood overlap on a neck joint.
    def jacket(u,v):
        a=loop(u);s=sin(a);c=cos(a)
        pad=sin(pi*v)**.65
        x=profile(v,[.56,.96,1.01,1,.995,.93,.84,.838,.857,.90,.876])
        radius=.0041*sin(21*v+1.45*sin(a*2+1))+.0029*sin(11*a-9*v)+.0018*cos(8*a+47*v)
        y=-.169+.506*v+.008*sin(5*a+4*v)+.063*abs(s)**3*(1-v)**5
        z=d*profile(v,[.596,.865,1.01,1.026,1,1,.97,.87,.827,.811,.764])
        return ((w*x+pad*radius)*power(s,.874),y,.014+(z+pad*radius)*power(c,.907)+.005*cubic(c))
    panelset(k,color if not leader else 'Duck','Куртка',jacket,40,28,soft,'Soot',.004,[.285,.718])
    for x in (.489,.511):tube(k,'Soot','Край молнии',lambda t:jacket(x,.134+.862*t),.0034,23,4)
    for j in range(19):
        p=jacket(.5,.28+.033*j)
        block(k,'Iron','Зубец молнии',p,(.013,.008,.005),.41,tex=wear,n=8)
    # Collar and jacket lining.
    ball('Neck','Rubber','Шея',(0,-.061,.009),(.078,.127,.079),n=16,h=10,tex=linen)
    ball(k,'Soot','Горловина',(0,-.15,.016),(.107,.062,.107),n=20,h=10,tex=linen)
    # Snug webbing along the front and an adjustable hem at the belt line.
    for i in (-1,1):
        for j in range(2):
            p=(i*(.129+.013*j),.203+.043*j,.110)
            A=frame((.66*i,.09,.89))
            block(k,'Duck','Утяжка',p,(.077,.024,.015),.35,A,tape,n=11)
    for s in [-1,1]:
        # Rear shoulder seam turns into a load-bearing backpack strap.
        def straps(u,v):
            t=pi*1.19*(v-.12);a=.113+.027*sin(t)+.043*(u-.5)
            return (s*a,-.168*sin(t)+.018*cos(t),.005+.147*cos(t)+.004*sin(u*pi))
        grid(k,'Leather','Лямка',5,19,straps,lambda u,v:(v,1-u),double=True)
        p=straps(.5,.14);A=frame((.51*s,0,1))
        gear.buckle(k,add(p,(0,0,.008)),A,.051)
    if role in ('Cashier','Sentry','Lookout','Marksman','Breacher'):
        p=(0,.045,-.195);A=frame((0,0,-1))
        block(k,'Soot','Рюкзак / спинка',p,(.296,.378,.129),.30,A,tape)
        block(k,color,'Сухарный мешок',at(p,A,0,-.021,.058),(.277,.311,.115),.31,A,soft)
        block(k,'Leather','Верхний клапан',at(p,A,0,-.136,.079),(.283,.103,.114),.32,A,tape)
        for s in (-1,1):
            pouch(k,'Карман ранца',at(p,A,.064*s,.063,.125),A,.109,.154,.072,color)
            block(k,'Leather','Стропа ранца',at(p,A,.067*s,-.116,.132),(.029,.132,.016),.20,A,tape,12)
            gear.buckle(k,at(p,A,.067*s,-.062,.145),A,.040)
        if role=='Lookout':
            cord(k,'Rubber','Антенна рации',(-.106,-.103,-.202),(-.163,-.506,-.245),.0032,ex,wear)
            block(k,'Iron','Рация',(-.106,-.102,-.208),(.082,.142,.083),.3,A,plateuv)
        if role in ('Marksman','Sentry'):
            p=(0,-.133,-.232)
            A=frame(ex,ey);washer(k,'Dune','Скатка',p,A,.063,.391,soft)
            for s in (-1,1):
                for i in (-1,1):
                    torus(k,'Leather','Ремень скатки',at(p,A,0,0,s*.126+i*.004),A,.062,.005,21,5)
    if role in ('Breacher','RoadCaptain'):
        for i in range(5):
            p=(-.142+i*.026,.069-.015*i,.178+i*.0042)
            A=frame((-.162,-1,.035))
            washer(k,'Kerchief','Патрон',p,A,.0118,.071,film,11)
            washer(k,'Brass','Донце патрона',at(p,A,0,0,.033),A,.0123,.012,spot,11)
            washer(k,'Soot','Петля патронташа',p,A,.0128,.027,tape,11)
    if role in ('Runner','Lookout','Marksman','Sentry'):
        # Two loose fabric tails meet the brass buckle rather than floating off the hips.
        for s in (-1,1):
            p=(.143*s,.258,.091)
            A=frame((s*.84,0,.48))
            block(k,'Soot','Крепление',(p[0],p[1],p[2]),(.071,.094,.027),.36,A,tape,12)
        def tag(u,v):
            x=.058+.065*u
            return x,.018+.071*v-.01*u,.182-.978*x*x+.003*sin(5*v)
        grid(k,'Badge','Грудная нашивка',8,6,tag,lambda u,v:(u,1-v),double=True)
    # Belts and hip pieces ride with the pelvis independently of the chest.
    k='Hips'
    low='Duck' if role in ('Cashier','Lookout','Bruiser','RoadCaptain') else color
    ball(k,low,'Пояс / основа',(0,-.020,.008),(.179,.142,.144),n=27,h=12,softness=.685,tex=linen)
    def belt(u,v):
        a=loop(u);return (.184*power(sin(a),.86),-.112+.069*v+.008*sin(a-.6),.01+.151*power(cos(a),.84))
    panelset(k,'Leather','Поясной ремень',belt,38,4,lambda u,v:(u,1-v),'Soot',.0038,double=True)
    gear.buckle(k,(.004,-.084,.162),frame(ez),.085)
    for j in (-1,1):
        p=(j*.121,-.056,.142);A=frame((j*.526,0,1))
        pouch(k,'Поясная сумка',p,A,.083,.119,.050,color)
        if j==-1 or leader:
            A=frame((j,0,.15),ez)
            pouch(k,'Подсумок',(.185*j,-.061,.019),A,.109,.14,.055,'Duck')
        else:
            A=frame((j,0,-.10),ez)
            p=(.191*j,-.033,.014)
            block(k,'Iron','Фляга',p,(.131,.162,.06),.58,A,film)
            washer(k,'Iron','Пробка фляги',add(p,(0,-.082,0)),frame((0,-1,0)),.023,.026)
            block(k,'Leather','Хлястик фляги',p,(.135,.044,.066),.34,A,tape)
    for j in range(8):
        a=.342+.04*j
        if abs(a-.5)<.035:continue
        p=belt(a,.498)
        dome(k,'Brass','Люверс',p,frame((sin(loop(a)),0,cos(loop(a)))),.004,.003,8,2)
    if leader or role=='Bruiser':
        def tail(u,v):return (-.098+.039*u+.012*v+.003*sin(6*v),-.057+.175*v,.176+.016*sin(4*v)+.002*cos(13*u))
        grid(k,'Leather','Хвост ремня',6,11,tail,lambda u,v:(.67+.312*v,u),double=True)
def arms(role):
    fit,color,*_=profiles[role]
    light=fit in ('Light','Medium')
    for j,name in [(1,'Left'),(-1,'Right')]:
        k=name+'Arm';r=.058 if light else .075
        def upper(u,v):
            a=loop(u);w=r*(.912+.079*sin(v*9)+.043*cos(v*33+2*sin(3*a)))
            return w*sin(a),.033+.275*v,w*cos(a)
        panelset(k,color,'Рукав / подкладка',upper,18,13,linen,None)
        k=name+'ForeArm';r=.054 if light else .064
        ball(k,'Duck','Локоть',(0,.013,0),(r,r*1.15,r),n=16,h=8,tex=film)
        def arm(u,v):
            a=loop(u)
            w=r*(1.09-.418*v+.143*sin(6*v)+.053*cos(v*28+1.1*sin(4*a))+.016*cos(8*a))
            return w*sin(a),-.013+.285*v+.004*sin(a*3+v*11),w*cos(a)
        panelset(k,color,'Засученный рукав',arm,20,16,soft,'Soot',.0033,[.74])
        for i,(c,v,sz) in enumerate([('Duck',.08,.084),('Soot',.76,.109),('Leather',.67,.055),('Leather',.9,.066)]):
            def wrapc(u,t):
                a=loop(u);d=v+sz*t
                width=r*(1.17-.421*d+.139*sin(6*d))+.002*i
                return width*sin(a),d*.269+.0035*sin(2*a+2*i),width*cos(a)
            panelset(k,c,'Обмотка',wrapc,17,3,lambda u,v:(u,1-v),None,double=True)
        if role in ('Cashier','Bruiser','Breacher','RoadCaptain') or j==1:
            detailplate(k,'Iron' if role!='Runner' else 'Leather','Наруч',(0,.147,r*.71),frame(ez),r*1.53,.148,.023,plateuv)
        if role=='Lookout' and j==1:
            p=(0,.191,.072)
            washer(k,'Iron','Часы',p,frame(ez),.03,.014,tape)
            torus(k,'Brass','Обод',add(p,(0,0,.008)),frame(ez),.028,.003)
            dome(k,'Smoke','Стекло',add(p,(0,0,.009)),frame(ez),.025,.003,14,4,soft)
def legs(role):
    fit,color,*_=profiles[role]
    light=fit in ('Light','Medium')
    textile='Duck' if role in ('Cashier','Runner','RoadCaptain','Breacher') else color
    for j,name in [(1,'Left'),(-1,'Right')]:
        k=name+'UpLeg';rw=.092 if light else .101
        def thigh(u,v):
            a=loop(u)
            rough=.0030*sin(v*39+1.5*cos(a*3+v*2))+.0021*sin(19*v+4*a)+.0019*cos(9*a+v*3)
            w=(rw*(1.058-.301*v+.065*sin(5*v))+.006*bell((v-.95)/.10)+rough)
            return (w*sin(a),-.042+.454*v+.004*cos(2*a+9*v),(w*(1.14-.061*v))*cos(a)+.004)
        panelset(k,textile,'Брюки / бедро',thigh,24,21,soft,'Duck',.003,[.5+.258*j])
        for v in [.27,.63]:
            def band(u,t):
                a=loop(u);q=thigh(u,v+.073*t)
                return add(q,(.006*sin(a),0,.006*cos(a)))
            panelset(k,'Soot','Стропа',band,21,3,tape,None,double=True)
        A=frame((.94*j,0,.46))
        pouch(k,'Грузовой карман',(j*rw*.912,.173,.051),A,.131,.166,.046,color)
        if role in ('Cashier','Bruiser','RoadCaptain') and j==-1:
            p=(-.063,.163,.115)
            block(k,'Leather','Ножны',p,(.041,.229,.042),.30,tex=tape)
            cord(k,'Soot','Рукоять',(-.063,.087,.119),(-.071,-.015,.126),.019)
            block(k,'Iron','Гарда',(-.063,.068,.123),(.067,.012,.019),.24,tex=plateuv)
        k=name+'Leg'
        ball(k,textile,'Колено',(0,.006,0),(.071,.092,.080),n=19,h=11,tex=linen)
        def shin(u,v):
            a=loop(u);f=sin(v*13+sin(3*a))*.206
            r=.068+.009*sin(6*v)-.011*v+.004*cos(10*v+a*2)+.0042*cos(43*v+f*6)+.002*cos(7*a+v*32)
            return r*sin(a),-.012+.424*v+.005*cos(a*4+v*6),-.007+r*cos(a)*1.061
        panelset(k,textile,'Брюки / голень',shin,23,22,soft,'Soot',.0026,[.5+.255*j])
        if j==-1 or not light or role=='Sentry':
            p=(0,.038,.071)
            block(k,'Soot','Наколенник',p,(.144,.183,.044),.55,tex=tape)
            m='Mile' if role in ('Cashier','Breacher') and j==-1 else 'Iron'
            detailplate(k,m,'Чашка',add(p,(0,0,.014)),frame(ez),.127,.141,.029,plateuv)
            if m=='Iron':
                for i in range(3):
                    y=.022+i*.017
                    tube(k,'Rubber','Насечка',lambda t:(.076*(t-.5),y,.116-.038*(t-.5)**2),.0032,7,4)
        def gaiter(u,v):
            a=loop(u);r=.059+.014*(1-v)+.002*cos(14*v)+.002*sin(4*a+9*v)
            return r*sin(a),.256+.21*v-.012*cos(a)*(1-v),r*cos(a)*1.13
        panelset(k,'Soot','Высокий ботинок',gaiter,22,12,soft,'Leather',.005,[.24,.76])
        for i in range(6):
            h=.283+.024*i
            for sign in [-1,1]:
                p1=(sign*.030,h,.072-.002*i)
                p2=(-sign*.030,h+.022,.070-.002*i)
                dome(k,'Brass','Крючок шнурка',p1,frame(ez),.005,.003,7,2)
                cord(k,'Duck','Шнуровка',p1,p2,.0035,ez,tape,5)
        k=name+'Foot'
        block(k,'Rubber','Подошва',(0,.068,.071),(.149,.033,.316),.46,tex=linen)
        block(k,'Soot','Ботинок',(0,.029,.068),(.144,.088,.299),.53,tex=film)
        ball(k,'Soot','Подъём',(0,-.002,.016),(.067,.072,.101),n=17,h=10,softness=.8,tex=linen)
        block(k,'Iron' if role in ('Cashier','Bruiser') else 'Soot','Носок ботинка',(0,.032,.171),(.142,.061,.102),.51,tex=film)
        for i in range(7):
            block(k,'Rubber','Протектор',(0,.084,-.058+i*.041),(.137,.014,.028),.26,tex=wear,n=9)
def body(role):
    start=len(pieces)
    top(role);arms(role);legs(role);headset(role)
    return pieces[start:]
bones=('LeftArm','RightArm','Spine3','Head','Neck','Hips','LeftForeArm','RightForeArm','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg','LeftFoot','RightFoot')
blue={'Iron':'Кованая сталь','Duck':'Брезент','Amber':'Янтарное стекло','Rubber':'Каучук','Smoke':'Дымчатое стекло'}
def write_rmc(path,roles=profiles,assemble=body):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('wb') as f:
        def pack(t,*a):f.write(struct.pack('<'+t,*a))
        def key(text):data=text.encode('ascii');pack('B',len(data));f.write(data)
        f.write(b'RMC1');pack('B',len(roles))
        for role in roles:
            data=defaultdict(list)
            pieces.clear()
            for p in assemble(role):
                data[bones.index(p.module),p.surface].append(p)
            key('rm'+role)
            assert 0<len(data)<=110
            pack('B',len(data))
            amount=0
            for (k,paint),parts in sorted(data.items()):
                pack('B',k);key(paint)
                vs=[];fs=[]
                for p in parts:
                    a=len(vs);vs.extend(p.verts)
                    fs.extend((i+a,j+a,b+a) for i,j,b in p.faces)
                assert 3<=len(vs)<65535 and 0<len(fs)<50000
                pack('HH',len(vs),len(fs));amount+=len(vs)
                for x,y,z,u,v in vs:
                    assert max(abs(x),abs(y),abs(z),abs(u),abs(v))<=1.0001
                    pack('5f',-x,-y,z,u,v)
                for tri in fs:pack('3H',*tri)
            print(role,len(data),'sections,',amount,'vertices')
    print(path.name,path.stat().st_size)
if __name__=='__main__':write_rmc(Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'build/2-RedMile/Gear/RoadCrew.rmc')
