"""Original studio stand-ins for the held weapons. Render-only, arbitrary proportions."""
from people import *
def firearm(role):
    k='Prop';rifle=role in ('Marksman','Sentry');smg=role=='Lookout';ak=role=='Cashier';pump=role in ('RoadCaptain','Breacher')
    steel='Iron';stock='Soot' if smg or ak else 'Leather'
    L=.441 if smg else .784 if rifle else .653 if pump else .548
    # Local origin is the centre of the grip.
    def box(title,m,x,y,z,a,b,c,rad=.23,uv=plateuv):
        block(k,m,title,(x,y,z),(a,b,c),rad,tex=uv,n=12)
    def pipe(title,mat,a,b,y,r,z=0):
        washer(k,mat,title,((a+b)*.5,y,z),frame(ex,ey),r,b-a,spot,14)
    box('Рукоятка',stock,-.006,0,0,.046,.146,.039,.37,linen)
    box('Пятка','Rubber',-.006,.076,0,.050,.015,.044)
    box('Ствольная коробка',steel,.055,-.091,0,.263,.082,.061,.24)
    box('Затвор','Rubber',.058,-.112,.031,.153,.025,.007)
    box('Затвор',steel,.034,-.112,.036,.089,.017,.006)
    box('Верхняя планка','Iron',.034,-.137,0,.191,.014,.035)
    for i in range(13):
        box('Планка','Rubber',-.054+.014*i,-.148,0,.005,.008,.032)
    for i in range(3):
        dome(k,'Steel','Ось',(-.038+i*.075,-.077,.031),frame(ez),.005,.003,8,3)
    box('Ось предохранителя','Steel',-.022,-.082,.037,.048,.009,.009)
    box('Скоба','Iron',.043,-.014,0,.067,.008,.015)
    box('Скоба','Iron',.072,-.031,0,.009,.041,.015)
    tube(k,'Iron','Курок',lambda u:(.047-.015*sin(pi*u*.73),-.053+.033*u,0),.004,8,6)
    if not smg:
        box('Приклад',stock,-.177,-.078,0,.236,.056,.045,.31,tape)
        box('Затыльник',stock,-.275,-.053,0,.087,.111,.051,.31,film)
        box('Резина','Rubber',-.319,-.051,0,.027,.139,.056,.29,wear)
        if not ak:
            for i in range(4):
                box('Обмотка цевья','Dune',-.269+i*.016,-.058,0,.016,.119,.058,.29,linen)
        else:
            box('Плечевой упор','Rubber',-.211,-.044,0,.157,.023,.047)
            pipe('Труба приклада','Iron',-.291,-.062,-.103,.021)
    else:
        for y in (-.093,-.047):pipe('Складной приклад','Iron',-.196,-.053,y,.011)
        box('Плечевой упор','Rubber',-.191,-.059,0,.023,.119,.049)
    pipe('Ствол','Iron',.161,L,-.112,.016)
    pipe('Дульный срез','Rubber',L-.071,L+.014,-.112,.022)
    pipe('Кромка','Iron',L+.011,L+.016,-.112,.023)
    pipe('Срез','Rubber',L+.016,L+.017,-.112,.014)
    if ak or smg:
        extension=.347 if smg else .422
        box('Кожух','Iron',(.156+extension)*.5,-.103,0,extension-.156,.077,.065,.38)
        for i in range(9 if ak else 6):
            x=.184+i*.027
            for z in (-.032,.032):
                for y in (-.123,-.096):box('Перфорация','Rubber',x,y,z,.016,.013,.009,.43,wear)
            box('Ребро','Iron',x,-.143,0,.016,.015,.045)
        def mag(u,v):
            a=loop(u)
            return (.111+.041*power(sin(a),.29)+.055*v*v,-.056+.19*v,.023*power(cos(a),.28))
        panelset(k,'Iron','Магазин',mag,16,11,plateuv,'Rubber',.004,[.387,.451,.511,.58])
        for i in range(3):
            box('Изолента','Dune',.122+.003*i,.026+.016*i,0,.088,.017,.055,.28,linen)
        box('Пятка магазина','Rubber',.165,.134,0,.088,.019,.049)
    else:
        pipe('Подствольная трубка','Iron',.147,L-.078,-.076,.017)
        box('Цевьё',stock,.324,-.081,0,.309 if rifle else .225,.071,.067,.47,tape)
        if pump:
            for j in range(12):
                box('Насечка','Soot',.237+j*.016,-.078,0,.005,.058,.071,.38,wear)
            for i in range(4):
                q=(.008+.028*i,-.085,.045)
                washer(k,'Kerchief','Патрон',q,frame(ey),.013,.064,soft,11)
                washer(k,'Brass','Донце',add(q,(0,.033,0)),frame(ey),.013,.013,spot,11)
        else:
            torus(k,'Iron','Скоба рычага',(-.012,.003,0),frame(ez),.069,.006,24,6,dy=.34)
    if rifle:
        for x in [.018,.135]:
            box('Кронштейн','Iron',x,-.162,0,.029,.057,.041)
            torus(k,'Steel','Кольцо',(x,-.185,0),frame(ex,ey),.027,.004,19,5)
        pipe('Оптический прицел','Iron',-.101,.23,-.185,.025)
        pipe('Окуляр','Rubber',-.122,-.044,-.185,.031)
        pipe('Бленда','Iron',.19,.265,-.185,.042)
        dome(k,'Amber','Линза',(.267,-.185,0),frame(ex,ey),.034,.008,16,4,soft)
        pipe('Корректор','Rubber',.05,.098,-.185,.032)
        washer(k,'Iron','Маховик',(.073,-.18,.031),frame(ez),.016,.023,tape)
    if ak or smg or role=='RoadCaptain':
        box('Крепление коллиматора','Rubber',.058,-.158,0,.087,.017,.05)
        pipe('Коллиматор','Iron',.026,.093,-.191,.035)
        dome(k,'Amber','Стекло',(.094,-.191,0),frame(ex,ey),.030,.004,16,4,soft)
        washer(k,'Iron','Маховик',(.066,-.19,.034),frame(ez),.012,.024,tape)
    box('Мушка','Iron',L-.096,-.133,0,.018,.056,.011)
def melee(role):
    k='Prop'
    if role=='Runner':
        washer(k,'Soot','Рукоять',(0,0,0),frame(ey),.023,.203,film)
        for i in range(9):
            torus(k,'Leather','Намотка',(0,-.088+.021*i,0),frame(ey),.021,.005,12,4)
        block(k,'Iron','Гарда',(0,.107,0),(.113,.022,.044),.28,tex=plateuv)
        def blade(u,v):
            w=.059+.037*v
            return ((u-.5)*w*(1-.994*cubic((v-.772)/.228))+.079*v**3,.107+.467*v,.0045*(1-u**4))
        panelset(k,'Iron','Клинок',blade,8,15,plateuv,'Steel',.0018,[0,1],True)
        grid(k,'Steel','Заточка',3,15,lambda u,v:add(blade(.877+.123*u,v),(0,0,.0006)),film,double=True)
        for i in range(3):dome(k,'Brass','Заклёпка',blade(.233,.039+.033*i),frame(ez),.0035,.002,8,2)
    else:
        washer(k,'Leather','Рукоять',(0,-.152,0),frame(ey),.023,.603,film)
        for i in range(8):
            torus(k,'Rubber','Намотка',(0,-.065+.021*i,0),frame(ey),.023,.003,12,4)
        washer(k,'Iron','Ударная часть',(0,-.446,0),frame(ey),.060,.319,plateuv)
        for j in range(4):
            h=-.576+.082*j
            torus(k,'Mile' if j==2 else 'Steel','Обруч',(0,h,0),frame(ey),.057,.0085,18,5)
            for i in range(6):
                a=(i+.5*(j%2))*tau/6
                d=cos(a),0,sin(a)
                dome(k,'Steel','Шип',(.059*cos(a),h,.059*sin(a)),frame(d,ey),.015,.047,8,3)
def glove(which,blade=False,idle=False):
    k='Prop'
    s=1 if which=='Right' else -1
    block(k,'Soot','Ладонь',(0,0,.026),(.077,.098,.046),.65,tex=film)
    block(k,'Iron','Защита костяшек',(0,0,.047),(.046,.063,.015),.62,tex=plateuv)
    for n in range(4):
        y=(n-1.5)*.023
        def finger(t):
            a=t*2.68
            return ((.026+.013*sin(a)+.004*cos(n))*s*cos(a*.891),y+.004*sin(3*t+n),.006+.031*cos(a*1.52))
        # Three articulated glove segments, creases, a fingertip and a raised back pad.
        pts=[(.012*s,y,.031),(.041*s,y,.016),(.037*s,y,-.013),(.008*s,y,-.034),(-.013*s,y,-.029)]
        if n==0 and not blade and s==1:pts=[(.018,y,.03),(.042,y,.018),(.057,y,.008),(.052,y,-.012),(.041,y,-.019)]
        for i in range(4):
            a,b=pts[i:i+2]
            cord(k,'Soot' if n!=0 or i<2 else 'Leather','Фаланга',a,b,.0113,ey,tape,7)
            ball(k,'Soot','Сустав',b,(.0115,.0114,.0115),n=8,h=5,tex=wear)
        block(k,'Rubber','Накладка',(.027*s,y,.051),(.035,.018,.020),.59,tex=wear,n=9)
    tube(k,'Leather','Большой палец',lambda t:(s*(-.031+.059*t),-.036-.02*sin(t*pi),.022-.046*t),.0142,9,7,ey,tape)
    ball(k,'Soot','Фаланга',(s*.027,-.036,-.024),(.015,.014,.014),n=8,h=6,tex=tape)
