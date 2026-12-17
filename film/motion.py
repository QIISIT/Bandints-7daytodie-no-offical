"""Analytic two-bone IK, foot locking, recoil, and hinged props.
Motion is baked to editable Blender channels. The saved file needs no handlers."""
import mathutils as mu
def sat(n):return max(0.,min(1.,n))
def ease(a,b,t):
    x=sat((t-a)/(b-a));return x*x*(3-2*x)
def mix(a,b,v):return a+(b-a)*v
def kv(o,what,k):o.keyframe_insert(data_path=what,frame=k)
def move(o,p,k):
    o.location=p;kv(o,'location',k)
def pose(o,p,r,k,size=None):
    move(o,p,k)
    if o.rotation_mode!='QUATERNION':
        q=o.rotation_euler.to_quaternion();o.rotation_mode='QUATERNION';o.rotation_quaternion=q
    quat=r.to_quaternion() if isinstance(r,Matrix) else Euler(r).to_quaternion()
    quat.make_compatible(o.rotation_quaternion)
    o.rotation_quaternion=quat;kv(o,'rotation_quaternion',k)
    if size is not None:o.scale=size;kv(o,'scale',k)
def station(o,p,spin=0):o.location=p;o.rotation_euler=(0,0,spin)
def gunrot(yaw,pitch,roll=0):
    u=V((cos(pitch)*cos(yaw),cos(pitch)*sin(yaw),sin(pitch))).normalized()
    back=Z.cross(u).normalized()
    return Matrix((u,back,u.cross(back))).transposed()@Matrix.Rotation(roll,3,'X')
def bend(a,b,u,v,fold):
    delta=b-a;dist=max(.001,delta.length);dir_=delta/dist
    forward=max(0,min(u,(u*u+dist*dist-v*v)/(2*dist)))
    amount=max(.00021,u*u-forward*forward)**.5
    return a+dir_*forward+across(dir_,fold)*amount
def recoil(f,times):
    total=0
    for key in times:
        q=f-key
        if 0<=q<9:total+=1.12*math.exp(-.479*q)*sin(1.68+.49*q)
        elif q==-1:total+=.024
    return total
def action(who,f,pos,heading=0,raised=0,aimdir=-1.34,angle=0,look=0,down=0,duck=0,lean=.048,cycle=0,running=0,bang=0,tilt=0,stride=.88,step=0,swing=0):
    # Arms and legs are solved in character space. The ankles remain locked while the torso moves.
    _,root,j=cast[who];melee=who in ('Runner','Bruiser')
    x0,y0,z0,p0,yw,stance,stand,bias,gaze=settings[who]
    q=f/24;phase=cycle*tau
    drift=sin(1.78*q+2.48*len(who))
    height=.945-duck-.088*running+.045*running*cos(phase*2+.7)
    center=V((.018*running*sin(phase)+.016*drift,0,height))
    twist=.121*running*sin(phase)+.082*raised+.014*drift+tilt
    forward=lean+.159*running+.045*raised+.13*duck-.045*bang
    bodymat=Euler((forward,.06*running*sin(phase),twist)).to_matrix()
    hips=Euler((.06+.037*running,.061*running*sin(phase),-.134*running*sin(phase))).to_matrix()
    top=center+bodymat@V((0,0,.359+.009*drift))
    gazeRot=Euler((.019+bias*.18+down-angle*.25*raised,.039*raised,gaze*.32+look+.061*running*cos(phase))).to_matrix()
    pose(root,V(pos),rot(heading),f)
    pose(j['Hips'],center,hips,f)
    pose(j['Spine3'],top,bodymat,f)
    pose(j['Neck'],(0,-.018,.169),(.066,0,0),f)
    pose(j['Head'],(-.052*raised,-.017,.144-.033*raised),Euler((-.066,0,0)).to_matrix()@bodymat.transposed()@gazeRot,f)
    # Each foot stays planted for the first 36 percent of its own cycle.
    for a,n in [(1,'Left'),(-1,'Right')]:
        phase1=(cycle+(0 if a==1 else .5))%1
        walk=sat((phase1-.36)/.64)
        ankleY=stride*(phase1-.18-ease(0,1,walk))
        lift=sin(walk*pi)*(.212+.068*cos(walk*pi))
        pitch=sin(pi*walk)*(.37+.62*cos(pi*walk))+.086*sin(walk*tau)
        home=V((a*stance,-stand*a-step*a,.092))
        run=V((a*(.129-.042*sin(walk*pi)),ankleY,.095+lift))
        foot=home.lerp(run,running)
        thigh=center+hips@V((a*.096,0,-.016))
        knee=bend(thigh,foot,.407,.449,V((a*(.3+.76*duck),-1,.1)))
        pose(j[n+'UpLeg'],thigh,limb(thigh,knee,V((.24*a,-1,0))),f,(1,1,(knee-thigh).length/.407))
        pose(j[n+'Leg'],knee,limb(knee,foot,V((.22*a,-1,0))),f,(1,1,(foot-knee).length/.445))
        pose(j[n+'Foot'],foot,(pitch*running,0,a*(.174-.12*running)),f)
    if melee:
        grip=top+bodymat@V((x0,y0,z0-1.313))
        reach=V((-.334,-.314-.229*sin(phase),1.126+.161*sin(phase)-.094*running))
        grip=grip.lerp(reach,running)
        grip+=V((-.078,-.227,.348))*swing
        orient=Euler((.18-.412*running-.25*swing-.268*sin(phase)*running,-.167+.941*running+.197*sin(phase)+.633*swing,.266-.049*running)) if who=='Runner' else Euler((.41,-.18,-.21))
        propMat=orient.to_matrix()
        offGrip=V((.283,-.119,.911 if who=='Runner' else .949))+V((0,-.105,-duck))
        offGrip=offGrip.lerp(V((.323,-.299+.229*sin(phase),1.123-.155*sin(phase)-.049*running)),running)
        pose(j['LeftHand'],offGrip,(-.05+.568*running,.97,.34),f)
    else:
        atRest=top+bodymat@V((x0,y0,z0-1.313))
        dy=.259 if who=='Lookout' else .356 if who=='Sentry' else .306
        shouldered=top+bodymat@V((-.128,-dy+.038*bang,.114+.006*bang+.044*angle))
        grip=atRest.lerp(shouldered,raised)
        propMat=gunrot(mix(yw,aimdir,raised),mix(p0+.019*drift,angle,raised)+.09*bang,.011*drift-.033*bang)
        offGrip=grip+propMat@j['LeftHand'].location
    pose(j['Prop'],grip,propMat,f)
    for a,n,hand in [(1,'Left',offGrip),(-1,'Right',grip)]:
        shoulder=top+bodymat@V((a*.167,-.016 if a==1 else 0,.128))
        elbow=bend(shoulder,hand,.283,.332,V((a*(.78+.36*raised),.38,-.95+.037*raised)))
        wrist=hand.lerp(elbow,.16)
        pose(j[n+'Arm'],shoulder,limb(shoulder,elbow,V((a,-.47,.33))),f,(1,1,(elbow-shoulder).length/.281))
        pose(j[n+'ForeArm'],elbow,limb(elbow,wrist,V((.62*a,-1,.33))),f,(1,1,(wrist-elbow).length/.27))
        pose(j[n+'Wrist'],wrist,limb(elbow,hand,V((a,-.2,.55))),f)
    return V(pos)+rot(heading)@grip,rot(heading)@propMat
fx=collection('ЭФФЕКТЫ   /   Физика')
def animate_scale(o,t,size):
    o.scale=(size,)*3 if isinstance(size,(int,float)) else size
    kv(o,'scale',t)
def ejection(where,rotm,f,side=1):
    base0=pivot('Гильза',fx,None,(0,0,0))
    shell=Factory(fx,'Латунь',parent=base0)
    shell.rod('Эмаль',(-.028,0,0),(.016,0,0),.0076,n=12)
    shell.rod('Никель',(-.029,0,0),(-.024,0,0),.009,n=12)
    shell.rod('Пустота',(.015,0,0),(.0161,0,0),.006,n=12);shell.finish()
    p=where+rotm@V((.039,-.052,.118))
    bounce=rotm@V((-.26,-R(1.5,2.82)*side,R(1.45,2.47)))
    animate_scale(base0,f-1,.0001);animate_scale(base0,f,1)
    for i in range(0,24,2):
        t=i/24;pose(base0,p+bounce*t-Z*(4.9*t*t),rotm@Euler((t*4,t*16.3,10.4*t)).to_matrix(),f+i)
    animate_scale(base0,f+21,1);animate_scale(base0,f+22,.0001)
def muzzle(name,frames,poses,length):
    tool=cast[name][2]['Prop']
    flash=pivot('Вспышка  /  '+name,fx,tool,(length+.018,0,.112))
    f=Factory(fx,'Факел',parent=flash)
    f.rod('Свет',(0,0,0),(.231,0,0),.033,.006,12)
    for i in range(22):
        a=R(0,tau);r=R(.026,.084);b_=R(.034,.241)
        f.rod('Запал' if i%3 else 'Свет',(.013,0,0),(b_,r*sin(a),r*cos(a)),.017,.0001,6)
    for i in range(35):
        a=R(0,tau);r=R(.045,.185);b_=R(.091,.452)
        d=V((b_,r*sin(a),r*cos(a)))
        f.rod('Искра',d*.84,d,.0011,.0002,4)
    f.finish()
    spark=bulb(fx,'Дульный свет',(length+.141,-.02,.158),(1,.375,.116),0,.209,tool)
    for i,t in enumerate(frames):
        turn=R(0,5)
        for k,v in [(-1,.0002),(0,R(.81,1.28)),(1,.19),(2,.0002)]:
            animate_scale(flash,t+k,v)
            flash.rotation_euler.x=turn;kv(flash,'rotation_euler',t+k)
            spark.data.energy=(0 if k in (-1,2) else (878 if name=='Sentry' else 525)*v)
            kv(spark.data,'energy',t+k)
        if name!='Sentry':ejection(*poses[t],t)
def spinning_air(c,title,count,origin,radius,bottom,ceiling,start,end,key='Искра',glint=True,sz=.007):
    # Analytic trajectories on separate particles, with turbulent motion in the air.
    seed=Factory(c,title)
    seed.stone(key,(0,0,0),(sz*.7,sz*.67,sz*1.48),1,.022,5,3)
    tpl=seed.finish()[0]
    for j in range(count):
        obj=tpl if j==0 else b.data.objects.new(title,tpl.data)
        if j:c.objects.link(obj)
        t0=rand.randint(start-35,end-12)
        sign=1 if glint else -1
        length=rand.randint(22,64) if glint else rand.randint(65,154)
        cp=V(origin)+V((R(-radius,radius),R(-radius,radius),R(bottom,bottom+.27*(ceiling-bottom)) if glint else R(bottom,ceiling)))
        a=R(0,6);size=R(.54,1.47)
        vel=V((R(.33,.93),R(-.36,.31),R(.73,1.42)*sign)) if glint else V((R(.38,1.35),R(-.24,.16),R(-.31,-.08)))
        for h in [0,.074,.25,.5,.75,.96,1]:
            t=length*h/24
            spin=a+5*t
            v=cp+t*vel+V((.112*sin(spin),.23*cos(.87*spin),.061*sin(spin)-.183*t*t if glint else .133*cos(1.68*t)))
            pose(obj,v,(.12*cos(spin),-.613+.39*sin(.3*spin),spin),t0+h*length)
            animate_scale(obj,t0+h*length,.0001 if h in (0,1) else size*R(.5,1.18))
"""Noise advects up through an ellipsoid. A soft shoulder on the hot core
lets the embers show through at the edges of the barrel."""
def fireMaterial():
    key='Жар'
    mat=mats[key]=b.data.materials.new(key);mat.use_nodes=True
    mat.cycles.volume_step_rate=.38
    nodes=mat.node_tree.nodes;nodes.clear()
    link=mat.node_tree.links.new
    def add(typ,x,y):
        n=nodes.new('ShaderNode'+typ);n.location=(x,y);return n
    def math2(op,a,b,x,y,vector=False):
        n=add('VectorMath' if vector else 'Math',x,y)
        n.operation=op
        for i,v in enumerate([a,b]):
            if v is None:continue
            if isinstance(v,(float,int,tuple)):n.inputs[i].default_value=v
            else:link(v,n.inputs[i])
        return n.outputs[1 if op=='LENGTH' else 0]
    coord=add('TexCoord',-1460,120).outputs[0]
    c=math2('SUBTRACT',coord,(.5,.5,.10),-1260,472,True)
    e=math2('MULTIPLY',c,(2.136,2.126,.772),-1040,515,True)
    d=math2('LENGTH',e,None,-837,559,True)
    xyz=math2('MULTIPLY',coord,(3.96,3.96,2.732),-1230,-71,True)
    drift=add('VectorMath',-1020,-129);drift.operation='ADD';link(xyz,drift.inputs[0])
    noise=add('TexNoise',-777,-102);noise.noise_dimensions='4D'
    noise.inputs['Scale'].default_value=1
    noise.inputs['Detail'].default_value=3
    noise.inputs['Roughness'].default_value=.585
    noise.inputs['Distortion'].default_value=.263
    for k in range(0,732,6):
        off=drift.inputs[1];off.default_value=(-.0162*k,-.203*sin(k*.057),-.193*k);kv(off,'default_value',k)
        w=noise.inputs['W'];w.default_value=.042*k;kv(w,'default_value',k)
    link(drift.outputs[0],noise.inputs[0])
    dose=math2('MULTIPLY_ADD',noise.outputs[0],1.576,-534,-22)
    dose.node.inputs[2].default_value=-.369
    cutoff=math2('SUBTRACT',dose,d,-331,124)
    heat=math2('MAXIMUM',0,cutoff,-96,129)
    ramp=add('ValToRGB',149,-125)
    link(heat,ramp.inputs[0])
    r=ramp.color_ramp
    r.elements[0].color=(.24,.004,.0001,1)
    r.elements.new(.113).color=(1,.077,.003,1)
    r.elements.new(.264).color=(1,.274,.018,1)
    r.elements[1].position=.435;r.elements[1].color=(1,.649,.127,1)
    hot=math2('MULTIPLY',heat,84.9,112,160)
    bs=add('VolumePrincipled',494,314);bs.inputs['Density'].default_value=0
    link(hot,bs.inputs['Emission Strength']);link(ramp.outputs[0],bs.inputs['Emission Color'])
    out=add('OutputMaterial',863,211);link(bs.outputs[0],out.inputs['Volume'])
    return key

def combustion(pos,number):
    key='Жар' if 'Жар' in mats else fireMaterial()
    rig=pivot('Угли '+str(number+1),fx,None,pos)
    co=Factory(fx,'Пламя',parent=rig);co.cube(key,(0,0,.401),.973,.973,1.105);co.finish()
    bed=Factory(fx,'Жаровня',pos)
    for j in range(15):
        a=R(-pi,pi);r=R(.012,.21)
        bed.stone('Горение' if j%3 else 'Антрацит',(r*sin(a),r*cos(a),-.039),(.075,.063,.076),.76,.32)
    bed.finish()
    for k in range(0,724,3):
        rig.rotation_euler.z=.41*sin(k*.14+number)+number*1.26+.21*cos(k/11+number);kv(rig,'rotation_euler',k)
        animate_scale(rig,k,(1,1,R(.798,1.123)))
    spinning_air(fx,'Уголь',75,pos,.31,.006,.97,1,603,sz=.008)
def wind():
    for gi,o in enumerate(flags):
        o.shape_key_add(name='Покой')
        for j in range(3):
            sk=o.shape_key_add(name='Порыв %d'%(j+1))
            for p in sk.data:
                x,y,z=p.co;amount=min(1,abs(z)/1.43)
                p.co.y+=(.08*sin(x*8+z*5+j*2)-.113)*amount*amount
                p.co.z+=.033*sin(x*9+z*4+j)*amount
                p.co.x+=.054*amount*amount*(.79+.28*sin(z*3+j))
            for frame in range(0,620,5):
                sk.value=.5+.465*sin(frame*.185+j*tau/3+gi*.3+.74*sin(frame*.061))
                kv(sk,'value',frame)
    for j,p in enumerate(fires):combustion(p,j)
    for j,o in enumerate(lamps):
        height=o.data.energy
        for k in range(-1,618,5):
            o.data.energy=height*(R(.643,1.168) if 'Огонь' in o.name else (.862+.135*sin(j*1.4+k*.067)))
            kv(o.data,'energy',k)
