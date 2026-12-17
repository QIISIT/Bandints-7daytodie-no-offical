"""Mechanical tape deck. The two transport spindles share one tape length
curve. The push button, relay, lights, VU meter and score use the same cues.
"""
deck_at=V((.079,-.554,1.262))

def transport(f):
    # 166 frames of tape first run forward, then rewind in a second.
    record=min(166,max(0,f-140))
    backwards=ease(429,456,f)
    return (record*(1-backwards)+max(0,f-458))*.0086

def spool(c,root,side):
    x=side*.142
    bore=.069 if side>0 else .093
    center=script(c,root,'Приёмная катушка' if side>0 else 'Подающая катушка',(x,.083,.017))
    f=Bench(c,'Щёки катушки',parent=center)
    f.disk('Бакелит',0,0,0,.111,.003,96)
    f.disk('Смола',0,0,.003,bore,.014,96)
    for j in range(11):
        f.rim('Кожа' if j%3 else 'Смола',0,0,.017,bore-.0021-j*.002,.00078,.00071,80)
    f.rim('Матовая сталь',0,0,.002,.111,.003,.0026,88)
    f.disk('Хром',0,0,.018,.045,.005,66)
    f.rim('Хром',0,0,.018,.113,.017,.005,96)
    f.rim('Золото',0,0,.0231,.111,.0011,.0004,96)
    f.rim('Матовая сталь',0,0,.0231,.099,.00075,.0004,96)
    for j in range(6):
        phi=j*tau/6
        # Shallow curved cut-outs and wide webs on the stamped front flange.
        pts=[];faces=[]
        for k in range(13):
            v=k/12
            r=.041+.056*v
            a=phi+.086*sin(v*pi)+.136*v
            w=.127+.145*(2*v-1)**6
            for angle,z in [(a-w,.0182),(a+w,.0182),(a+w,.0229),(a-w,.0229)]:
                pts.append((r*cos(angle),r*sin(angle),z))
            if k:
                q=4*(k-1)
                for h in range(4):
                    t=(h+1)%4
                    faces.append((q+h,q+t,q+t+4,q+h+4))
        faces.extend([(3,2,1,0),(48,49,50,51)])
        f.add('Хром',pts,faces)
        f.screw(.036*cos(phi),.036*sin(phi),.023,.0025)
        for r in (.081,.086,.091):
            f.rim('Матовая сталь',0,0,.02296,r,.001,.0003,8,(phi+.126,phi+.292))
    f.rim('Кровавая эмаль',0,0,.0238,.111,.012,.0007,14,(.139,.487))
    f.disk('Свинец',0,0,.023,.032,.004,48)
    f.disk('Бакелит',0,0,.026,.028,.011,48)
    f.disk('Золото',0,0,.034,.018,.006,36)
    f.disk('Матовая сталь',0,0,.041,.011,.003,24)
    f.rod('Хром',(-.013,0,.044),(.013,0,.044),.0027,n=12)
    f.finish(.0002)
    for f in range(252,486):
        center.rotation_euler.z=side*.484+transport(f)/bore
        kv(center,'rotation_euler',f)

def meter(c,root):
    x=-.154
    panel=script(c,root,'Индикатор уровня',(x,-.142,.011))
    f=Bench(c,'Шкала уровня',parent=panel)
    f.cube('Хром',(0,0,.001),.201,.103,.011)
    f.cube('Бакелит',(0,0,.007),.194,.097,.015)
    f.cube('Радиолампа',(0,0,.016),.181,.081,.0034)
    for i in range(31):
        a=.962-i*.0633
        r=.093
        h=.0091 if i%5==0 else .0043
        f.cube('Кровавая эмаль' if i>22 else 'Уголь',(-r*sin(a),r*cos(a)-.071,.0184),.0017,h,.001,a)
    for i in range(35):
        a=.965-i*.056
        f.cube('Кровавая эмаль' if i>25 else 'Бакелит',(-.0874*sin(a),.0874*cos(a)-.071,.0184),.0053,.0012,.0008,a)
    f.cube('Уголь',(0,-.038,.023),.092,.015,.011)
    f.finish(.00046)
    label(c,panel,'−20   −12   −6    0   +3',(0,-.015,.019),.123,'Уголь',.0057,'mono')
    label(c,panel,'дБ',(.072,.024,.019),.014,'Кровавая эмаль',.008,'title')
    needle=script(c,panel,'Стрелка',(0,-.046,.021))
    g=Bench(c,'Игла',parent=needle)
    g.cube('Кровавая эмаль',(0,.034,0),.0022,.079,.001)
    g.cube('Уголь',(0,.047,.0007),.0011,.052,.0006)
    g.finish()
    for i in range(254,481):
        a=(.538+.311*sin(i*.596)+.178*cos(i*1.15))*(1-ease(283,299,i))
        a+=(.513+.335*sin(i*.794))*ease(459,466,i)
        needle.rotation_euler.z=.931-1.601*a
        kv(needle,'rotation_euler',i)

def tape_deck(c,parent):
    root=script(c,parent,'Скрытый регистратор   /   №7',deck_at,(pi/2,0,pi))
    casing=Bench(c,'Шасси',parent=root)
    casing.cube('Графит',(0,0,-.092),.657,.458,.186)
    casing.cube('Зелёная эмаль',(0,0,-.009),.633,.443,.021)
    for side in (-1,1):
        casing.cube('Шпон',(side*.326,0,-.086),.032,.451,.225)
        casing.cube('Хром',(side*.307,0,-.032),.006,.445,.079)
        casing.cube('Бакелит',(side*.253,-.231,-.082),.086,.032,.144)
        casing.cube('Матовая сталь',(0,side*.224,-.088),.659,.017,.202)
        for x in [-.296,0,.296]:casing.screw(x,.206*side,.002,.0046)
        for i in range(14):
            casing.slot('Уголь',side*.281,-.036+.015*i,.001,.033,.008,.003)
    for j in range(23):
        casing.cube('Шнур',(-.261+.024*j,.119,-.186),.009,.097,.009)
    for j in range(22):
        casing.cube('Матовая сталь',(.135-j*.014,.235,-.08),.0075,.012,.124)
    # Ventilated rear panel visible in the reverse angle.
    for x in [-.281,.281]:
        for y in [-.18,.18]:
            casing.disk('Окисел',x,y,-.197,.011,.013)
    casing.cube('Дюраль',(.176,.058,-.191),.143,.063,.015)
    for j in range(7):
        casing.cube('Матовая сталь',(.176,.034+j*.007,-.2),.116,.004,.004)
    for j in range(3):
        x=.171+.046*j
        casing.disk('Свинец',x,-.044,-.21,.017,.027)
        tube(c,root,'Питание',[(x,-.044,-.206),(x,-.048,-.274),(x+.053,-.158,-.321),(x+.205,-.22,-.318)],'Шнур',.009)
    casing.finish(.00165)
    for side in (-1,1):
        spool(c,root,side)
        pillar=Bench(c,'Ролики',parent=root)
        for x,y,r in [(.208,-.049,.014),(.148,-.066,.012),(.104,-.051,.016),(.079,-.079,.006)]:
            pillar.disk('Шнур',x*side,y,.006,r,.037)
            pillar.disk('Хром',x*side,y,.043,r,.004)
            pillar.screw(x*side,y,.047,.0026)
        pillar.finish(.00051)
    # Oxide-coated strip wraps the rollers and passes over the heads.
    pts=[(-.232,.081),(-.224,-.051),(-.218,-.06),(-.155,-.077),(-.144,-.079),
         (-.111,-.068),(-.085,-.068),(-.079,-.071),(.079,-.071),(.085,-.068),
         (.111,-.068),(.144,-.079),(.155,-.077),(.218,-.06),(.224,-.051),(.209,.091)]
    ribbon=Bench(c,'Плёнка',parent=root)
    for p1,p2 in zip(pts,pts[1:]):
        ribbon.add('Смола',[(*p1,.021),(*p2,.021),(*p2,.035),(*p1,.035)],[(0,1,2,3)])
        ribbon.rod('Патина',(*p1,.035),(*p2,.035),.00058,n=6)
    ribbon.cube('Бакелит',(0,-.029,.028),.159,.076,.044)
    ribbon.cube('Матовая сталь',(0,-.033,.052),.156,.072,.009)
    ribbon.cube('Хром',(0,-.062,.057),.156,.006,.0016)
    for x in [-.068,.068]:ribbon.screw(x,-.027,.057,.0038)
    ribbon.finish(.00057)
    label(c,root,'РЕГИСТРАТОР',(0,-.022,.057),.113,'Трафарет',.019,'title',spc=1.091)
    label(c,root,'ЧАСТОТА  88,7',(0,-.046,.057),.093,'Радиолампа',.0085)
    meter(c,root)
    bank=Bench(c,'Управление',parent=root)
    bank.cube('Матовая сталь',(.111,-.146,.006),.333,.119,.014)
    for side in (-1,1):
        for x in [-.043,.263]:bank.screw(x,-.146+side*.048,.014)
    buttons=[]
    for j,(title,x,key,col) in enumerate([('ЗАПИСЬ',.041,'Пишем','ff450f'),('ПОВТОР',.183,'Читаем','ffc44b')]):
        m=glow(key,col,0)
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.036,.026,.019,1)
        bank.cube('Уголь',(x,-.12,.019),.131,.042,.013)
        bank.cube('Хром',(x,-.121,.026),.128,.036,.003)
        bank.cube('Бакелит',(x,-.121,.028),.125,.032,.003)
        label(c,root,title,(x,-.121,.031),.106,key,.021,'title',spc=1.106)
        bank.cube('Шнур',(x,-.173,.013),.129,.052,.015)
        switch=script(c,root,title,(x,-.172,.023))
        f=Bench(c,title,parent=switch)
        f.cube('Хром',(0,0,0),.119,.047,.018)
        f.cube('Кровавая эмаль' if j==0 else 'Молочная эмаль',(0,0,.009),.115,.042,.013)
        f.slot(key,0,-.014,.015,.097,.002,.0016)
        for i in range(4):
            f.cube('Патина' if j==0 else 'Свинец',(0,-.007+.005*i,.016),.081,.0013,.0018)
        f.finish(.00069)
        buttons.append(switch)
    bank.finish(.00054)
    def press(f):return ease(421,427,f)-.069*bell((f-429)/1.38)
    for f in range(254,483):
        move(buttons[0],(.041,-.172,.021+.016*ease(424,428,f)),f)
        move(buttons[1],(.183,-.172,.037-.016*press(f)),f)
    emit('Пишем',[(1,3.9),(423,3.9),(426,0),(541,0)])
    emit('Читаем',[(1,0),(426,0),(428,6.5),(431,2.4),(434,3.47),(541,3.47)])
    red=bulb(c,'Лампа записи',(.042,-.131,.064),(1,.088,.012),.15,.036,root)
    gold=bulb(c,'Лампа повтора',(.183,-.136,.071),(1,.499,.11),0,.036,root)
    active([(1,.16),(424,.16),(427,0)],red)
    active([(1,0),(426,0),(428,.301),(433,.157)],gold)
    return lambda f:deck_at+V((-.183,.053-.016*press(f),-.172))

def control_lights(c,p):
    light(c,p,'За стеклом',(-.596,.615,1.72),(0,-.092,1.451),39,.589,.948,(1,.077,.019))
    light(c,p,'За стеклом',(.616,.743,1.891),(0,-.103,1.523),37,.64,.973,(.093,.471,.996))
    light(c,p,'Контур маски',(-.151,-.832,2.096),(0,-.073,1.53),7.86,.555,.241,(.312,.701,.784))
    light(c,p,'Отражение прибора',(.289,-.408,1.509),(0,-.058,1.643),1.15,.24,.077,(1,.318,.094))
    lamp=light(c,p,'Лицо Кассира',(-.42,-.711,1.741),(-.056,-.126,1.618),0,.239,.093,(1,.357,.093))
    active([(305,0),(312,.45),(319,9),(328,6.5),(365,6.5),(377,2)],lamp)
    light(c,p,'Освещение прибора',(.357,-.141,1.678),(.024,-.576,1.231),10,.29,.348,(1,.695,.369))
    light(c,p,'Освещение прибора',(-.633,-.318,1.534),(.083,-.574,1.317),13,.188,.478,(.148,.586,1.))
    light(c,p,'Контур катушек',(.03,-.632,1.719),(0,-.521,1.347),3,.427,.094,(.958,.523,.236))

    for o in c.objects:
        if o.type!='LIGHT':continue
        if o.name.startswith(('Освещение прибора','Лицо Кассира','Контур катушек','Отражение прибора','Контур маски')):
            if not o.name.startswith('Лицо Кассира'):
                w=o.data.energy
                active([(283,w),(297,.11*w),(309,.055*w),(318,w*.81),(375,w)],o)
    light(c,p,'Отблеск на панели',(-.447,-1.104,1.331),(-.067,-.742,1.332),1.63,.087,.29,(.24,.619,1.))
ctrl=collection('03    /    КОНТРОЛЬ')
scene_C=script(ctrl,None,'Скрытая студия',control)
room(ctrl,scene_C,True)
control_lights(ctrl,scene_C)
contact_C=tape_deck(ctrl,scene_C)
cashier(ctrl,control,contact_C)
