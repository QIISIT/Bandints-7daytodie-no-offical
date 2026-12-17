"""Red Mile wearable kit. Build the same UV surfaces for Blender and the in-game mesh loader.
The drafting coordinate system is right on the drawing, down along the arm, toward the observer.
Dimensions are in metres. No character or weapon meshes are baked into this file.
"""
from dataclasses import dataclass, field
from math import sin, cos, pi, sqrt, copysign
from pathlib import Path
from collections import defaultdict
import struct, sys
tau=2*pi
root=Path(__file__).resolve().parent
def add(a,b):return tuple(i+j for i,j in zip(a,b))
def sub(a,b):return tuple(i-j for i,j in zip(a,b))
def mul(a,k):return tuple(i*k for i in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return mul(a,1/max(1e-10,sqrt(dot(a,a))))
def mix(a,b,t):return a+(b-a)*t
def clamp(x):return min(1,max(0,x))
def cubic(x):x=clamp(x);return x*x*(3-2*x)
def sgn(x):return -1 if x<0 else 1
ex,ey,ez=(1,0,0),(0,1,0),(0,0,1)
@dataclass
class Panel:
    module:str
    surface:str
    title:str
    verts:list=field(default_factory=list)
    faces:list=field(default_factory=list)
pieces=[]
distant=False
def grid(module,surface,title,w,h,shape,uv=lambda u,v:(u,1-v),flip=False,double=False):
    if distant:
        # Re-evaluate the parametric surface at a coarser pitch. Preserve all
        # endpoints and UV seams, including on curved garments.
        if title in ('Звено','Зубец молнии','Протектор','Шнуровка','Крючок шнурка','Закрепка',
                     'Завальцованный край','Медная заклёпка','Борт шайбы','Рамка пряжки',
                     'Подрубка','Люверс','Сверло','Нить','Строчка') or title.endswith(' / кант'):
            return None
        def dim(n):
            if n<=3:return n
            if n<=7:return 3
            if n<=13:return 4
            if n<=19:return 6
            return 2*max(4,round(n*.163))
        w,h=dim(w),dim(h)
        surface={'Rubber':'Soot','Smoke':'Soot','Steel':'Iron'}.get(surface,surface)
    item=Panel(module,surface,title)
    for j in range(h+1):
        for i in range(w+1):
            u=i/w;v=j/h
            item.verts.append(tuple(shape(u,v))+tuple(uv(u,v)))
            if i and j:
                d=j*(w+1)+i
                a,b,c=d-w-2,d-w-1,d-1
                item.faces.extend([(a,d,b),(a,c,d)] if flip else [(a,b,d),(a,d,c)])
    if double:
        k=len(item.verts)
        item.verts+=item.verts[:]
        item.faces.extend([tuple(n+k for n in f[::-1]) for f in item.faces[:]])
    if distant and surface not in ('Amber','Badge','Mile'):
        v=item.verts
        if all(max(row[j] for row in v)-min(row[j] for row in v)<.035 for j in range(3)):return None
    pieces.append(item)
    return item
def frame(n,across=ex):
    n=norm(n)
    across=norm(sub(across,mul(n,dot(across,n))))
    return across,cross(n,across),n
def at(p,axes,x,y,z):
    return add(add(p,mul(axes[0],x)),add(mul(axes[1],y),mul(axes[2],z)))
def spot(u,v):return .872+.044*u,.812+.062*v
def trim(u,v):return .28+.68*u,.96-.054*v
def tube(mod,mat,title,f,r,n=24,sides=6,guide=ez,tex=trim):
    def surface(u,v):
        slope=norm(sub(f(min(1,u+.0002)),f(max(0,u-.0002))))
        g=guide(u) if callable(guide) else guide
        b=norm(cross(slope,g))
        a=cross(b,slope)
        rad=r(u) if callable(r) else r
        return add(f(u),mul(add(mul(a,cos(tau*v)),mul(b,sin(tau*v))),rad))
    grid(mod,mat,title,n,sides,surface,tex,flip=True)
def torus(mod,mat,title,p,A,r,s,N=16,K=6,dy=1):
    def shape(u,v):return at(p,A,(r+s*cos(tau*v))*cos(tau*u),(r+s*cos(tau*v))*sin(tau*u)*dy,s*sin(tau*v))
    grid(mod,mat,title,N,K,shape,spot)
def dome(mod,mat,title,p,A,r,h,N=14,K=4,uv=spot):
    def shape(u,v):
        a=v*1.566
        return at(p,A,r*cos(a)*cos(tau*u),r*cos(a)*sin(tau*u),h*sin(a))
    grid(mod,mat,title,N,K,shape,uv)
def ribbon(mod,mat,title,path,width,n=10,m=2,tex=lambda u,v:(v,1-u),double=False):
    def shape(u,v):
        t=norm(sub(path(min(1,v+.0001)),path(max(0,v-.0001))))
        a=norm(cross(t,ez))
        return add(path(v),add(mul(a,(width(v) if callable(width) else width)*(u-.5)),(0,0,.0011*sin(u*pi))))
    grid(mod,mat,title,m,n,shape,tex,double=double)
def capsulePlate(mod,mat,title,top,bottom,wx,wy,uv):
    grid(mod,mat,title,wx,wy,top,uv)
    grid(mod,'Soot',title+' / обратная сторона',wx,wy,bottom,uv,flip=True)
    for edge,length,side in [(lambda u:(u,0),wx,0),(lambda u:(1,u),wy,1),(lambda u:(1-u,1),wx,2),(lambda u:(0,1-u),wy,3)]:
        def wall(u,v):
            a,b=edge(u)
            return add(mul(bottom(a,b),1-v),mul(top(a,b),v))
        grid(mod,'Steel' if mod=='Shell' else 'Soot',title+' / торец '+str(side+1),length,1,wall,trim)
# Upper sleeve. The back seam closes under the arm.
def layer(t,v):
    y=.002+.244*v+.004*sin(t*3+2*v)+.0018*sin(t*7+v*6)
    # Compress the folds near the tie, leave a turned hem on each end.
    h=max(0,sin(pi*v))**.5
    ridge=.0029*sin(29*v+sin(2*t)*1.9+sin(t*6)*.45)+.0022*sin(48*v+t*3)+.0016*cos(7*t+6*v)
    r=.0965+.006*sin(pi*v)-.016*v + ridge*h
    r+=.0019*cos(t*12+v*4)*h+.002*(1-cubic(v/.08))+.002*(1-cubic((1-v)/.10))
    r-=.014*cubic((.155-v)/.155)
    r-=.005*cubic((v-.9)/.10)
    return r,y
def wrap(t,r,y):
    # Around the inner arm reduce bulk where it could meet the torso.
    return r*sin(t),y,r*cos(t)*(1-.18*clamp(-cos(t)))
def cuff(u,v):
    t=(u-.5)*tau
    r,y=layer(t,v)
    return wrap(t,r,y)
def sleeve():
    grid("Sleeve","Camo","Рипстоп / рукав",36,23,cuff,lambda u,v:(u,1-v))
    for v in [0,1]:
        tube("Sleeve","Camo","Подрубка",lambda u:cuff(u,v),.0024,36,5,guide=ey)
    # Rounded cloth shoulder, turned in at the joint. The pauldron sits on this padding.
    def ball(u,v):
        t=(u-.5)*tau;a=(1-v)*1.5699
        return wrap(t,(.098+.002*sin(5*t+v*4))*cos(a),-.081*sin(a)+.034*v**5)
    grid("Sleeve","Camo","Подкладка плеча",36,9,ball,lambda u,v:(u,.36-.35*v))
    tube("Sleeve","Camo","Край подкладки",lambda u:ball(u,.98),.0027,36,5,guide=ey)
    # A curved, reinforcing seam up the outside of the sleeve.
    for t in [-1.17,1.18]:
        tube("Sleeve","Camo","Кант",lambda v:cuff(t/tau+.5+.012*sin(4*v),v),.0015,18,4,
             guide=lambda u:(sin(t),0,cos(t)))
def wrap_cloth():
    def band(u,v):
        t=(u-.5)*tau
        y=.151+.073*v+.009*sin(t*1.8+.56)+.003*cos(5*t-v*1.4)
        r=.105-.008*v+.0037*cos(10*v+sin(t*3))+.0017*sin(29*v+cos(4*t))+.0015*sin(6*t+v)
        return wrap(t,r,y)
    def band2(u,v):
        t=(u-.5)*tau
        y=.164+.041*v+.014*sin(t+.35)+.004*sin(4*t-v*1.2)
        r=.108-.004*v+.0031*cos(7*v+sin(t*3))+.0013*sin(v*17+t*2.5)
        return wrap(t,r,y)
    grid("Tie","Kerchief","Платок / нижний оборот",38,8,band,lambda u,v:(u,1-.49*v),double=True)
    grid("Tie","Kerchief","Платок / верхний оборот",36,6,band2,lambda u,v:(u,.32-.32*v),double=True)
    for j in [0,1]:
        def tail(u,v):
            x=-.033+.032*(u-.5)*(1-.5*v)+.033*j+(-.047 if j==0 else .021)*v
            y=.184+(.097 if j==0 else .066)*v+.008*(u-.5)+.004*sin(u*18)*(v**4)
            z=.109+.004*sin(u*8+v)+.006*j+.017*v+.006*sin(6*v)
            return x,y,z
        grid("Knot","Kerchief","Хвост узла",5,7,tail,lambda u,v:(.34+.13*u,.38-.38*v),double=True)
        for i in range(4):
            u=.13+.21*i
            x,y,z=tail(u,1)
            tube("Knot","Kerchief","Свободная нить",lambda t:(x+.0013*sin(t*4)+t*.002,y+t*(.004+.005*abs(sin(11*i+j))),z+.002*t),.00055,3,3)
    p=(-.012,.191,.11)
    def knot(u,v):
        t=pi*(.001+.998*v)
        return add(p,(.031*sin(t)*cos(tau*u),.021*cos(t),.019*sin(t)*sin(tau*u)))
    grid("Knot","Kerchief","Узел",14,8,knot,lambda u,v:(.33*u,.4-.35*v))
def badge(mod,center,w,rotation=0,bend=.0055):
    # The outline is identical to the stitched octagon in surfaces.cpp.
    h=w*1.6
    def badge_xyz(x,y,depth=0):
        a=x*w;b=y*h
        return add(center,(a*cos(rotation)-b*sin(rotation),a*sin(rotation)+b*cos(rotation),depth-bend*4*x*x+.00082*sin(y*pi*1.3)))
    def uv(u,v):
        cut=max(0,.175-1.6*min(v,1-v))
        return mix(cut,1-cut,u),1-v
    def top(u,v):
        x,y=uv(u,v)
        return badge_xyz(x-.5,.5-y)
    def bottom(u,v):return add(top(u,v),(0,0,-.004))
    capsulePlate(mod,"Badge","Шеврон / Красная миля",top,bottom,10,18,uv)
    eye=badge_xyz(0,-.5+.118/1.6,.0005)
    A=frame(ez)
    dome(mod,"Soot","Люверс / тень",eye,A,.066*w,.00045,12,2)
    torus(mod,"Brass","Люверс",add(eye,(0,0,.001)),A,.059*w,.015*w,18,6)
    bar=lambda u:badge_xyz(.004*sin(pi*u),-.565+.142*u,.0055*sin(pi*u)+.00055)
    tube(mod,"Brass","Скоба",bar,.00128,8,6,guide=ex)
def plate_pos(u,v,depth=0):
    x=u*2-1
    rim=clamp((abs(x)-.69)/.31)
    bevel=(rim**2)*(clamp(1-v*4)**2-clamp(v*4-3)**2)*.024
    angle=x*(1.017+.139*sin(pi*v)-.156*cubic((.35-v)/.35))
    y=-.070+.249*v+.029*x*x-.057*x*x*v+.008*cos(2*pi*x)*v**6+bevel
    r=.149+.0147*sin(v*pi)-.025*v-.015*cubic((.25-v)/.25)+depth
    r+=.0005*cos(9*angle+3*v)+.0013*sin(2.25*angle+7*v)
    return wrap(angle,r,y)
def plate():
    mod="Shell"
    capsulePlate(mod,"Mile","Дверца / эмаль",plate_pos,lambda u,v:plate_pos(u,v,-.006),24,14,lambda u,v:(u,1-v))
    for j in (0,1):
        tube(mod,"Steel","Завальцованный край",lambda u:plate_pos(u,j,-.0021),.0037,24,6,guide=ey)
        tube(mod,"Steel","Боковой кант",lambda u:plate_pos(j,u,-.0023),.0033,14,6)
    for u,v in ((.089,.155),(.911,.155),(.24,.076),(.76,.076),(.117,.80),(.883,.80),(.32,.92),(.68,.92)):
        p=plate_pos(u,v)
        a=sub(plate_pos(u+.001,v),plate_pos(u-.001,v));b=sub(plate_pos(u,v+.001),plate_pos(u,v-.001))
        A=frame(cross(a,b),norm(a))
        dome(mod,"Soot","Подложка",at(p,A,0,0,-.0005),A,.0125,.0032,12,2)
        torus(mod,"Steel","Борт шайбы",at(p,A,0,0,.0016),A,.0095,.0015,12,5)
        dome(mod,"Brass","Медная заклёпка",at(p,A,0,0,.0016),A,.0089,.0055,12,4)
        tube(mod,"Soot","Клеймо",lambda q:at(p,A,(q-.5)*.011,.001*cos(pi*q),.0072-.0029*(q-.5)**2),.00072,4,3)
    for i in (-1,1):
        # Short straps disappear under the upper lip of the pauldron.
        def webbing(u,v):
            a=i*(.50+.075*v)+.322*(u-.5)*(1-.19*cubic((v-.92)/.08))
            return wrap(a,.117+.006*sin(4*v)+.002*cos(v*8),.115+.131*v+.008*(u-.5)*i-.004*abs(u-.5)*cubic((v-.90)/.10))
        grid(mod,"Leather","Язычок подвеса",5,7,webbing,lambda u,v:(.12+.86*v,1-u),double=True)
        q=webbing(.5,.86)
        A=frame((sin(i*.6),0,cos(i*.6)))
        dome(mod,"Steel","Стопор",q,A,.005,.003,10,3)
    # Very dark backing seals the space between the bent sheet and the sleeve.
    for i in [0,1]:
        def lining(u,v):
            q=plate_pos(u,i,-.0058)
            dest=(q[0]*.63,q[1]+(.032 if not i else -.009),q[2]*.61)
            return add(mul(q,1-v),mul(dest,v))
        grid(mod,'Soot',"Подбой",18,3,lining,lambda u,v:(.18+.24*u,1-v),double=True)
def chest_pos(x,y,raise_by=0):
    z=.204-.99*x*x-.05*y+.006*cos(13*y-.9)+raise_by
    return x,y,z
def tc(name,p,d):
    A=frame((2*p[0],.05,1))
    dome("Rig","Brass",name,p,A,d,.003,10,3)
def buckle(mod,p,A,size=.052):
    a=size*.5;b=size*.33
    def loop(t):
        u=t*tau
        return at(p,A,a*copysign(abs(cos(u))**.42,cos(u)),b*copysign(abs(sin(u))**.42,sin(u)),0)
    tube(mod,'Brass',"Рамка пряжки",loop,.00315,24,6,guide=A[2])
    tube(mod,'Brass',"Язычок пряжки",lambda t:at(p,A,0,(t*2-1)*b,.0029*sin(pi*t)),.0023,6,5,guide=A[2])
def vest():
    # Chest origin is Spine3. Both upper corners turn into the existing shoulder straps.
    def apron(u,v):
        x=(u-.5)*(.35-.090*cubic((.34-v)/.34)-.022*cubic((v-.89)/.11))
        y=-.079+.301*v+.006*sin(u*tau+v)+.008*abs(u-.5)
        return chest_pos(x,y,-.004+.003*cos(v*27+sin(u*5)))
    def lining(u,v):return add(apron(u,v),(0,0,-.038))
    capsulePlate("Rig","Camo","Бронежилет / основа",apron,lining,16,14,lambda u,v:(.02+.96*u,1-v))
    for sign in [-1,1]:
        def curve(t):
            return chest_pos(sign*(.096+.060*((1-t)**1.16)),-.162+.241*t,.023-.164*cubic((.356-t)/.356)-.033*cubic((t-.799)/.20))
        ribbon("Rig","Leather","Плечевая стропа",curve,.048,15,5,lambda u,v:(.496*v,1-u))
        buckle("Rig",add(curve(.519),(0,0,.006)),frame((.22*sign,0,1)))
        tc("Кнопка",add(curve(.732),(0,0,.003)),.006)
    for i in range(6):
        def webbing(u,v):
            x=(u-.5)*(.314-.107*cubic((2.9-i)/2.9))
            y=-.045+.044*i+v*.036+.006*cos(u*tau+i*.4)
            return chest_pos(x,y,.003+.0051*abs(sin(tau*3*u))+.0037*sin(pi*v))
        uv=lambda u,v:(u,.070*(i%3)+.21*v+.028)
        grid("Rig","Camo","Лента "+str(i+1),30,3,webbing,uv,double=True)
        for j in range(1,6):
            a=j/6
            tube("Rig","Leather","Закрепка",lambda u:add(webbing(a,u),(0,0,.00125)),.0014,3,4,tex=lambda u,v:(.03+.14*u,.38+.07*v))
    for sub in range(3):
        x=(sub-1)*.105
        def holder(u,v):
            X=x+.092*(u-.5)*(1-.1*abs(2*v-1)**5)
            Y=.145+v*.090+.003*sin(3*u+sub)
            return chest_pos(X,Y,.034+.005*sin(2.86*u)+.0016*cos(u*17))
        def back(u,v):
            return add(holder(u,v),(0,0,-.044))
        capsulePlate('Pocket','Camo','Резерв / подсумок',holder,back,7,6,lambda u,v:(.08+sub*.25+.23*u,1-v*.333))
        def tab(u,v):
            q=holder(u,v*.49)
            return add(q,(0,-.009,.004+.004*sin(v*pi)))
        grid('Pocket','Leather','Клапан',8,5,tab,lambda u,v:(.02+.345*u,1-v),double=True)
        for e in (0,1):
            tube('Pocket','Soot','Рант',lambda t:holder(e,t),.0020,7,5)
        p=add(tab(.5,.62),(0,0,.001))
        dome('Pocket','Brass','Кнопка',p,frame((x*2,0,1)),.0065,.003,10,3)
    badge("Label",(.079,.076,.223),.080,-.084,.005)
def token(mod,p,r,roll,tilt):
    facing=norm((tilt,.14,1))
    A=frame(facing,(cos(roll),sin(roll),0))
    def face(u,v):
        a=tau*u;d=v*.999+.001
        return at(p,A,r*cos(a)*d,r*sin(a)*d,.00055*(1-d**4))
    grid(mod,"Brass","Жетон / штамп",24,4,face,lambda u,v:(.5+.50*v*cos(tau*u),.5-.50*v*sin(tau*u)),flip=True,double=True)
    torus(mod,"Brass","Гурт",p,A,r,.00175,22,5)
    torus(mod,"Brass","Ушко",at(p,A,0,-r-.002,0),A,.0048,.0013,10,5,dy=1.1)
def chain():
    # Distinct silhouettes, stamped brass toll tokens, the longest stroke in the centre.
    tube('Cash','Brass','Петля цепочки',lambda u:(-.129+.054*u,-.043-.004*sin(pi*u),.214+.014*sin(pi*u)),.0026,10,6)
    for j in range(3):
        x=(-.12,-.077,-.035)[j]
        y=(.064,.118,.094)[j]
        z=(.231,.253,.235)[j]
        r=(.023,.026,.020)[j]
        p=(x,y,z)
        token('Cash',p,r,(.14,-.22,.23)[j],(-.36,.03,.18)[j])
        top=(-.118+.015*j,-.042,.226)
        end=(x,y-r-.003,z)
        def path(v):
            return add(add(mul(top,1-v),mul(end,v)),(.011*(1-j)*sin(pi*v),.01*sin(pi*v),.009*sin(pi*v)))
        n=(11,17,15)[j]
        for k in range(n):
            pos=path(k/(n-1))
            t=norm(sub(path((k+1)/(n-1)),path((k-1)/(n-1))))
            normal=norm((.76 if k%2 else -.23,.02,.91))
            A=frame(normal,norm(cross(t,normal)))
            torus('Cash','Brass','Звено',pos,A,.00312,.00106,10,5,dy=1.99)
def bandolier():
    mod='Sling'
    def strap(t):
        x=-.138+.28*t
        y=-.112+.368*t
        z=.187-.72*x*x-.013*sin(pi*t)-.046*cubic((.106-t)/.106)-.055*cubic((t-.905)/.095)
        return (x,y,z+.030*sin(pi*t))
    # A doubled, stitched diagonal sling and a folded canvas pouch.
    def face(u,t):
        a=strap(t)
        return add(a,((u-.5)*.037,-(u-.5)*.027,.002*sin(pi*u)+.0015*sin(7*pi*t)))
    grid(mod,'Leather','Кожаная перевязь',6,25,face,lambda u,v:(.03+.96*v,1-u),double=True)
    for u in [0,1]:
        tube(mod,'Soot','Кант ремня',lambda t:face(u,t),.00235,25,4)
    A=frame((-.12,0,1),(.82,-.58,0))
    buckle(mod,add(strap(.331),(0,0,.004)),A,.061)
    for i in range(3):
        t=.41+i*.047
        dome(mod,'Steel','Шпенёк',add(strap(t),(0,0,.003)),A,.0041,.0025,10,3)
    p=add(strap(.69),(0,0,.013))
    A=frame((.11,0,1),(.87,-.51,0))
    def panel(u,v):
        s=(u-.5)*2;t=(v-.5)*2
        return at(p,A,.048*s*(1-.10*t**6),.065*t*(1-.07*s**6),.023-.005*s*s-.004*t*t+.00113*sin(u*16+v))
    def rear(u,v):return add(panel(u,v),(0,0,-.035))
    capsulePlate(mod,'Camo','Подсумок',panel,rear,8,8,lambda u,v:(.25+.31*u,.99-.42*v))
    def flap(u,v):
        return at(p,A,(u-.5)*.101,(v-.99)*.067,.023+.010*sin(pi*v*.83)-.004*(2*u-1)**2)
    grid(mod,'Leather','Клапан подсумка',8,7,flap,lambda u,v:(.035+.304*u,1-v),double=True)
    dome(mod,'Brass','Пуговица',add(flap(.5,.78),(0,0,.0005)),A,.0071,.0042,12,3)
def neckerchief():
    # Sits over the collar on Spine3. The character's face, glasses and helmet remain visible.
    mod='Scarf'
    def folded(u,v):
        a=(u-.5)*tau
        front=clamp(cos(a))
        ridge=sin(v*19+sin(2*a+1)*1.38+.51*cos(a*5))
        radius=.107+.027*v+.019*front+.0048*ridge+.0028*cos(a*6+v*7)
        x=radius*sin(a)
        y=-.181+.114*v+.122*v*front**5+.014*cos(3*a+1)+.005*sin(6*a+v*3)
        z=.022+radius*cos(a)+front**1.5*(.012+.046*v)+.009*front*sin(3*a+v*4)
        return x,y,z
    grid(mod,'ScarfMap','Косынка / складки',40,16,folded,lambda u,v:(u,1-v),double=True)
    for t in [0,1]:
        tube(mod,'ScarfMap','Подогнутый край',lambda u:folded(u,t),.003,40,5,guide=ey)
    for j in (0,1):
        def top(u,v):
            x,y,z=folded(u,j)
            return (x*(1-.38*v),y+.016*v*(1-2*j),z*(1-.48*v))
        grid(mod,"ScarfMap","Отворот",36,2,top,lambda u,v:(u,.2*v),double=True)

# Each tuple is (arm fit, camouflage, left, right, chest pieces).  A module always
# draws from the same UVs in all kits; the baking process batches by material/bone.
profiles={
'Runner':('Light','Pine','Sleeve Mark','Sleeve Tie Knot','Sling Scarf'),
'Bruiser':('Heavy','Cinder','Sleeve Mark','Sleeve Shell','Sling'),
'Lookout':('Medium','Pine','Sleeve Mark','Sleeve Tie Knot','Sling Scarf'),
'Breacher':('Heavy','Pine','Sleeve Shell','Sleeve Mark Tie','Sling'),
'Marksman':('Light','Dune','Sleeve Mark','Sleeve Tie','Sling Scarf'),
'Cashier':('Boss','Cinder','Sleeve Shell','Sleeve Shell','Rig Label Cash Scarf Pocket'),
'RoadCaptain':('Heavy','Cinder','Sleeve Shell','Sleeve Tie Knot','Rig Label Scarf Pocket'),
'Sentry':('Light','Dune','Sleeve Mark Tie','Sleeve Tie Knot','Sling Scarf')}
def fit_position(fit,mod,pos):
    x,y,z=pos
    if mod=='Sling':return x,y,z*(.961 if fit in ('Light','Medium') else 1.072)
    if mod=='Scarf':
        if fit in ('Light','Medium'):return x,y,z*.99+.007*cubic(z/.11)
        return x,-.151+(y+.151)*.585,z*1.071+.019*cubic((y+.145)/.045)*cubic(z/.138)
    if mod in ('Rig','Label','Cash','Pocket'):
        return (x,y,z*(.91 if fit=="Heavy" else 1))
    if mod=="Shell":return (x,y,z)
    t=cubic((y-.065)/.15)
    fx,fz,lower={'Light':(.70,.69,.66),'Medium':(1.04,1.15,.72),
                 'Heavy':(1.10,1.44,.96),'Boss':(1.08,1.31,.97)}[fit]
    if mod in ('Mark','Knot'):
        xx=1 if fit not in ('Light','Medium') else .94
        x*=xx
    else:x*=mix(fx,lower,t)
    z*=mix(fz,lower,t)
    return (x,y,z)
def make():
    pieces.clear()
    sleeve();wrap_cloth()
    badge("Mark",(0,.083,.112),.073,.031,.0065)
    plate();vest();chain();bandolier();neckerchief()
    # Tuck both hems under the outfit; no visible open tubes when an elbow is bent.
    for edge in (0,1):
        def turned(u,v):
            x,y,z=cuff(u,edge)
            k=1-.54*v
            return x*k,y+.014*sin(pi*v)*(-1 if edge else 1),z*k
        grid("Sleeve","Camo","Подгиб",32,3,turned,lambda u,v:(u,.05*v),flip=edge==0,double=True)
    return pieces
def outfit(role):
    fit,color,left,right,chest=profiles[role]
    for index,modules in enumerate([left,right,chest]):
        for p in pieces:
            if p.module not in modules.split():continue
            tex=color if p.surface=="Camo" else p.surface
            if p.surface=='ScarfMap':tex=color if role in ('Marksman','Sentry','Cashier','RoadCaptain') else 'Kerchief'
            if p.module=='Sling' and p.surface=='Steel' and 'торец' in p.title:tex='Soot'
            item=Panel(p.module,tex,p.title,[],p.faces)
            for x,y,z,u,v in p.verts:
                item.verts.append((*fit_position(fit,p.module,(x,y,z)),u,v))
            yield index,item
def batches(role):
    groups=defaultdict(list)
    for index,p in outfit(role):
        groups[index,p.surface].append(p)
    for (index,surface),items in groups.items():
        verts=[];faces=[]
        for p in items:
            k=len(verts)
            verts.extend(p.verts)
            faces.extend([(i+k,j+k,n+k) for i,j,n in p.faces])
        yield index,surface,verts,faces
def bake(file):
    make()
    file.parent.mkdir(parents=True,exist_ok=True)
    with open(file,'wb') as storage:
        storage.write(b"RMG3")
        def pack(fmt,*values): storage.write(struct.pack('<'+fmt,*values))
        def key(t): v=t.encode('ascii');pack('B',len(v));storage.write(v)
        pack('B',len(profiles))
        for role in profiles:
            key('rm'+role)
            parts=list(batches(role))
            pack('B',len(parts))
            for slot,surface,verts,faces in parts:
                assert 0<len(verts)<65534 and 0<len(faces)<50000
                pack('B',slot);key(surface)
                pack('HH',len(verts),len(faces))
                for x,y,z,u,v in verts:
                    assert abs(x)<.4 and abs(y)<.45 and abs(z)<.4 and -.001<=u<=1.001 and -.001<=v<=1.001
                    pack('5f',-x,-y,z,u,v)
                for f in faces:
                    assert len(set(f))==3 and min(f)>=0 and max(f)<len(verts)
                    pack('HHH',*f)
            print(role,len(parts),"calls,",sum(len(g[-1]) for g in parts),"triangles")
    print(file.name,file.stat().st_size)
if __name__=="__main__":bake(Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'build/2-RedMile/Gear/RoadKit.rmg')
