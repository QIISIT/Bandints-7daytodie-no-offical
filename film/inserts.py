"""The letter crosses a threshold. Its markings tie the two cuts together."""
if 'operator' not in globals():
    load_module('performers')
load_module('letter')
papers()

def threshold():
    c=collection('04    /    ПОД ДВЕРЬЮ')
    p=script(c,None,'Порог',hatch)
    floor=Bench(c,'Тёмная часть коридора',parent=p)
    floor.cube('Матовая сталь',(0,0,-.030),2,2,.051)
    for j in range(-6,7):
        floor.cube('Шпон',(.144*j,0,-.0039),.1423,2,.0076)
        for side in (-1,1):
            for y in (-.327,.127):
                floor.screw(.144*j+.054*side,y,-.0008,.0026)
    floor.finish(.0004)
    threshold=Bench(c,'Нижний замок',parent=p)
    threshold.cube('Зелёная эмаль',(0,.02,.614),2.11,.058,1.066)
    threshold.cube('Шнур',(0,-.007,.088),2.02,.037,.025)
    threshold.cube('Матовая сталь',(0,-.026,.112),2.08,.017,.061)
    for i in range(-7,8):
        x=.113*i
        threshold.cube('Окисел',(x,-.012,.43),.056,.011,.561)
        threshold.rod('Никель',(x,-.034,.119),(x,-.039,.119),.008,n=8)
        threshold.cube('Горчица',(x,-.036,.095),.055,.001,.013)
        threshold.rod('Шнур',(x,-.039,.119),(x,-.040,.119),.003,n=8)
    for side in (-1,1):
        threshold.cube('Дюраль',(.306*side,0,.321),.049,.154,.633)
        threshold.cube('Шнур',(.306*side,-.012,.026),.075,.169,.052)
    threshold.finish(.0013)
    for k in (-1,1):
        cur=script(c,p,'Пружина',(.183*k,-.018,-.001),(pi*.5,0,0))
        f=Bench(c,'Распорки',parent=cur)
        f.cube('Матовая сталь',(0,.064,0),.03,.127,.062)
        f.screw(0,.071,.033,.0052)
        f.screw(0,.021,.033,.0052)
        f.finish(.0004)
    dirt=Bench(c,'Щепки',parent=p)
    for j in range(487):
        x=R(-.428,.421);y=R(-.471,.092)
        if abs(x)<.126 and abs(y)<.243:continue
        z=R(.0002,.0019)
        dirt.stone(rand.choice(['Пепел','Руда','Свинец','Антрацит']),(x,y,z*.19),(z,.721*z,.38*z),.641,.241,6,4,R(-pi,pi))
    dirt.finish()
    hand=script(c,p,'Рука Рады',(0,.116,.038))
    tip=glove(c,hand,1,'flat',True)
    sleeve=Bench(c,'Рукав',parent=hand)
    sleeve.rod('Спецодежда',(0,.018,0),(0,.364,.104),.042,.075,24)
    sleeve.rod('Горчица',(0,.082,.013),(0,.121,.028),.057,.061,24)
    sleeve.finish()
    envelope=dispatch(c,p)
    for f in range(478,544):
        u=ease(485,516,f)
        slide=ease(504,525,f)
        release=ease(510,528,f)
        y=.126-.194*u-.082*slide
        x=.006+.014*sin(u*pi)-.012*u
        angle=-.093+.154*u+.045*slide
        pose(envelope,(x,y,.00045+.00038*bell((f-506)/4)),(.003*bell((f-511)/4),.002,angle),f)
        m=rot(-.116+.034*u)@tilt(.135)
        contact=V((x+.029,y+.032+.392*release,.0141+.021*release))
        pose(hand,contact-m@tip,m,f)
    light(c,p,'Коридор',(-.188,-.241,.226),(0,-.088,0),1.2,.331,.11,(.316,.608,1))
    light(c,p,'Щель',(.181,.148,.086),(0,-.09,0),2.63,.239,.047,(1,.429,.116))
    light(c,p,'Рабочий свет',(-.409,.23,.315),(0,.052,0),4.38,.238,.197,(.12,.706,.976))
    lamp=spot(c,p,'Фонарик',(.335,-.313,.341),(.115,-.142,0),.86,.786,(1,.62,.311))
    for f in range(478,544,3):
        aim(lamp,(mix(.337,-.133,ease(494,544,f)),-.149,0))
        kv(lamp,'rotation_euler',f)

def receiver(c,p):
    root=script(c,p,'Приёмник игрока',(-.151,.031,.0026),(0,0,.181))
    f=Bench(c,'Приёмник',parent=root)
    f.cube('Бакелит',(0,0,.012),.086,.155,.024)
    f.cube('Зелёная эмаль',(0,0,.023),.082,.15,.012)
    f.cube('Матовая сталь',(0,.033,.03),.078,.053,.006)
    f.cube('Уголь',(0,.033,.033),.074,.049,.004)
    for j in range(11):
        f.slot('Уголь',-.004,-.004-.005*j,.029,.061,.003,.001)
    for j in (-1,1):
        f.screw(.031*j,.064,.029,.0021)
        f.screw(.032*j,-.066,.029,.0021)
    for j in range(24):
        x=-.028+j*.0024
        f.cube('Люминофор',(x,.017,.035),.001,.004 if j%3 else .007,.001)
    f.cube('Стрелка',(.006,.017,.036),.0015,.008,.0006)
    f.disk('Светодиод',.027,.046,.035,.0025,.002)
    f.rod('Хром',(-.026,.066,.019),(-.026,.229,.019),.0035,n=16)
    f.rod('Шнур',(-.026,.067,.019),(-.026,.09,.019),.0052,n=16)
    f.rod('Бакелит',(.024,.069,.021),(.024,.086,.021),.009,n=16)
    f.disk('Бакелит',.018,-.045,.031,.016,.013)
    f.disk('Хром',.018,-.045,.043,.013,.002)
    f.cube('Разметка',(.019,-.045,.045),.002,.022,.001,.42)
    f.finish(.00048)
    label(c,root,'88,7',(0,.035,.036),.049,'Радиолампа',.013,'mono')
    label(c,root,'ПЕРЕХВАТ',(-.007,-.064,.03),.035,'Трафарет',.0051,'title',spc=1.08)
    lamp=bulb(c,'Повторный сигнал',(.029,.049,.043),(1,.14,.02),.081,.008,root)
    active([(535,0),(543,.055),(548,.016),(555,.067),(567,.005),(571,.049),(579,.037),(596,.073),(601,0),(612,.026),(635,.043),(638,0)],lamp)
    tube(c,root,'Ремешок',[(-.039,-.017,.012),(-.072,-.041,.006),(-.066,-.127,.005),(-.002,-.138,.003),(.012,-.068,.006)],'Шнур',.0028)

def shelter_desk():
    c=collection('05    /    ПИСЬМО')
    p=script(c,None,'Стол выжившего',shelter)
    table=Bench(c,'Старая доска',parent=p)
    for i in range(-6,7):
        table.cube('Шпон',(0,i*.072,-.0094),1.62,.0708,.0183)
        for x in (-.213,.164):
            table.disk('Бакелит',x,i*.072+.023,-.0024,.004,.0023,18)
    table.finish(.0005)
    air=Bench(c,'Пыль',parent=p)
    for j in range(470):
        x=R(-.23,.23);y=R(-.132,.136)
        if abs(x)<.108 and abs(y)<.068:continue
        r=R(.000094,.00087)
        air.stone(rand.choice(['Пепел','Руда','Шнур','Фанера']),(x,y,.00018),(r,r*.48,r*.38),.63,.24,5,4,R(-pi,pi))
    air.finish()
    receiver(c,p)
    # The flap still carries the same diagonal strip as the previous shot.
    envelope=dispatch(c,p)
    envelope.location=(.038,.017,.00024);envelope.rotation_euler=(0,0,.329)
    letter(c,p)
    brass=Bench(c,'Гильзы',parent=p)
    for j in range(4):
        center=V((.141+j*.017,-.039-.016*sin(j),.0068))
        axis=V((.428+.069*j,.915,0)).normalized()
        brass.rod('Патина',center-axis*.019,center+axis*.021,.0057,.0054,24)
        brass.rod('Золото',center-axis*.022,center-axis*.019,.006,.006,24)
        brass.rod('Уголь',center+axis*.021,center+axis*.0213,.0049,n=19)
        brass.rod('Хром',center-axis*.022,center-axis*.0222,.0028,n=19)
    brass.finish(.00027)
    pencil=script(c,p,'Карандаш',(.021,-.088,.0044),(0,0,-.083))
    f=Bench(c,'Почтовый карандаш',parent=pencil)
    f.rod('Кровавая эмаль',(-.049,0,0),(.053,0,0),.0046,n=6)
    f.rod('Фанера',(-.061,0,0),(-.049,0,0),.0013,.0046,6)
    f.rod('Графит',(-.064,0,0),(-.061,0,0),.00051,.0013,6)
    f.rod('Золото',(.05,0,0),(.061,0,0),.0047,n=16)
    f.rod('Разметка',(.061,0,0),(.067,0,0),.0046,n=16)
    f.finish(.00025)
    lamp=light(c,p,'Керосинка',(.204,-.062,.218),(0,0,0),.98,.123,.084,(1,.681,.346))
    for f in range(537,656,4):
        lamp.data.energy=.936+.053*sin(f*.271)+.034*sin(f*.793)
        kv(lamp.data,'energy',f)
    light(c,p,'Сталь',(-.178,-.23,.222),(0,0,0),.66,.19,.14,(.419,.659,1))
    light(c,p,'Рим',(-.165,.19,.105),(-.12,.026,.025),.35,.107,.084,(.121,.559,1))
    beam=spot(c,p,'Ручной фонарь',(.257,.116,.384),(0,0,0),1.51,.663,(1,.863,.609),.029)
    for f in range(536,657,2):
        t=ease(529,566,f)
        q=ease(560,655,f)
        aim(beam,(.27-.197*t-.154*q,.037-.043*q,.008))
        kv(beam,'rotation_euler',f)

threshold()
shelter_desk()
load_module('title')
