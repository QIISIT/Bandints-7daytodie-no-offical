"""Set dressing. Read coordinates from the same RMF files as the running server.
One Blender unit is one block. The top of the boardwalk is Z=0."""
def print_surface(c,key,title,pos,size=(1,1),row=0,parent=None,salt=0):
    width,height=size;vs=[];uv=[];fs=[]
    isflag=key=='Badge';nx=25 if isflag else 10;ny=24 if isflag else 5
    for i in range(ny+1):
        v=i/ny
        for j in range(nx+1):
            u=j/nx;idx=len(vs)
            if isflag:
                sag=.04*sin(pi*u);d=.063*sin(18*u+1.8*v+salt)+.016*cos(37*u-4*v)
                y=-.12*v*v+d*(.38+.62*v)
                h=-height*v-sag-.047*v*v*sin(13*u)
                uv.append((u,1-v))
            else:
                y=.015*sin(u*7.7+v)+(.023 if i in [0,ny] else 0.)
                h=-height*v
                uv.append((.001+.998*u,1-(row+.005+.99*v)*.25))
            vs.append(((u-.5)*width,y,h))
            if j*i:fs.append((idx-nx-2,idx-1,idx,idx-nx-1))
    mesh=b.data.meshes.new(title);mesh.from_pydata(vs,[],fs);mesh.update()
    tc=mesh.uv_layers.new(name='RM')
    for loop in mesh.loops:tc.data[loop.index].uv=uv[loop.vertex_index]
    for f in mesh.polygons:f.use_smooth=True
    mesh.materials.append(mats[key])
    obj=b.data.objects.new(title,mesh);c.objects.link(obj);obj.location=pos;obj.parent=parent
    if not isflag:
        mod=obj.modifiers.new('Лист','SOLIDIFY');mod.thickness=.032
    return obj
def barrel(F,x,y,z,red,heat=False):
    def drum(q,r,z1,z2):F.rod(q,(x,y,z+z1),(x,y,z+z2),r,n=20)
    drum('Руда' if heat else red,.329,.021,.9)
    for i in [0,.24,.612,.88]:drum('Графит',.344,i,i+.036)
    drum('Антрацит' if heat else 'Дюраль',.308,.89,.918)
    if heat:
        drum('Горение',.29,.914,.925)
        for i in range(9):
            a=tau*i/9;F.rod('Обод',(x+.244*cos(a),y+.244*sin(a),z+.932),(x-.09*cos(a),y+.05*sin(a),z+R(.949,1.089)),.049,.02,7)
    else:
        F.rod('Никель',(x-.128,y+.115,z+.91),(x-.128,y+.115,z+.935),.045,n=10)
def locker(f,x,y,z,name):
    color={'Ammo':'Панцирь','Take':'Эмаль','Vault':'Стоп','Aid':'Полоса','Tools':'Дюраль'}.get(name,'Окисел')
    f.cube(color,(x,y,z+.26),.863,.53,.5)
    f.cube('Антрацит',(x,y,z+.452),.88,.548,.04)
    f.cube(color,(x,y,z+.522),.89,.555,.112)
    for a in (-1,1):
        f.cube('Графит',(x+.304*a,y,z+.298),.048,.589,.563)
        f.cube('Никель',(x+.304*a,y-.297,z+.441),.077,.017,.125)
        f.cube('Никель',(x+.465*a,y,z+.334),.043,.214,.04)
    f.cube('Пустота',(x,y-.284,z+.277),.292,.016,.13)
    f.cube('Полоса',(x,y-.296,z+.28),.265,.015,.109)
    for dx in range(14):
        f.cube('Графит',(x-.115+.017*dx,y-.307,z+.284),R(.003,.014),.006,.067)
    if name=='Aid':
        f.cube('Стоп',(x,y,z+.58),.076,.247,.009)
        f.cube('Стоп',(x,y,z+.581),.247,.076,.009)
    if name=='Vault':
        f.cube('Эмаль',(x,y-.298,z+.46),.156,.062,.154)
        f.rod('Пустота',(x,y-.31,z+.47),(x,y-.335,z+.47),.022)
def fort_scene(c,which,night=False,show_lights=True,detail=1):
    r=7+which
    frame=collection('01   Силовой каркас',c)
    furn=collection('02   Посты и укрытия',c)
    gearco=collection('03   Инвентарь и тара',c)
    marker=collection('04   Вывески и освещение',c)
    A=Factory(frame,'Настил');B=Factory(frame,'Скобы');H=Factory(furn,'Броня');T=Factory(furn,'Металлоконструкции')
    F=Factory(gearco,'Запасы');L=Factory(marker,'Крепёж')
    lamps=[];flags=[];fires=[];slots=[];grid={}
    def pennant(x,y,z,scale):
        obj=print_surface(marker,'Badge','Вымпел',(x,y-.624,z-.06),(scale,1.576*scale),salt=R(-.25,.25))
        flags.append(obj)
        L.rod('Никель',(x-.58*scale,y-.618,z-.08),(x+.58*scale,y-.618,z-.08),.026)
        for side in [-1,1]:L.rod('Графит',(x+side*.344*scale,y-.59,z-.07),(x+side*.344*scale,y-.72,z-.07),.035,n=6)
    def lantern(x,y,z,isred=False):
        col='Сигнал' if isred else 'Фонарь'
        for h,d,rad in [(0,.075,.186),(.066,.39,.136),(.381,.435,.176),(.435,.487,.102)]:
            L.rod(col if h==.066 else 'Графит',(x,y,z+h),(x,y,z+d),rad,n=14)
        for i in range(6):
            a=i*tau/6
            L.rod('Графит',(x+.146*cos(a),y+.146*sin(a),z+.055),(x+.146*cos(a),y+.146*sin(a),z+.413),.011,n=5)
        if show_lights:
            o=bulb(marker,'Маркер',(x,y-.272,z+.237),(1,.055,.009) if isred else (1,.49,.153),28 if isred else 57,.23)
            lamps.append(o)
    for ln in (film.parent/'build/2-RedMile/Forts'/('Post%d.rmf'%which)).read_text().splitlines()[1:]:
        tag,x,z,y,key,rotation=ln.split();x,z,y,rotation=map(int,(x,z,y,rotation))
        if tag=='G':slots.append((key[2:],(x,y,z-1),rotation))
        else:grid[x,y,z]=(key,rotation)
    for (x,y,z),(name,turn) in grid.items():
        q=name[2:] if name.startswith('rm') else name
        kz=z-.5;angle=pi*.5*turn
        if not z:
            if x%2==0 and y%2==0 or abs(x)==r or abs(y)==r:
                B.cube('Графит',(x,y,-1.48),.414,.405,1.43)
                B.cube('Руда',(x,y,-1.11),.511,.511,.086)
            if q=='Deck':
                A.cube('Стволы',(x,y,-.535),.995,.995,.925)
                for i in (-1,0,1):A.cube('Доска',(x,y+i*.331,-.044),.993,.324,.09)
            else:
                A.cube(dict(Beam='Дюраль',Walk='Оцинковка',Braced='Доска')[q],(x,y,-.503),.997,.997,.994)
                if q=='Braced':
                    for i in [-.33,.33]:B.cube('Графит',(x+i,y,0),.045,.981,.022)
                if q=='Walk':
                    for i in [-.4,.4]:
                        B.cube('Графит',(x+i,y,-.002),.037,.961,.014)
                        for j in (-.404,.404):B.rod('Никель',(x+i,y+j,.0),(x+i,y+j,.013),.032,n=6)
            continue
        if q=='Flight':
            direction=1 if turn==2 else -1
            for j in range(4):
                dy=direction*(-.375+j*.25);ht=(j+1)*.25
                H.cube('Графит',(x,y+dy,z-1+ht*.5),.993,.248,ht)
                T.cube('Оцинковка',(x,y+dy,z-1+ht-.008),1.007,.253,.035)
                T.cube('Эмаль',(x,y+dy-direction*.106,z-1+ht+.012),.985,.031,.01)
            continue
        if q=='Truss':
            sz=.381
            for u in [-1,1]:
                for v in [-1,1]:
                    T.rod('Графит',(x+sz*u,y+sz*v,z-1),(x+sz*u,y+sz*v,z),.046,n=6)
                    T.rod('Оцинковка',(x+sz*u,y+sz*v,z-.97),(x-sz*u,y+sz*v,z-.03),.032,n=6)
                    T.rod('Оцинковка',(x+sz*u,y+sz*v,z-.97),(x+sz*u,y-sz*v,z-.03),.032,n=6)
                for sh in [.059,.941]:
                    T.cube('Руда',(x+sz*u,y,z-sh),.079,.854,.081)
                    T.cube('Графит',(x,y+sz*u,z-sh),.854,.079,.081)
            continue
        if q=='Wire':
            def loc(t):
                return V((x,y,z-.678))+rot(turn*pi*.5)@V((t-.5,.31*sin(tau*5*t),.31*cos(tau*5*t)))
            wire(furn,'Колючая проволока',[loc(t/72) for t in range(73)],.018,'Графит')
            for t in range(23):
                v=loc((t+.516)/23);d=V((R(-.075,.075),R(-.076,.076),R(-.067,.067)))
                T.rod('Оцинковка',v-d,v+d,.012,.004,4)
            continue
        if q in ('Stake','Aerial','Mark'):
            w=.128 if q=='Aerial' else .22
            T.cube('Стоп' if q=='Mark' else 'Графит',(x,y,kz),w,w,1.012)
            T.cube('Оцинковка',(x,y,kz-.414),w+.045,w+.045,.084)
            continue
        if q in ['Edge','Shelter']:
            H.cube('Оцинковка' if q=='Edge' else 'Руда',(x,y,z-.756),1.,.998,.497)
            if q=='Shelter':
                for i in range(5):T.cube('Эмаль',(x-.396+i*.198,y,z-.492),.071,.992,.038)
            continue
        if q=='ironBarsCentered':
            for i in range(-2,3):
                p=(x+i*.194,y,kz) if not turn else (x,y+i*.194,kz)
                T.cube('Графит',p,.053,.053,1)
            for d in [-.36,.36]:T.cube('Руда',(x,y,kz+d),1,.044,.044,angle)
            continue
        if q.startswith('Post'):locker(F,x,y,z-1,q[4:]);continue
        if q in ('Braced','Rust','Red','Pale','Rough','Plate','Olive','Beam','Walk','Anchor') or q.startswith('Gate'):
            paint=dict(Braced='Доска',Rust='Руда',Red='Стоп',Pale='Полоса',Rough='Фанера',Plate='Оцинковка',Olive='Панцирь',Beam='Графит',Walk='Оцинковка',Anchor='Стоп').get(q,'Стоп')
            H.cube(paint,(x,y,kz),.995,.995,.996)
            for ax,ay in [(0,-1),(0,1),(-1,0),(1,0)]:
                if (x+ax,y+ay,z) in grid:continue
                def tab(mat,dx,dz,w,h,thick=.025,off=.497):
                    T.cube(mat,(x+ax*off+dx*ay,y+ay*off+dx*ax,kz+dz),thick if ax else w,w if ax else thick,h)
                if q in ('Braced','Beam','Rust','Pale','Red','Rough'):
                    for offset in [-.376,.376]:
                        tab('Графит',offset,0,.048,1,.041)
                        if detail:
                            for dz in [-.361,.361]:
                                p=V((x+ay*offset+ax*.506,y+ax*offset+ay*.506,kz+dz))
                                T.rod('Никель',p,p+V((ax,ay,0))*.038,.03,n=6)
                elif q in ('Plate','Olive'):
                    for j in range(6):tab(paint,-.424+.17*j,0,.062,.995,.042)
                    for dz in [-.451,.451]:tab('Окисел',0,dz,.998,.051,.059)
            if q=='Anchor':pennant(x,y,z,1.)
            elif q.startswith('Gate'):
                print_surface(marker,'Signs','Табличка',(x,y-.693,z-.067),(3.24,.858),which)
                for i in [-1,1]:
                    pennant(x+i*2.04,y,z,.77)
                    for dh in [.156,.819]:
                        L.rod('Никель',(x+i*1.536,y-.75,z-dh),(x+i*1.536,y-.667,z-dh),.029,n=6)
            continue
        if 'lantern' in q:lantern(x,y,z-1,'Red' in q)
        elif 'sandbag' in q:
            for j in range(4):
                for dx in (-.232,.232):
                    sx,sy=(dx,0) if not turn else (0,dx)
                    F.stone('Брезент',(x+sx+R(-.03,.03),y+sy+R(-.03,.03),z-.88+.21*j),(.274,.217,.135),.52,.096,12,6,angle+R(-.135,.135))
        elif 'Barrel' in q:
            hot=q=='burningBarrel'
            barrel(F,x,y,z-1,'Полоса' if 'White' in q else 'Панцирь',hot)
            if hot:
                fires.append((x,y,z));lamps.append(bulb(marker,'Огонь',(x,y,z+.346),(1,.236,.031),236,.39))
        elif 'pallet' in q:
            for j in [-.223,.223]:
                for k in [-.227,.227]:
                    F.cube('Эмаль',(x+j,y+k,z-.51),.428,.421,.918)
                    F.cube('Брезент',(x+j,y+k,z-.502),.054,.433,.948)
        elif q=='radioHam':
            F.cube('Графит',(x,y,z-.79),.76,.485,.405)
            F.cube('Шкала',(x-.094,y-.248,z-.725),.414,.016,.121)
            for j in range(-2,3):F.rod('Никель',(x+.136*j,y-.235,z-.913),(x+.136*j,y-.285,z-.913),.035)
            F.rod('Графит',(x+.232,y+.127,z-.62),(x+.274,y+.16,z-.006),.014,.009)
        elif 'chair' in q:
            F.cube('Доска',(x,y,z-.56),.546,.43,.06)
            for dx in (-.22,.22):
                for dy in (-.19,.19):F.rod('Графит',(x+dx,y+dy,z-1),(x+dx,y+dy,z-.51),.024)
            F.cube('Стоп',(x,y+.21,z-.33),.51,.052,.422)
        elif 'barrier' in q:
            F.cube('Полоса',(x,y,z-.63),.971,.413,.76)
            for j in (-.312,.312):F.cube('Стоп',(x+j,y,z-.626),.162,.436,.76)
        elif 'Tire' in q:
            for i in range(22):
                a=tau*i/22
                F.cube('Обод',(x+.286*cos(a),y+.286*sin(a),z-.872),.18,.1,.231,a)
        else:locker(F,x,y,z-1,'Tools')
    for side in (-1,1):
        for j in [1,2]:
            for k in range(4):
                h=2.17-j+.25*(k+1)-1
                dy=side*(r+j+.375-k*.25)
                A.cube('Дюраль',(0,dy,-2.17+h/2),3.024,.247,h)
                T.cube('Оцинковка',(0,dy,-2.17+h-.012),3.04,.246,.038)
                for dx in [-1.36,-1.05,1.05,1.36]:
                    T.cube('Эмаль',(dx,dy+side*.061,-2.17+h+.013),.206,.088,.018,.3)
    A.finish(.006);B.finish(.005);H.finish(.012);T.finish(.003 if detail else 0);F.finish(.005);L.finish(.002)
    return grid,flags,fires,lamps,slots
