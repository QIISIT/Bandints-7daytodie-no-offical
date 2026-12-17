"""A burnt roadside and a low winter sun. No sky textures or matte paintings."""
def sky_model():
    tree=world.node_tree;tree.nodes.clear();n=tree.nodes;l=tree.links.new
    def node(typ,x,y):
        v=n.new('ShaderNode'+typ);v.location=(x,y);return v
    def out(t,key=0):return t.outputs[key]
    def link(a,i,k=0):
        if isinstance(a,(tuple,int,float)):i.inputs[k].default_value=a
        else:l(a,i.inputs[k])
    def maths(op,a,d,x,y):
        k=node('Math',x,y);k.operation=op;link(a,k);link(d,k,1);return out(k)
    def vm(op,a,v,x,y):
        k=node('VectorMath',x,y);k.operation=op;link(a,k);link(v,k,1);return out(k,1 if op in ('DOT_PRODUCT','DISTANCE') else 0)
    def paint(v,palette,x,y):
        cr=node('ValToRGB',x,y);link(v,cr)
        ramp=cr.color_ramp;ramp.interpolation='EASE'
        for i,(w,co) in enumerate(palette):
            stop=ramp.elements[i] if i<2 else ramp.elements.new(w)
            stop.position=w;stop.color=rgb(co) if type(co)==str else co
        return out(cr)
    def mix(op,a,b,fac,x,y):
        sd=node('MixRGB',x,y);sd.blend_type=op;link(fac,sd);link(a,sd,1);link(b,sd,2);return out(sd)
    def back(color,power,x,y):
        sd=node('Background',x,y);link(color,sd);link(power,sd,1);return out(sd)
    v=out(node('NewGeometry',-1995,110),'Incoming')
    view=vm('MULTIPLY',v,(-1,-1,-1),-1770,80)
    up=vm('DOT_PRODUCT',view,(0,0,1),-1570,126)
    sky=paint(up,[(0,'fb623f'),(.102,'f58151'),(.227,'6e5563'),(.41,'283952'),(.86,'111d2c')],-999,344)
    spread=vm('MULTIPLY',view,(1.55,2.1,15.),-1554,-104)
    tx=node('TexNoise',-1257,-127);link(spread,tx);tx.inputs['Scale'].default_value=3.5;tx.inputs['Detail'].default_value=6;tx.inputs['Roughness'].default_value=.64;tx.inputs['Distortion'].default_value=.33
    fog=paint(out(tx),[(.37,'ffffff'),(.53,'f7e1da'),(.637,'8a898e'),(.73,'3c4755')],-994,-25)
    h=mix('MULTIPLY',sky,fog,1,-653,304)
    dist=vm('DISTANCE',view,tuple(V((.476,1,.28)).normalized()),-1557,-503)
    glare=paint(dist,[(0,(86,35,10,1)),(.035,(81,28,8,1)),(.036,(5.6,1.83,.36,1)),(.08,(2.95,.7,.09,1)),(.235,(.63,.14,.014,1)),(.799,(0,0,0,1))],-1085,-451)
    veil=mix('MULTIPLY',glare,fog,1,-535,-87)
    visible=back(mix('ADD',h,veil,1,-292,193),1.238,-64,227)
    lamp=back((.423,.562,.898,1),.209,-49,-34)
    light=node('LightPath',-450,-376);seen=maths('MAXIMUM',out(light,'Is Camera Ray'),out(light,'Is Glossy Ray'),-166,-316)
    blend=node('MixShader',212,189);link(seen,blend);link(lamp,blend,1);link(visible,blend,2)
    dest=node('OutputWorld',473,207);link(out(blend),dest)
def urban(c):
    collection0=collection('01   Дальние склоны',c)
    terrain=Factory(collection0,'Пустошь')
    for j,(r0,start,tint) in enumerate([(258,34,'a96146'),(184,22,'784139'),(130,15,'4d3032'),(87,8,'29222a'),(61,2.4,'1a1920')]):
        key='Горизонт '+str(j)
        s=glow(key,tint,.87)
        s.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.002,.003,.005,1)
        n=363;ph=R(0,7);peaks=[]
        for i in range(n):
            a=i*tau/n;r=r0+R(-1.4,1.4)
            k=start+start*.46*sin(9*a+ph)+start*.22*cos(16*a-ph)+.093*start*cos(59*a)+R(-.053,.062)*start
            if j<3:k*=1-.57*math.exp(-((a-1.247)/.365)**2)
            peaks.append(V((r*cos(a),r*sin(a),k)))
        vs=[];fs=[]
        for i,point in enumerate(peaks):
            x,y,z=point
            vs.extend([(x,y,-16),(x,y,z)])
            k=(i+1)%n
            fs.append((2*i,2*i+1,k*2+1,k*2))
        terrain.add(key,vs,fs)
    terrain.cube('Пепел',(0,0,-2.481),195,218,.614)
    terrain.cube('Шоссе',(0,-55.9,-2.211),8.477,98.52,.156)
    terrain.cube('Шоссе',(0,52.5,-2.211),8.477,90,.156)
    for i in [-1,1]:
        terrain.cube('Полоса',(3.84*i,-53,-2.131),.139,88,.008)
        for k in range(42):
            terrain.cube('Эмаль',(.139*i,-11.5-k*1.89,-2.13),.09,1.87,.0075)
    for i in range(448):
        x,y=R(-4.12,4.10),R(-42,-10.23)
        if abs(x)<.1:x+=.17
        terrain.stone('Шоссе',(x,y,-2.128),(R(.018,.089),R(.034,.386),.004),.67,.22,7,3,R(-.32,.39))
    terrain.finish()
    g=Factory(collection0,'Полоса отчуждения')
    for i in range(1208):
        x,y=R(-74,74),R(-78,81)
        if abs(x)<13 and abs(y)<16 or abs(x)<5:continue
        if abs(x)>17 or abs(y)>36:
            if i<460:snag(g,x,y,-2.22,R(3.77,12.8),2 if i%4 else 3)
            else:g.stone('Зола' if i%2 else 'Пепел',(x,y,-2.34),(R(.8,5.4),R(.74,4.5),R(.27,2.7)),.831,.16,7,4,R(-3,3))
        else:
            if i%3==1:snag(g,x,y,-2.18,R(2.11,7.33),3)
    for i in range(960):
        a=rand.choice((-1,1));x,y=R(4.16,20)*a,R(-36,14)
        if abs(x)<9.87 and abs(y)<9.87:continue
        if i<781:reeds(g,x,y,-2.172,R(.33,1.32),R(.51,1.46))
        else:g.stone('Пепел',(x,y,-2.21),(R(.078,.944),R(.16,.765),R(.12,.56)),.817,.18,8,5)
    for i in range(680):
        x,y=R(-5.51,5.53),R(-30,-11.5)
        if abs(x)<2.55 and i%3:continue
        sz=R(.013,.063)
        g.stone('Пепел' if i%3 else 'Обод',(x,y,-2.13),(sz*.9,sz,sz*R(.5,.89)),.72,.19,6,3,R(-3,3))
    g.finish()
    road=collection('02   Вдоль трассы',c)
    poles=Factory(road,'Связь')
    for ax,ys in [(-6.6,[-70,-48,-28,-11.4,13.35,37,59]),(7.83,[-75,-55,-33,-16.9,13.47,38,70])]:
        prev=None;width=1.01;wireN=3 if ax>0 else 4
        for j,y in enumerate(ys):
            p=V((ax,y,-2.18));top=p+V((R(-.93,.93),R(-.452,.42),R(8.47,10.8)))
            poles.rod('Стволы',p,top,.19,.129,12)
            poles.cube('Доска',top-Z*.417,2*width+.34,.146,.158)
            poles.cube('Никель',top-Z*.722,.348,.369,.06)
            for side in [-1,1]:
                poles.rod('Графит',top-Z*1.34,top-Z*.42+X*side*.87,.03)
                for q in (.609,.847,1.45):poles.cube('Оцинковка',top-Z*q,.325,.331,.099)
            for k in range(wireN):
                off=X*width*(2*k/(wireN-1)-1)
                poles.rod('Окисел',top+off-Z*.4,top+off-Z*.147,.054,.058,9)
                if prev is not None and (j!=4 or (ax>0 and k==0)):
                    curve=[]
                    depth=R(.876,2.166)
                    for i in range(23):
                        f=i/22;curve.append(prev.lerp(top,f)+off-Z*(.155+depth*4*f*(1-f)))
                    wire(road,'Провисание',curve,.016 if k%2 else .026,'Антрацит')
            if j in [2,3]:
                poles.cube('Панцирь',top+X*.432-Z*1.43,.513,.364,.882)
                poles.rod('Графит',top+X*.432-Z*1.04,top+X*.432-Z*.719,.066)
                curve=[top+X*.46-Z*1.63,top+X*.32-Z*2.27,top+X*.13-Z*2.33,top+X*.08-Z*1.55]
                wire(road,'Провод',curve,.036,'Обод')
            prev=top
    poles.finish(.003)
    for i in [-1,1]:
        for j in range(2):
            F=Factory(road,'Дорожный блок',(i*(3.15+.434*j),-12.88-8.2*j,-2.13),i*R(.125,.69))
            F.cube('Дюраль',(0,0,.202),2.43,.69,.383)
            F.cube('Руда',(0,0,.56),2.411,.33,.827)
            for k in range(7):
                F.cube('Стоп' if k%2 else 'Полоса',(-1.05+.35*k,0,.719),.34,.375,.484)
            for dx in [-.851,.851]:
                F.rod('Графит',(dx,0,.87),(dx,0,1.13),.06)
                F.rod('Фонарь',(dx,0,1.08),(dx,0,1.154),.048)
            F.finish(.008)
    for x,y,yaw in [(-3.58,-16.8,.138),(4.04,-16.2,-.234),(4.36,-24.3,.13)]:
        g=Factory(road,'Отбойник',(x,y,-2.143),yaw)
        for dy in [-1.85,0,1.85]:
            g.cube('Графит',(0,dy,.493),.147,.127,1)
            g.cube('Стоп',(0,dy,.851),.18,.147,.14)
        for dz in [.54,.761]:g.cube('Оцинковка',(0,0,dz),.133,5.2,.211)
        g.finish(.02)
    return road
