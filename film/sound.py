"""RED MILE    /    88.7
Stereo score and foley for the short film. All sounds are synthesized here.
48 kHz gives exactly 2000 samples per frame. Requires only NumPy.
"""
from pathlib import Path
import math, wave
import numpy as np
from numpy import pi, sin, cos, exp
rng=np.random.default_rng(1707)
U=rng.uniform
sr=48000
n=30*sr
tau=2*pi
def times(d):return np.arange(round(d*sr))/sr
def at(k):return (k-1)/24
def note(i):return 440.*2**((i-69)/12)
def phasor(f):return np.cumsum(f)*(tau/sr)
def hz(t,f,p=0):return sin(t*(tau*f)+p)
def fade(t,a,b):return np.clip((t-a)/(b-a),0,1)
def env(t,att,dec):return fade(t,0,att)*np.exp(-t/dec)*fade(t,t[-1],max(t[-1]*.88,t[-1]-.078))
def rms(sig):return np.sqrt(np.mean(sig**2))
def norm(sig):return sig/max(1.e-8,rms(sig))
def spectral(s,weights):
    size=1<<((len(s)-1).bit_length())
    fr=np.fft.rfftfreq(size,1/sr)
    return np.fft.irfft(np.fft.rfft(s,n=size)*weights(fr),n=size)[:len(s)]
def noise(t,low,hi,roll=0.):
    def shape(fr):
        return (1/np.sqrt((1+(low/(fr+.01))**6)*(1+(fr/hi)**8)))*((fr+1)/1000)**(-roll)
    return norm(spectral(rng.standard_normal(len(t)),shape))
def convolution(x,h):
    z=1<<((len(x)+len(h)-2).bit_length())
    return np.fft.irfft(np.fft.rfft(x,n=z)*np.fft.rfft(h,n=z),n=z)[:len(x)]
music,foley,space,rtr=[np.zeros((2,n)) for i in range(4)]
def emit(track,start,sound,g=1,pan=0,wet=0):
    a=round(start*sr);skip=max(0,-a);a=max(0,a)
    b=min(n,a+len(sound)-skip)
    if b<=a:return
    u=sound[skip:skip+b-a]*(.707107*g)
    pair=np.sqrt([1-pan,1+pan])[:,None]*u[None,:]
    track[:,a:b]+=pair
    if wet:rtr[:,a:b]+=wet*pair
def verb():
    # Diffuse return plus five early reflections off the guard house.
    t=times(1.88)
    for j in [0,1]:
        b=.76*rtr[j]+.24*rtr[1-j]
        impulse=noise(t,83,6390,.48)*env(t,.093,.294)*.0037*fade(t,.039,.044)
        for k,amp in [(.042,.21),(.081,.24),(.153,.12),(.177,.13),(.275,.07)]:
            impulse[round(sr*(k+U(-.009,.011)))]+=amp*([-1,1][rng.integers(2)])
        space[j]+=convolution(b,impulse)
def tick(s,power=1.0,pan=0,base=900):
    # Steel ring and spring, two successive collisions.
    t=times(.49)
    ring=sum(hz(t,base*f*U(.983,1.013))*w*env(t,.00037,.072/f**.44) for f,w in [(1,.46),(1.442,.35),(2.89,.36),(4.118,.38),(7.084,.21)])*.30
    impulse=noise(t,544,13730,.28)*env(t,.0002,.0058)*.22+noise(t,122,1533)*env(t,.00031,.018)*.195
    emit(foley,s,ring+impulse,power,pan,.55)
def rattle(s,g,pan):
    for i in range(5):
        tick(s+.011*i+U(0,.007),g*U(.26,.86),np.clip(pan+U(-.12,.12),-.98,.98),U(1407,2128))
def drum(s,g=1,freq=46,pan=0):
    t=times(1.27)
    core=sin(phasor(freq+89*exp(-t*35)+103*exp(-t*180)))*env(t,.0018,.207)
    skin=hz(t,freq*1.443,.68)*env(t,.004,.235)+hz(t,freq*2.276,.25)*env(t,.003,.121)*.58
    air=noise(t,133,2415,.342)*env(t,.002,.031)
    emit(music,s,np.tanh(1.86*core+.69*skin+air*.355)*.48,g,pan,.49)
def gong(s,f,g,pan):
    t=times(4.25)
    high=sum(hz(t,f*mult*U(.993,1.009),U(-pi,pi))*env(t,.005,2.13/(mult**.62))/mult**.59 for mult in [1,1.74,2.971,4.67,6.831,9.839,15.571,25.61])
    strike=noise(t,182,7655,.41)*env(t,.002,.025)+noise(t,2800,14517)*env(t,.009,.145)*.26
    emit(music,s,.18*np.tanh(high*1.4)+.275*strike,g,pan,1.)
def rush(s,d,g,pan,weight=.4):
    t=times(d+.38)
    profile=fade(t,0,d)**2.39*exp(-np.maximum(t-d,0)/.071)
    breeze=noise(t,77,828,.567)*.27+noise(t,1433,8170,.4)*.074
    line=sin(phasor(63+132*fade(t,0,d)**3-144*fade(t,d,d+.218)))
    emit(space,s-d,(breeze+line*.31*weight)*profile,g,pan,.17)
def shot(k,typ,pan):
    s=at(k)-.0006
    depth,tail,loud={'sentry':(71,.345,1.01),'auto':(83,.198,.778),'smg':(131,.127,.612),'pump':(68,.291,1.129)}[typ]
    depth*=U(.947,1.061)
    t=times(1.96)
    boomy=noise(t,49,347,.401)*env(t,.0028,tail)*.461
    boom=sin(phasor(depth*.71+exp(-35*t)*186))*env(t,.001,tail*.81)*.73
    crack=noise(t,346,12840,.287)*env(t,.00029,.041)*.76+noise(t,1034,14400)*env(t,.0011,.0126)*.51
    shell=noise(t,346,2802,.35)*env(t,.0031,tail*.6)*.46
    a=np.tanh(1.232*(boom+boomy+shell+crack))*.87+crack*.287
    emit(foley,s,a,loud,pan,.635)
    if typ=='pump':
        emit(foley,s+.018,a*.72,.58,pan+.067,.73)
    if typ=='sentry':
        t0=times(.67);h=fade(t0,0,.226)
        near=sin(phasor(1943-1237*h+213*sin(h*4.1)))*env(t0,.019,.093)*.069
        emit(foley,s+.048,near+noise(t0,448,2880)*env(t0,.092,.124)*.211,.97,-.731,.86)
        tick(s+.18,.31,.27,707)
    else:
        tick(s+.046,.51,pan*.8,944)
        t0=s+U(.485,.623)
        for d,g in [(0,.188),(.123,.092),(.189,.064)]:tick(t0+d,g,-.55,U(1641,2230))
    echo=boomy*.62+shell*.53+crack*.24
    for i in range(3):
        emit(space,s+[.119,.255,.381][i]+U(-.026,.022),echo*(.53**i),loud*.44,[-.74,.86,-.61][i],.22)
def steps():
    # Boot impact follows the start of each planted portion of the run cycle.
    for j in range(1,12):
        s=(249+j*7.74)/24
        t=times(.362)
        g=.45+.036*j
        thud=noise(t,78,287,.21)*env(t,.0028,.044)*.366
        grit=noise(t,742,7977,.452)*env(t,.0056,.032)*.112
        rustle=noise(t,587,5383,.137)*env(t,.048,.048)*.123
        p=.17*(-1)**j
        emit(foley,s,thud+grit,g,p,.26)
        emit(foley,s-.073,rustle,g,-p)
        for _ in range(6):
            emit(foley,s+U(.015,.1),grit[:2432],g*U(.06,.29),p+U(-.15,.15),.15)
        rattle(s+.06,.106,p)
def air():
    t=times(30)
    def timing(a):
        return np.interp(t,np.array([0,1,3.96,4.09,6.94,7.15,9.82,10.67,14,16.988,17.02,20.14,20.42,23,24.6,25.2,26,29.9]),a)
    lv=timing([.19,1,.88,.33,.29,.58,.38,.82,1,.88,.17,.11,.59,.5,.8,.93,.29,.02])
    for i in [-1,1]:
        gusts=sin(3.1*t+i)+.33*sin(1.37*t+2*i)
        h=noise(t,89,1900,.72)*.022*(1.24+.49*gusts)+noise(t,28,126)*.046
        h+=noise(t,889,927)*.0035*(1+.42*sin(.832*t+.217*i))
        emit(space,0,h*lv,1,i*.718)
    for s,sec,p in [(0,4.2,-.38),(10.7,3.23,-.68),(20.33,4.9,.449)]:
        t=times(sec)
        warm=noise(t,95,531,.119)*.032+noise(t,510,3148,.5)*.011
        emit(space,s,warm*fade(t,0,.248)*fade(t,sec,sec-.25),1,p)
        for j in range(int(sec*21)):
            q=times(U(.047,.126))
            pop=noise(q,412,13065,.51)*env(q,.00024,U(.003,.015))
            emit(space,s+U(0,sec-.128),pop,U(.007,.051),p+U(-.23,.23))
def radio():
    s=at(97)
    tick(s,.77,-.23,505)
    t=times(3.12)
    tune=np.interp(t,[0,.46,.872,1.274,1.453,1.803,1.951,2.333,3.12],[310,470,970,2171,1741,743,1560,1214,1250])
    mod=sin(phasor(tune+U(-32,32,len(t))+22*hz(t,21)))
    tone=sin(phasor(2580-tune+43*hz(t,14)))
    dial=fade(t,0,.132)*fade(t,2.071,1.645)
    hiss=norm(noise(t,582,4449,.095)*.66+noise(t,4896,6620)*.34)
    gate=.6+.34*hz(t,1.3)+.11*hz(t,6.5)
    static=(.106*hiss+.089*mod+.043*tone)*gate*dial+.031*hiss
    emit(foley,s,np.tanh(1.63*static)*fade(t,3.02,2.798),.82,.021,.19)
    for k in [105,112,118,121,124,128,136,139,142,146]:
        tick(at(k),.313,.23,965)
    # The radio identifies itself with RM in Morse.
    x=at(144)
    for a in ['.-.','--']:
        for token in a:
            d=.045*(1 if token=='.' else 3);u=times(d)
            emit(foley,x,(hz(u,887)+.18*hz(u,1774))*fade(u,0,.007)*fade(u,d,d-.009),.116,-.064,.726)
            x+=d+.045
        x+=.09
def mechanisms():
    for k,g,p in [(192,.493,.17),(209,.236,-.19),(223,.643,.29),(334,.498,.57),(351,.688,-.23),(383,.662,.24),(390,.328,.36),(541,.376,-.118),(559,.562,.123),(575,.781,-.228)]:
        tick(at(k),g,p,552)
        tick(at(k)+.047,g*.59,p,771)
        rattle(at(k)+.118,.147,p)
        rush(at(k)+.002,.274,g*.536,p)
    for k,p in [(415,-.47),(423,.46)]:
        tick(at(k),.97,p,642)
        tick(at(k+2),.862,p,1032)
        tick(at(k+5),.64,p,467)
        t=times(.521)
        snap=noise(t,104,733)*env(t,.005,.048)*.26
        emit(foley,at(k+4),snap,.68,p,.711)
    t=times(1.68)
    squeak=157+31*hz(t,.8)+22*hz(t,3.14)+16*hz(t,13.83)
    opening=(sin(phasor(squeak))*.082+sin(phasor(squeak*2.033))*.050+sin(phasor(squeak*6.117))*.019+noise(t,892,4287,.3)*.025)
    emit(foley,at(431),opening*fade(t,0,.421)*fade(t,1.38,1.026),.926,.21,.472)
    tick(at(462),.489,.113,313)
    rattle(at(465),.28,-.212)
    rattle(at(484),.121,.483)
    tick(at(605),1,-.143,373)
    rattle(at(611),.337,-.618)
    rattle(at(630),.156,-.495)
    rattle(at(686),.126,-.637)
    for k in [9,38,72,191,509,522,544,552,565]:
        rattle(at(k),.063,U(-.5,.5))
def guitar(s,midi,g=1,pan=0,d=1.65,muted=False,bend=0):
    # Coupled wound strings with a pick transient and a slightly inharmonic body.
    t=times(d);f=note(midi)
    pitch=f*(1+.011*exp(-32*t)+.0027*hz(t,4.93)*fade(t,.088,.53))*2**(bend*fade(t,0,.31)/12)
    phase=phasor(pitch)
    x=np.zeros_like(t)
    decay=.201 if muted else d*.51
    for j in range(1,21):
        base=j*np.sqrt(1+.000131*j*j)
        pluck=cos(pi*.116*j)/j**.83
        a=sin(phase*base)+.46*sin(phase*(base+.0019*j)+.32)
        x+=pluck*a*env(t,.0016,decay/(1+.047*j*j))
    x+=.196*noise(t,1001,9747,.3)*env(t,.00032,.009)
    # Asymmetric saturation followed by the characteristic cabinet roll-off.
    h=np.tanh(2.92*x+.44*x*x)
    cab=lambda fr:((fr/(fr+101))**1.33)*(1+.58*exp(-((fr-340)/166)**2)+.44*exp(-((fr-2220)/786)**2))/(1+(fr/3984)**5)
    sig=spectral(h,cab)*fade(t,d,max(d*.84,d-.122))
    emit(music,s,sig,.29*g,pan,.393 if muted else .977)
    for j in [1,2,3]:emit(music,s+.374*j,sig,g*.184*.41**j,-pan if j%2 else pan*.12)
def pedal(s,midi,d,vol,colour=1):
    t=times(d)
    for j in [-1,1]:
        root=note(midi)
        p=phasor(root*(1+.0016*cos(t*2.52+j)+j*.0023))
        bow=.55*sin(p)+.26*sin(p*2.003+j*.86)+.21*sin(p*3.001+j*.51)+.112*sin(p*4.01)
        bow+=.052*noise(t,116,1763,.628)
        bow+=.107*colour*sin(p*6.002+j*.621)*(.7+.3*hz(t,1.49))
        shape=fade(t,0,.243)*fade(t,d,max(.104,d-.799))*(.917+.074*hz(t,.47,j))
        emit(music,s,np.tanh(2.11*bow)*shape,vol*.187,.463*j,.487)
def pulse(s,m,g,d):
    t=times(d);f=note(m)
    u=phasor(f*(1+.032*exp(-41*t)))
    lead=.84*sin(u)+.37*sin(2*u)+.23*sin(3*u+.332)+.072*sin(7*u)
    lead+=.22*hz(t,f*1.505)*exp(-t*7.9)
    breath=np.tanh(lead*2.4)*env(t,.005,d*.47)
    emit(music,s,breath,g*.286,0,.171)
def score():
    # The toll motif is a descending semitone, fifth, open E.
    pedal(.03,28,4.38,.91)
    pedal(3.89,29,3.206,.412)
    pedal(6.81,28,3.66,.726)
    for s,m,g,p in [(.298,53,.57,-.36),(1.532,52,.714,.31),(2.483,47,.61,-.32),(3.279,40,.82,.21),(7.016,40,.912,-.246),(7.716,47,.69,.379),(8.251,52,.752,-.24),(9.177,53,.519,.427)]:
        guitar(s,m,g,p,1.851,bend=-.4 if m==53 else .084)
    gong(.174,73,.623,-.36)
    for s,m in [(.165,28),(1.636,28),(2.766,35),(3.498,28),(7,28),(8,28),(8.751,29),(9.376,28)]:
        drum(s,.766 if s<4 else .646)
        pulse(s,m,.697,.701)
    rush(4,.87,.588,-.317)
    rush(7,.72,.726,.404)
    rush(at(246),1.357,1.02,-.217,.87)
    # Fixed 120 bpm mechanical rhythm once the watchtower fires.
    for j,m in enumerate([28,28,29,28,35,34,29,28,28,29,28,35,34]):
        s=10.67+.5*j
        pulse(s,m,.891,.449)
        drum(s,.97 if j%2==0 else .677,53 if j%2 else 43)
        guitar(s,m+12,.743,-.31 if j%2==0 else .212,.383,True)
        if j%4 in (0,2):
            pulse(s+.252,m,.56,.223)
            tick(s+.249,.292,.145,555)
        if j%4==3:
            gong(s,132,.31,.229)
            drum(s+.361,.471,89,-.17)
    pedal(10.456,28,6.631,.732)
    guitar(10.679,52,.717,.38,2.453)
    guitar(12.711,53,.638,-.36,1.874)
    guitar(14.624,47,.739,.42,2.391)
    rush(at(337),.412,.986,.517)
    drum(17.027,.627)
    gong(17.08,276,.269,-.32)
    pedal(17.041,35,3.214,.411,.48)
    for s,m,p in [(18.882,65,-.35),(19.357,64,.29),(19.864,59,-.22)]:
        guitar(s,m,.434,p,1.337,False,.254)
    rush(at(487),.83,.646,.462)
    drum(at(487),1.13)
    gong(at(487),79,.933,-.39)
    pedal(20.16,28,4.921,.961)
    pedal(21.417,35,3.013,.518)
    for j,m in enumerate([28,28,29,28,35,34,29,28]):
        s=at(487)+.5*j
        pulse(s,m,.82,.577)
        if j>0:drum(s,.891 if j%2==0 else .587,50+4*j)
        if j>2:drum(s+.25,.644,82+j*4,.23)
        if j in [0,2,4,6]:guitar(s,m+12,.882,-.284,1.279)
    rush(at(583),1.5,1.123,-.264,1)
    rush(at(606),.33,1,.444)
    t=at(606)
    gong(t,66,1.36,-.12)
    drum(t,1.32,38);drum(t+.021,.891,51)
    pulse(t,28,1.22,2.149)
    pedal(t,28,4.61,.981)
    for k,m,g,p,d in [(0,40,1.1,-.472,4.2),(.018,47,.883,.492,3.82),(.647,65,.636,.14,2.14),(1.163,64,.691,-.31,2.49),(2.21,52,.713,.27,2.2)]:
        guitar(t+k,m,g,p,d)
    gong(t+2.201,332,.24,.21)
def export():
    # Slow side chain on the score, then a stereo linked look-ahead peak limiter.
    t=times(30)
    duck=np.ones(n)
    for k in [246,361,365,369,386,390,394,403,583,588,593,598]:
        x=t-at(k)
        duck=np.minimum(duck,1-.457*fade(x,-.032,-.003)*exp(-np.maximum(x,0)*4.689))
    x=music*duck+space*.834+foley*1.074
    x*=fade(t,0,.184)*fade(t,29.974,28.868)
    for j in [0,1]:x[j]=spectral(x[j],lambda f:1/np.sqrt(1+(27/(f+.0001))**6))
    x=np.tanh(x*1.239)
    step=240
    mx=np.max(np.abs(x.reshape(2,-1,step)),axis=(0,2))
    g=np.minimum(.907/np.maximum(.001,mx),1.)
    for j in range(len(g)-2,-1,-1):g[j]=min(g[j],g[j+1]+.057)
    for j in range(1,len(g)):g[j]=min(g[j],g[j-1]+.006)
    x*=np.interp(t*sr/step,np.arange(len(g)),np.minimum(g,np.r_[g[1:],g[-1]]))
    x*=.513/np.max(abs(x))
    x+=(rng.random(x.shape)-rng.random(x.shape))/65536.
    with wave.open(str(Path(__file__).resolve().parent/'88.7.wav'),'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(sr)
        f.writeframes(np.rint(x.T*32767).astype('<i2').tobytes())
    print('Mix',n,'samples per channel, RMS',20*np.log10(rms(x)),'correlation',np.corrcoef(*x)[0,1])
    print('dBFS per second',np.round([20*np.log10(rms(x[:,q*sr:(q+1)*sr])) for q in range(30)]))
if __name__=='__main__':
    air();radio();mechanisms();steps();score()
    for k in [246]:shot(k,'sentry',.221)
    for k in [361,365,369,386,390,394]:shot(k,'smg',-.24)
    shot(403,'pump',.32)
    for k in [583,588,593,598]:shot(k,'auto',-.063)
    verb();export()
