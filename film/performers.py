"""Original studio garments, headsets, contact poses and eye animation."""
def body_rig(c,origin,role):
    character_collection,root,j=character(role,c)
    root.location=origin
    if role=='Runner':
        character_collection.name='Рада    /    радистка'
        root.name='Рада';del root['RM_Class']
    # Reuse the original clothing and joints. Neither person carries a weapon
    # inside the studio and Rada wears a work vest instead of road armour.
    for obj in list(character_collection.all_objects):
        if obj.type=='EMPTY':continue
        if obj.get('RM_Category')=='Studio' or (role=='Runner' and (obj.get('RM_Category')=='Kit' or obj.get('RM_Material')=='Badge')):
            b.data.objects.remove(obj,do_unlink=True)
    for key in ('LeftHand','RightHand'):
        j[key].parent=root
    return character_collection,root,j

def cloth_variant(source,key,tint):
    m=mats[key]=material(source).copy()
    m.name=key
    tree=m.node_tree
    bs=tree.nodes['Principled BSDF']
    color=bs.inputs['Base Color']
    old=color.links[0].from_socket
    shade=tree.nodes.new('ShaderNodeMixRGB');shade.location=(-80,568)
    shade.blend_type='MULTIPLY';shade.inputs[0].default_value=.94
    shade.inputs[2].default_value=(*tint,1)
    tree.links.new(old,shade.inputs[1]);tree.links.new(shade.outputs[0],color)
    m.diffuse_color=tuple(min(1,a*k) for a,k in zip(rgb(colors[source]),(*tint,1)))
    return m

def mesh_object(c,parent,name,vs,fs,key,smooth=True):
    mesh=b.data.meshes.new(name)
    mesh.from_pydata(vs,[],fs);mesh.update()
    mesh.materials.append(mats[key])
    if smooth:
        for f in mesh.polygons:f.use_smooth=True
    o=b.data.objects.new(name,mesh);c.objects.link(o);o.parent=parent
    return o

def sheet(c,parent,name,key,fn,nx,ny):
    vs=[fn(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]
    fs=[]
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i
            fs.append((k,k+1,k+nx+2,k+nx+1))
    return mesh_object(c,parent,name,vs,fs,key)

def radial_skin(x,z):
    # The narrow patch visible around the eyes, under the curved safety lens.
    d=.1234-4.465*x*x+(.0068*bell(x/.0093)*bell((z+.001)/.021))
    d+=.0017*bell((z-.037)/.009)*bell((abs(x)-.028)/.024)
    d-=.0038*bell((z-.0185)/.012)*bell((abs(x)-.032)/.021)
    return d

def radas_eyes(c,head):
    m=material('Smoke').copy()
    mats['Защитное стекло']=m;m.name='Защитное стекло'
    glass=m.node_tree
    front=glass.nodes['Principled BSDF']
    front.inputs['Coat Weight'].default_value=.118
    front.inputs['Coat Roughness'].default_value=.275
    s=glass.nodes.new('ShaderNodeBsdfTransparent');s.location=(218,-365)
    s.inputs[0].default_value=(.85,.925,.88,1)
    mixnode=glass.nodes.new('ShaderNodeMixShader');mixnode.location=(572,126)
    mixnode.inputs[0].default_value=.92
    glass.links.new(front.outputs[0],mixnode.inputs[1]);glass.links.new(s.outputs[0],mixnode.inputs[2])
    glass.links.new(mixnode.outputs[0],glass.nodes['Material Output'].inputs['Surface'])
    glass.nodes['Material Output'].location=(811,211)
    for o in head.children:
        if o.get('RM_Material')=='Smoke':o.data.materials[0]=m
    for name,hexcol,r,g in [
        ('Лицо','b37c60',.60,.12),('Складки','7f5245',.65,.14),
        ('Веки','9c6555',.50,.11),('Ресницы','241718',.68,.16),('Брови','3a2620',.82,.29),
    ]:simple(name,hexcol,r,0,g)
    mats['Лицо'].node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.031
    def skin(u,v):
        x=(u-.5)*.145
        z=-.004+.065*v+.016*bell(x/.012)*(1-v)**2
        return x,-radial_skin(x,z),z
    sheet(c,head,'Переносица','Лицо',skin,97,37)
    blink_frames=[(49,0),(76,0),(78,1),(81,0),(109,0),(111,1),(114,0),
                  (189,0),(191,1),(194,0),(225,0),(227,1),(230,0),
                  (375,0),(377,1),(380,0),(388,0),(391,1),(394,0)]
    for side in (-1,1):
        xc=side*.033
        zc=.019
        iris=script(c,head,'Взгляд',(xc,0,zc))
        for f,x,z in [
            (54,.004,.0006),(79,.004,.0003),(83,.002,0),(95,.002,0),
            (98,-.004,-.002),(148,-.004,-.002),(162,-.0016,-.001),
            (178,-.0016,-.001),(181,-.0024,.0006),(201,-.0024,.0004),
            (205,-.001,-.0011),(229,-.0006,-.0013),(243,-.0013,.0001),
            (257,-.0012,.0002),(374,-.0031,-.0018),(379,.002,.0012),
            (383,.0027,.0014),(396,.0024,.001),(400,-.001,-.0018),
        ]:move(iris,(xc+x,0,zc+z),f)
        key='Зрачок '+str(side)
        m=simple(key,'baa89a',.235,.02)
        tr=m.node_tree;nodes=tr.nodes;link=tr.links.new
        tc=nodes.new('ShaderNodeTexCoord');tc.object=iris;tc.location=(-940,350)
        vec=nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(83.,0,83.);vec.location=(-730,314)
        length=nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';length.location=(-531,298)
        link(tc.outputs['Object'],vec.inputs[0]);link(vec.outputs[0],length.inputs[0])
        cr=nodes.new('ShaderNodeValToRGB');cr.location=(-343,313);r=cr.color_ramp
        for i,(u,color) in enumerate([(0,'0b0c0e'),(.215,'0c1112'),(.236,'8a6634'),(.389,'617058'),(.431,'333936'),(.494,'132020'),(.512,'b7ac9c'),(.97,'926d63')]):
            el=r.elements[i] if i<2 else r.elements.new(u)
            el.position=u;el.color=rgb(color)
        link(length.outputs[1],cr.inputs[0]);link(cr.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])
        def eye(u,v,blink=0):
            t=(2*u-1)*side
            x=xc+side*t*.0157
            base=zc+.00125*t-.00439*max(0,1-t*t)**.83
            z=base+v*.00967*max(0,1-t*t)**.79*(1-.995*blink)*(1-.166*t)
            d=radial_skin(x,z)+.00018+.0035*(1-t*t)*sin(v*pi)*(1-.98*blink)
            return V((x,-d,z))
        def lid(u,v,blink=0):
            p=eye(u,1,blink)
            p.z+=v*(.0006+.00105*sin(u*pi))+.00043
            p.y-=.00026
            return p
        def animate(name,key,fn,nx,ny):
            obj=sheet(c,head,name,key,fn,nx,ny)
            obj.shape_key_add(name='Открыт')
            shape=obj.shape_key_add(name='Моргание')
            for j in range(ny+1):
                for i in range(nx+1):shape.data[j*(nx+1)+i].co=fn(i/nx,j/ny,1)
            for f,x in blink_frames:
                shape.value=x;kv(shape,'value',f)
        animate('Взгляд',key,eye,40,13)
        animate('Ресницы','Ресницы',lid,38,2)
        for v,dy,offset,mat,r in [(0,0,-.00055,'Веки',.00052),(0,0,-.0031,'Складки',.00016),(1,0,.0034,'Веки',.00054)]:
            points=[]
            for i in range(25):
                t=.06+.88*i/24
                p=eye(t,v);p.z+=offset
                p.y=-radial_skin(p.x,p.z)-.00031
                points.append(p)
            tube(c,head,mat,points,mat,r,smooth=False)
        # Tapered, individually offset brow strokes.
        for i in range(19):
            start=R(.004,.117);end=R(.78,.972)
            pts=[]
            offset=R(-.002,.0024)
            for k in range(8):
                t=mix(start,end,k/7)
                x=side*(.0108+t*.0496)
                z=.0331+.0055*sin(3.3*t)+offset*(1-.85*t)+R(-.00033,.00033)
                pts.append((x,-radial_skin(x,z)-.00057,z))
            tube(c,head,'Бровь',pts,'Брови',R(.00017,.00046))

def headset(c,head):
    # The headset, its spring-steel bands and the padded cups follow the head.
    for side in (-1,1):
        cup=script(c,head,'Наушник',(.122*side,.003,.006),(0,side*pi/2,0))
        f=Bench(c,'Наушник',parent=cup)
        for mat,z,r,h in [('Кожа',-.018,.068,.026),('Бакелит',.006,.063,.023),('Горчица',.022,.060,.012),('Хром',.032,.053,.004),('Шнур',.035,.049,.008),('Матовая сталь',.041,.041,.004)]:
            f.disk(mat,0,0,z,r,h)
        f.rim('Золото',0,0,.044,.036,.002,.003)
        for j in range(-3,4):
            f.slot('Уголь',0,j*.006,.045,.045-.005*abs(j),.003,.0006)
        for j in (-1,1):f.screw(0,.053*j,.033,.004)
        f.finish(.0006)
        tube(c,head,'Кронштейн',[(side*.153,-.047,.008),(side*.154,-.047,.076),(side*.139,-.018,.088),(side*.153,.041,.067),(side*.153,.051,.009)],'Хром',.0044)
    for y in [-.015,.018]:
        p=[(.135*cos(pi*i/28),y+.017*sin(i*pi/28),.066+.104*sin(pi*i/28)) for i in range(29)]
        tube(c,head,'Оголовье',p,'Шнур',.005)
    tube(c,head,'Подушечка',[(.137*cos(pi*i/28),.006,.061+.103*sin(pi*i/28)) for i in range(5,24)],'Кожа',.015)
    # Soft coiled cord terminating behind the collar.
    tube(c,head,'Провод от наушника',[(-.153,-.023,-.018),(-.149,-.063,-.111),(-.139,-.102,-.188),(-.128,-.044,-.227),(-.094,-.032,-.242)],'Шнур',.0036)

def expression(head):
    """Transmitted vowels visibly move the lower folds of the face covering.
    Key in the same phone timing used by the audio synthesizer.
    """
    sys.path.insert(0,str(film))
    from rada import READING
    motion=[]
    for first,phones in READING:
        t=float(first)
        for phone,ms,pitch,stress in phones:
            strength={'A':1,'a':.782,'E':.711,'e':.498,'i':.276,'I':.337,'u':.424,'z':.152,'s':.113,'r':.196}.get(phone,.044)
            d=ms*.024
            motion.append((t+d*.477,max(.58,d*.384),strength*stress))
            t+=d
    for obj in head.children:
        if obj.get('RM_Material') not in ('Kerchief','Leather'):continue
        obj.shape_key_add(name='Тишина')
        shape=obj.shape_key_add(name='Речь')
        for pt in shape.data:
            x,y,z=pt.co
            u=bell((z+.071)/.051)*bell(x/.071)*ease(-.042,-.116,y)
            pt.co.y-=.0046*u
            pt.co.z-=.0084*u
            pt.co.x+=.00115*u
        for f in range(163,287):
            talking=sum(amp*bell((f-k)/w) for k,w,amp in motion)
            shape.value=sat(talking*.79+.021*cos(.261*f))
            kv(shape,'value',f)
        for f in [57,68,82,97,105,116,129,134,151,162,371,375,378,382,389,402,409]:
            shape.value=.067+.043*sin(f*.171)+.31*bell((f-383)/5)
            kv(shape,'value',f)

def uniform(c,j):
    color={
        'Pine':cloth_variant('Pine','Спецовка  /  хлопок',(.11,1.31,2.83)),
        'Kerchief':cloth_variant('Kerchief','Респиратор',(.077,1.06,1.46)),
        'Dune':cloth_variant('Dune','Капюшон  /  индиго',(.074,.289,.53)),
    }
    for o in c.all_objects:
        k=o.get('RM_Material')
        if k in color:o.data.materials[0]=color[k]
    head=j['Head'];top=j['Spine3']
    for o in j['Head'].children:
        if o.get('RM_Material')!='Dune':continue
        for vert in o.data.vertices:
            x,y,z=vert.co
            w=ease(-.059,-.137,y)*ease(-.048,.021,z)*(1-ease(.069,.139,z))
            vert.co.z+=w*(.045-.017*math.sin(28*x))
    # A second layer of reflective tape is stitched around the vest.
    def hem(u,v):
        a=tau*u
        return (.161*sin(a),-.016-.154*cos(a),-.151-.053*v-.009*cos(a*2))
    sheet(c,top,'Лента на жилете','Горчица',hem,66,8)
    sheet(c,top,'Отражатель','Трафарет',lambda u,v:V(hem(u,.265+.472*v))+V((.0018*sin(tau*u),-.0018*cos(tau*u),0)),66,5)
    headset(c,head);radas_eyes(c,head);expression(head)
    for side in (-1,1):
        def band(u,v):
            # The webbing runs down to the belt, following the jacket instead
            # of stopping at the ribcage. The centre tape shares its profile.
            t=pi*(1.367*v-.335)
            edge=.022*(u-.5)*2
            y=-.158*cos(t)
            if t<0:y=-.158+.021*abs(t)**2
            if t>pi:y=.149
            x=.123+.016*sin(t)+edge
            z=.155*sin(t)-.004
            if t<0:z=.176*t-.004
            if t>pi:z=-.174*(t-pi)-.004
            return V((side*x,y+edge*.61*cos(max(0,t)),z+.002*sin(4*u)))
        sheet(c,top,'Жилет   /   кромка','Горчица',band,9,56)
        def tape(u,v):
            t=pi*(1.367*v-.335)
            return band(.30+.4*u,v)+V((0,-.00138*cos(t),.00136*sin(t)))
        sheet(c,top,'Светоотражатель','Трафарет',tape,8,56)
        for edge in (.057,.943):
            tube(c,top,'Шов на жилете',[band(edge,k/56) for k in range(57)],'Тесьма',.00061,smooth=False)
        sleeve=j['LeftArm' if side==1 else 'RightArm']
        for start,h,mat,dr in [(-.133,.059,'Горчица',.0024),(-.149,.024,'Трафарет',.0032)]:
            def ring(u,v):
                angle=tau*u
                z=start-h*v+.004*cos(2*angle)
                arm_v=(-z-.033)/.275
                r=.058*(.912+.079*sin(arm_v*9)+.043*cos(arm_v*33+2*sin(3*(angle+pi/2))))
                return V(((r+dr)*cos(angle),(r+dr)*sin(angle),z))
            sheet(c,sleeve,'Повязка',mat,ring,48,14)
        def shoulder():
            P.ball('Prop','Pine','Плечо',(0,.033,0),(.067,.084,.069),n=32,h=18,softness=.867,tex=P.linen)
        prop(sleeve,shoulder,c)
        for o in sleeve.children:
            if o.name.startswith('Плечо') and o.type=='MESH':o.data.materials[0]=color['Pine']
    plate=script(c,top,'Служебный жетон',(.049,-.176,-.071),(pi/2,0,.312))
    f=Bench(c,'Нашивка',parent=plate)
    f.cube('Уголь',(0,0,0),.092,.042,.009)
    f.cube('Горчица',(0,0,.005),.085,.035,.002)
    f.finish(.0008)
    label(c,plate,'РАДА',(0,.0001,.0064),.067,'Уголь',.021,'title',spc=1.106)

def glove(c,hand,side,kind,work):
    """Finger bones under stitched leather. The returned tip offset fixes the
    index to the surface of the key throughout the contact part of a shot."""
    f=Bench(c,'Перчатка',parent=hand)
    leather='Вставки' if work else 'Кожа'
    piping='Кожа' if work else 'Шнур'
    def pad(p,r,m=leather,soft=.789):
        f.stone(m,p,r,soft,.013,n=15,steps=10)
    pad((0,-.043,0),(.046,.059,.023))
    pad((0,-.012,.001),(.044,.034,.028),piping)
    pad((.024*side,-.044,-.013),(.023,.032,.018))
    pad((-.004*side,-.052,.019),(.036,.031,.007),piping)
    # Finger bases fan out and shorten toward the little finger.
    for i,(start,length) in enumerate([(.0314,.084),(.0101,.094),(-.0113,.088),(-.0314,.069)]):
        x=start*side
        r=(.0118,.0123,.0113,.0104)[i]
        p=V((x,-.084+.005*abs(i-1.27),.002))
        pad(p,(r*1.07,r*1.21,.0152))
        pad(p+V((0,.004,.014)),(r*.88,r*.92,.0065),'Шнур' if not work else 'Кожа')
        pitch={
            'tip':([.037,.13,.27] if i==0 else [.249+.06*i,.779+.063*i,1.596+.063*i]),
            'cup':[.21+.084*i,.535+.059*i,.882+.071*i],
            'flat':[.047+.023*i,.115,.19],
        }[kind]
        lengths=[.47,.305,.225]
        points=[p.copy()]
        for u,a in zip(lengths,pitch):
            points.append(points[-1]+V((1.24*x,-cos(a),-sin(a))).normalized()*length*u)
        points[0].y+=.009
        def line(t):
            # C1 transitions through the joints carry a continuous surface.
            j=min(2,int(t));d=t-j
            a=points[max(0,j-1)];q=points[j];b1=points[j+1];e=points[min(3,j+2)]
            return .5*((2*q)+(b1-a)*d+(2*a-5*q+4*b1-e)*d*d+(3*q-a-3*b1+e)*d**3)
        def profile(u,v,extra=0):
            t=3*v
            p=line(t)
            axis=(line(min(3,t+.001))-line(max(0,t-.001))).normalized()
            across0=across(axis,X)
            upper=axis.cross(across0)
            a=tau*u
            k=.971+.048*sin(v*3.61)+.046*cos(2*a)
            k-=.061*bell((t-.99)/.091)+.051*bell((t-2.07)/.085)
            k+=.011*sin(4*a+30*v)+.007*cos(7*a+25*v)
            radius=r*k+extra
            return p+radius*(across0*cos(a)+upper*sin(a))
        sheet(c,hand,'Кожа перчатки',leather,profile,30,35)
        # Overlapping armour and reinforced stitching on the dorsal side.
        for a,q in [(.139,.291),(.398,.593),(.752,.994)]:
            def reinforcement(u,v):
                width=.204-.032*(2*v-1)**4
                return profile(.25+width*(2*u-1),mix(a,q,v),.00086-.00049*(2*u-1)**2)
            sheet(c,hand,'Замша',piping,reinforcement,16,7)
            for edge in [.08,.92]:
                tube(c,hand,'Строчка',[reinforcement(edge,v/7) for v in range(8)],leather,.000317)
            for v in (.09,.91):
                tube(c,hand,'Подгибка',[reinforcement(u/13,v) for u in range(14)],leather,.00031)
        for edge in (.023,.493):
            tube(c,hand,'Шов',[profile(edge,v/32,.00023) for v in range(33)],piping,.00057)
        for v in (.312,.344,.374,.644,.677,.708):
            tube(c,hand,'Сборка',[profile(.087+.327*u/10,v+.006*sin(u*.611+v*5),.00014) for u in range(11)],leather,.00043)
        q=points[-1]
        tangent=(q-points[-2]).normalized()
        def endcap(u,v):
            a=tau*u
            side0=across(tangent,X)
            normal=tangent.cross(side0)
            return q+r*(.938*cos(v*1.57)*(side0*cos(a)+normal*sin(a))+.943*sin(v*1.57)*tangent)
        sheet(c,hand,'Кончики пальцев',piping,endcap,24,14)
        if i==0:tip=q.copy()
        tube(c,hand,'Шов',[(x,-.084,.015),(.9*x,-.067,.025),(.754*x,-.041,.026),(.558*x,-.025,.025)],piping,.00062)
    p=V((.0361*side,-.041,-.007))
    for x,y,z in [(.054,-.064,-.01),(.068,-.083,-.021),(.074,-.106,-.03)]:
        if kind=='flat':z*=.35
        if kind=='cup':y*=.86;z*=1.65
        q=V((x*side,y,z))
        f.rod(leather,p,q,.014,.0134,14)
        pad(q,(.0138,.0137,.014))
        p=q
    pad((0,.019,.002),(.045,.042,.038),piping)
    for o in f.finish():
        for poly in o.data.polygons:poly.use_smooth=True
    cuff=Bench(c,'Застёжка',parent=hand)
    cuff.cube('Горчица' if work else 'Кровавая эмаль',(0,-.008,.031),.072,.016,.006)
    for x in (-.028,.028):cuff.screw(x,-.008,.034,.0037)
    cuff.finish(.0006)
    return tip

def posture(j,f,lean,tilt0,yaw,pitch,look,nod,breath,shift=0):
    rot_body=Euler((lean,tilt0,yaw)).to_matrix()
    upper=V((shift,0,.954))+rot_body@V((0,0,.365+.005*breath))
    pose(j['Spine3'],upper,rot_body,f)
    pose(j['Hips'],(shift*.5,0,.954),(.034,tilt0*.38,yaw*.4),f)
    neck=V((0,-.021,.164))
    neckmat=Euler((.082,0,0)).to_matrix()
    pose(j['Neck'],neck,neckmat,f)
    face=Euler((pitch,nod,look)).to_matrix()
    offset=V((0,-.041,.148))
    pose(j['Head'],offset,neckmat.transposed()@rot_body.transposed()@face,f)
    head=upper+rot_body@(neck+neckmat@offset)
    return upper,rot_body,head,face

def reach(j,f,body,side,wrist,hand,fold_axis):
    top,orient,_,_=body
    name='Left' if side==1 else 'Right'
    shoulder=top+orient@V((side*.168,-.022,.13))
    elbow=fold(shoulder,wrist,.282,.273,V(fold_axis))
    for key,a,d,guide,length in [
        ('Arm',shoulder,elbow,(side,-.51,.441),.282),
        ('ForeArm',elbow,wrist,(.496*side,-1,.172),.273),
    ]:pose(j[name+key],a,limb(a,d,V(guide)),f,(1,1,(d-a).length/length))
    pose(j[name+'Wrist'],wrist,hand,f)
    pose(j[name+'Hand'],wrist,hand,f)

def operator(c,origin,contact):
    sub,root,j=body_rig(c,origin,'Runner')
    uniform(sub,j)
    tip=glove(sub,j['RightHand'],1,'tip',True)
    glove(sub,j['LeftHand'],-1,'cup',True)
    ear_mat=Matrix(((0,-1,0),(0,0,-1),(1,0,0))).transposed()
    for f in list(range(57,263))+list(range(370,411)):
        alert=ease(372,385,f)
        turnback=ease(87,113,f)
        bow=ease(109,148,f)
        talk=ease(149,186,f)
        press=ease(125,143,f)
        hold=ease(77,102,f)
        lean=.049+.043*turnback+.058*bow+.057*talk-.125*alert
        breath=sin(f*.103)+.219*cos(f*.165)
        pitch=.019+.338*turnback-.218*talk-.199*alert+.021*breath+.032*sin(f*.328)*talk
        look=.684-.966*turnback+.232*talk+.333*alert+.05*sin(f*.097)+.04*cos(f*.18)
        body=posture(j,f,lean,-.059+.071*turnback,.186-.286*turnback+.155*alert,pitch,look,-.075+.092*talk-.116*alert,breath,-.008+.0045*breath)
        upper,mat,head,gaze=body
        ear=head+gaze@V((.189,-.015,-.104))
        live=mat@V((.27,-.26,-.17))+upper
        wrist=live.lerp(ear,hold)+V((.076,-.064,.04))*sin(pi*hold)
        goal=(gaze@ear_mat@tilt(.071)).to_quaternion()
        hand=Euler((.247,-.53,.071)).to_quaternion().slerp(goal,hold).to_matrix()
        reach(j,f,body,1,wrist+X*(.048*alert),hand,(.74,.36,-1))
        line=rot(.138-.061*press)@turn(.601)@tilt(.227-.105*press)
        approach=V((-.043,.087,-.008))*(1-ease(89,132,f))+V((.016,0,.044))*bell((f-119)/15)
        touch=contact(f)
        release=ease(384,397,f)
        target=touch+Z*.012+approach+V((-.03,.059,.069))*release
        reach(j,f,body,-1,target-line@tip,line,(-.89,.324,-.65))

def cashier(c,origin,contact):
    sub,root,j=body_rig(c,origin,'Cashier')
    tip=glove(sub,j['RightHand'],1,'tip',False)
    glove(sub,j['LeftHand'],-1,'flat',False)
    # Headlamp bearing a glint through the grille.
    front=j['Head']
    g=Bench(sub,'Фара',parent=front)
    g.rod('Дежурный',(0,-.155,.091),(0,-.158,.091),.0042,n=24)
    g.finish()
    for f in list(range(253,482)):
        up=ease(306,334,f)
        down=ease(349,377,f)
        reach1=ease(335,415,f)
        breathe=sin(.083*f)+.072*sin(.173*f)
        body=posture(j,f,.076+.101*reach1,-.008-.037*down,-.092+.141*down,
                    .281-.314*up+.413*down+.018*breathe,
                    -.231+.352*up-.406*down+.021*cos(.081*f),
                    .036-.102*up+.067*down,breathe,.009*cos(.063*f))
        rest=V((.274,-.353,1.066))
        reach(j,f,body,1,rest,rot(.148)@tilt(.056),(.61,.334,-.8))
        shift=ease(398,421,f)
        away=ease(436,463,f)
        target=contact(f)+V((-.171,.186,-.066))*(1-shift)+V((-.101,.173,-.091))*away
        target+=V((.0,.012,.009))*sin(shift*pi)
        idle=V((-.299,-.158,1.069))
        aim=rot(.453-.286*reach1)@tilt(.068-.101*shift+.196*away)
        wrist=idle.lerp(target+Y*.0115-aim@tip,reach1)
        reach(j,f,body,-1,wrist,aim,(-.856,.43,-.66))
