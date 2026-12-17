"""Rada, the unarmed radio operator. One light hood, headphones and a repaired field radio."""
from pathlib import Path
from math import sin,cos,pi,tau
import sys
import people
from people import pieces,ey,ez,frame,at,block,tube,panelset,loop,linen
from people import ball,cord,washer,torus,dome,tape,spot,wear,soft,plateuv

def operator(_role):
    pieces.clear()
    people.body('Runner')
    pieces[:]=[x for x in pieces if x.surface!='Badge' and x.title not in ('Крепление','Бахрома')]
    for p in pieces:
        if p.surface=='Pine':p.surface='Duck' if p.module=='Hips' else 'Turquoise'
        if p.surface=='Mile':p.surface='Leather'
        if p.surface=='Kerchief':p.surface='Broadcast'
    for bone in ('LeftArm','RightArm'):
        ball(bone,'Turquoise','Окат рукава',(0,.024,0),(.081,.084,.082),n=22,h=14,tex=linen)
        for i in (0,1):
            def ribbon(u,v):
                q=loop(u)
                w=.064+.0012*sin(9*q+7*v)
                return w*sin(q),.115+i*.036+.030*v+.004*sin(3*q),w*cos(q)
            panelset(bone,'Leather' if i else 'Broadcast','Усиление шва',ribbon,24,4,tape,None,double=True)
    def cape(u,v):
        q=loop(u)
        sweep=sin(q)
        rise=cos(q)
        t=.008*sin(10*q+v*6)+.003*cos(14*q-5*v)
        w=.106+.104*v+t
        d=.121+.070*v+t
        return w*sweep,-.243+.144*v+.016*sin(q*3+4*v)+.041*rise**2*v,.012+d*rise
    panelset('Spine3','Broadcast','Горжетка',cape,40,15,linen,'Duck',.003,[.20,.7],True)
    tube('Spine3','Leather','Обшивка воротника',lambda t:cape(t,.992),.0039,46,5,ey,tape)
    head='Head'
    # Cloth headband, brass cans, two rubber isolation rings and condenser mic.
    for side in (-1,1):
        a=frame((side,.008,.09),ez)
        pos=(side*.119,.012,-.001)
        washer(head,'Rubber','Амбушюр',pos,a,.068,.036,tape,36)
        cup=at(pos,a,0,0,.023)
        washer(head,'Iron','Бакелит',cup,a,.059,.035,spot,32)
        torus(head,'Brass','Латунный обод',at(cup,a,0,0,.015),a,.052,.0062,28,7)
        dome(head,'Leather','Кожаная вставка',at(cup,a,0,0,.016),a,.044,.012,22,6)
        torus(head,'Brass','Алюминиевая кромка',at(cup,a,0,0,.028),a,.022,.0023,24,6)
        for i in range(4):
            q=tau*i/4+pi*.25
            dome(head,'Steel','Винт',at(cup,a,.034*cos(q),.034*sin(q),.025),a,.0033,.0031,9,3)
        for z in [-.029,.029]:
            cord(head,'Iron','Тяга',at(cup,a,z,-.014,.011),(.127*side,-.093,z),.0031,ez,tape)
        block(head,'Brass','Ползунок',(.13*side,-.085,0),(.069,.020,.012),.24,a,plateuv)
    tube(head,'Leather','Обод наушников',lambda t:(.137*cos(pi*t),-.075-.091*sin(pi*t),.006),.012,42,9,ez,wear)
    tube(head,'Rubber','Штанга микрофона',lambda t:(.164-.133*t*t,.046+.025*sin(t*pi*.84),.036+.139*sin(t*pi*.5)),.0044,26,9,ey,tape)
    ball(head,'Soot','Ветрозащита',(.029,.059,.174),(.021,.014,.017),n=18,h=9,tex=tape)
    # Compact battery pack and tuning dial clipped to the shoulder strap.
    k='Spine3'
    a=frame((-.28,0,1))
    pos=(-.093,.046,.183)
    block(k,'Rubber','Приёмник',pos,(.093,.159,.057),.23,a,tape)
    block(k,'Iron','Прижимная рамка',at(pos,a,0,-.042,.030),(.088,.055,.008),.20,a,plateuv)
    block(k,'Amber','Шкала',at(pos,a,0,-.042,.035),(.065,.026,.008),.11,a,soft)
    for digit,x in zip('887',[-.021,-.004,.019]):
        for j in range(3 if digit=='8' else 1):
            block(k,'Soot','Частота',at(pos,a,x,-.051+.009*j,.040),(.009,.002,.002),.08,a,spot,n=5)
        for j in [-1,1] if digit=='8' else [1]:
            block(k,'Soot','Частота',at(pos,a,x+j*.005,-.042,.040),(.002,.018,.002),.08,a,spot,n=5)
    block(k,'Soot','Точка',at(pos,a,.008,-.034,.041),(.003,.003,.001),.09,a,spot,n=5)
    for i in range(5):
        block(k,'Soot','Решётка',at(pos,a,0,.015+i*.009,.030),(.067,.004,.006),.21,a,tape)
    for i in (-1,1):
        washer(k,'Brass','Головка',at(pos,a,.033*i,-.001,.031),a,.011,.009,spot,16)
    cord(k,'Rubber','Антенна',at(pos,a,-.034,-.065,.002),(-.187,-.319,.100),.0034,ez,tape)
    tube(k,'Soot','Провод',lambda u:(-.099+.074*u,.124+.082*sin(u*pi)-.022*u+.009*sin(tau*12*u),.183+.008*cos(tau*12*u)-.011*u),.003,96,6,ez,tape)
    b=frame((.32,0,1))
    pocket=(.106,.079,.153)
    block(k,'Leather','Карман для письма',pocket,(.094,.101,.045),.18,b,tape)
    block(k,'Dune','Письмо',at(pocket,b,0,-.051,.016),(.071,.041,.006),.08,b,soft)
    block(k,'Leather','Отворот',at(pocket,b,0,-.014,.023),(.093,.044,.008),.16,b,tape)
    dome(k,'Brass','Кнопка',at(pocket,b,0,-.011,.031),b,.007,.003,12,4)
    block(k,'Rubber','Разъём',(-.025,.105,.175),(.021,.034,.041),.17,frame(ez),tape)
    return pieces

def write(path):
    people.write_rmc(path,('Rada',),operator)
if __name__=='__main__':
    write(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'build/2-RedMile/Gear/Radio.rmc')
