"""POVTOR / a 30-second original stereo soundtrack.

Procedural score and effects with a custom synthetic voice performance.
One video frame spans exactly 2,000 stereo sample pairs. Run with NumPy.
"""
from pathlib import Path
import math
import wave

import numpy as np
from numpy import pi, sin, cos, exp

from rada import rada

rng=np.random.default_rng(887071)
U=rng.uniform
sr=48000
tau=2*pi
n=30*sr

def times(d):return np.arange(round(d*sr))/sr
def at(frame):return (frame-1)/24
def hz(t,f,phase=0):return sin((tau*f)*t+phase)
def note(i):return 440*2**((i-69)/12)
def phase(freq):return np.cumsum(freq)*(tau/sr)
def ramp(t,a,b):return np.clip((t-a)/(b-a),0,1)
def rms(x):return max(1.e-10,np.sqrt(np.mean(x*x)))
def norm(x):return x/rms(x)
def bell(x):return exp(-x*x)

def env(t,attack,decay):
    return ramp(t,0,attack)*exp(-t/decay)*ramp(t,t[-1],max(t[-1]-.095,t[-1]*.872))

def frequency(sig,mask):
    size=1<<((len(sig)-1).bit_length())
    f=np.fft.rfftfreq(size,1/sr)
    return np.fft.irfft(np.fft.rfft(sig,n=size)*mask(f),n=size)[:len(sig)]

def band(sig,low,high,slope=0):
    def response(f):
        return ((f+1)/1000)**(-slope)/np.sqrt((1+(low/(f+.01))**8)*(1+(f/high)**8))
    return frequency(sig,response)

def noise(t,low,high,slope=0):
    return norm(band(rng.standard_normal(len(t)),low,high,slope))

def convolve(x,h):
    size=1<<((len(x)+len(h)-2).bit_length())
    return np.fft.irfft(np.fft.rfft(x,size)*np.fft.rfft(h,size),size)[:len(x)]

def contour(t,pairs):
    return np.interp(t,*zip(*pairs))

def box(x,samples):
    z=np.r_[0,np.cumsum(np.pad(x,(samples//2,samples-1-samples//2),mode='edge'))]
    return (z[samples:]-z[:-samples])/samples

music,foley,air,tx,room,hall,returns=[np.zeros((2,n)) for _ in range(7)]

def play(bus,s,x,g=1,pan=0,wet=0):
    start=round(s*sr);trim=max(0,-start);start=max(0,start)
    end=min(n,start+len(x)-trim)
    if end<=start:return
    buffer=x[trim:trim+end-start][None,:]
    pair=buffer*g*np.sqrt(np.array([1-pan,1+pan])*.5)[:,None]
    bus[:,start:end]+=pair
    if wet:
        send=hall if bus is music else room
        send[:,start:end]+=pair*wet

def ambience():
    for send,dur,pre,dec,high,amount in [(room,1.219,.017,.221,6930,.44),(hall,3.4,.038,.586,5340,.57)]:
        t=times(dur)
        for k in (0,1):
            ir=noise(t,122,high,.4)*ramp(t,pre,pre+.068)*exp(-t/dec)*ramp(t,dur,dur-.119)
            ir*=amount/(np.sum(ir**2)**.5)
            for delay,a in [(1,.26),(1.68,.22),(2.35,.173),(3.74,.14),(5.13,.1)]:
                ir[round(sr*pre*delay*U(.934,1.07))]+=a*(1 if rng.random()<.5 else -1)
            returns[k]+=convolve(.83*send[k]+.17*send[1-k],ir)

def metal(s,g,base,pan=0,wet=.46,tail=.064):
    t=times(tail*6+.044)
    tone=0
    for r,a in [(1,.37),(1.513,.26),(2.37,.27),(3.919,.19),(5.536,.13),(8.26,.08)]:
        if base*r<16400:
            tone=tone+hz(t,base*r*U(.992,1.009),U(-2,2))*a*env(t,.00056,tail/r**.62)
    edge=noise(t,493,12960,.11)*env(t,.00034,.0054)*.279
    wood=noise(t,196,2114,.24)*env(t,.00041,.0148)*.239
    play(foley,s,tone+edge+wood,g,pan,wet)

def clunk(s,g,pan=0,base=97):
    t=times(.544)
    grain=noise(t,56,1740,.549)*env(t,.0012,.026)
    strike=sin(phase(base+126*exp(-t*81)))*env(t,.00083,.066)
    play(foley,s,.36*grain+.84*strike,g,pan,.532)

def contact(s,g,pan):
    metal(s-.063,g*.22,1509,pan,tail=.023)
    metal(s-.015,g*.41,1126,pan,tail=.024)
    clunk(s,g,pan,137)
    metal(s+.009,g*.63,602,pan)
    metal(s+.052,g*.381,977,pan)
    metal(s+.113,g*.136,1774,pan)

def cloth(s,d,g,pan):
    t=times(d)
    body=noise(t,244,2288,.48)
    brush=noise(t,2510,9113,.16)
    texture=(.64+.15*hz(t,23.4)+.136*hz(t,61.8)+.05*hz(t,117))
    profile=(bell((t-d*.364)/(d*.18))+.65*bell((t-d*.738)/(d*.119)))
    play(foley,s,(.7*body+.24*brush)*texture*profile,g,pan,.239)

def paper(s,d,g,pan):
    t=times(d)
    rust=noise(t,515,6810,.2)
    slow=noise(t,156,1770,.3)
    w=sin(pi*t/d)**1.32
    play(foley,s,(rust*.68+slow*.41)*w*(.59+.21*hz(t,12)+.15*hz(t,63)),g,pan,.24)
    for j in range(22):
        p=U(0,d)
        ribbon=times(U(.009,.037))
        crinkle=noise(ribbon,1026,10310,.27)*env(ribbon,.00054,.0047)
        play(foley,s+p,crinkle,g*U(.35,1.69)*math.sin(p*pi/d),pan,.154)

def inhale(s,d,g,pan):
    t=times(d)
    formant=noise(t,691,1336,.061)*.38+noise(t,1337,2820,.286)*.46+noise(t,261,553)*.24
    contour0=np.sin(t*pi/d)**.77*(.48+.53*bell((t/d-.735)/.166))
    play(foley,s,formant*contour0*(.77+.106*hz(t,19.1)+.061*hz(t,7.2)),g,pan,.321)

def weather():
    for j in (-1,1):
        t=times(4.81)
        sheet=noise(t,213,7101,.62)*.71+noise(t,79,394,.613)*.35
        envelope=contour(t,[(0,.21),(.239,1),(2.269,.878),(2.48,.79),(2.53,.094),(4.8,0)])
        play(air,-.043,sheet*envelope,.157,j*.823,.08)
        for i in range(148):
            drop=times(.084)
            f=U(710,3298)
            strike=sin(phase(f+621*exp(-drop*156)))*env(drop,.00059,U(.005,.016))
            crackle=noise(drop,1652,8742,.19)*env(drop,.00034,.0058)
            play(air,U(0,2.49),strike*.47+crackle*.72,U(.016,.071),U(-.96,.96))
        # Rain behind the wall and, later, on the receiver's roof.
        t=times(28.34)
        bg=noise(t,145,2387,.623)
        env0=contour(t,[(0,.32),(.419,1),(9.2,.71),(11,.51),(14,.85),(17,.48),(19,.99),(24,1.5),(25.1,.1),(27,.16),(28.3,0)])
        play(air,2.311,bg*env0,.019,j*.79)
    for start,g,pan in [(.46,.721,-.3),(1.741,.96,.376),(23.395,.436,-.38)]:
        t=times(3.94)
        thunder=0
        for hz0,hz1 in [(25,118),(39,172),(59,391),(128,686)]:
            dur=U(.288,.846)
            thunder=thunder+noise(t,hz0,hz1,.617)*(.457*env(t,U(.027,.169),dur))*(.61+.162*hz(t,U(3.42,6.57)))
        play(air,start,np.tanh(thunder),g,pan,.314)

def mechanism():
    # The swing door, latch and booth interlock.
    cloth(2.412,.849,.198,-.49)
    clunk(2.617,.514,-.518)
    metal(2.635,.353,481,-.43,tail=.183)
    t=times(.926)
    hinge=sin(phase(265+57*hz(t,2.01)+16*hz(t,19.7)))+.45*hz(t,1045)
    play(foley,2.69,hinge*env(t,.089,.381),.072,-.629,.553)
    clunk(at(86),.733,.337,68)
    for j in range(4):metal(at(86)+j*.031,.579/(1+j),U(245,631),.54,tail=.131)
    cloth(at(76),.829,.176,.236)
    cloth(at(90),.566,.087,.34)
    clunk(at(101),.346,.219,166)
    metal(at(103),.165,1337,.343)
    cloth(at(111),.911,.143,-.34)
    cloth(at(129),.449,.161,-.292)
    contact(at(143),.748,-.22)

    # Reel transport, the warning relay, rewind and return to normal speed.
    for start,d,p in [(at(256),2.031,-.372),(at(407),1.031,.369)]:
        t=times(d)
        h=noise(t,763,5291,.529)*.43+hz(t,64.1)*.513+hz(t,127.7)*.131
        play(foley,start,h*ramp(t,0,.036)*ramp(t,d,d-.209),.086,p,.241)
    for i in range(7):metal(at(256)+i*.222,.137,1335+54*i,-.46,tail=.011)
    clunk(at(297),.427,-.261,105)
    metal(at(299),.477,709,-.14,tail=.091)
    cloth(at(308),.813,.097,-.16)
    metal(at(316),.587,268,.08,tail=.257)
    cloth(at(344),1.188,.143,.234)
    metal(at(375),.576,1107,-.327,tail=.074)
    contact(at(377),.436,-.37)
    inhale(at(380),.422,.147,-.076)
    cloth(at(392),1.132,.16,.41)
    metal(at(420),.122,1842,.266,tail=.031)
    contact(at(427),.919,.223)
    t=times(1.466)
    speed=ramp(t,0,.286)*ramp(t,1.159,.779)
    motor=sin(phase(67+354*speed))*.36+sin(phase(195+1007*speed))*.127
    wind=noise(t,1247,7720,.542)*.241+noise(t,186,1419,.468)*.41
    play(foley,at(428),(motor+wind)*speed,.45,.113,.274)
    clunk(at(456),.65,.14,94)
    metal(at(457),.443,1113,-.06)
    cloth(at(480),.946,.179,.186)
    paper(at(486),1.397,.241,-.077)
    metal(at(497),.148,383,-.382)
    cloth(at(509),.492,.128,.115)
    paper(at(514),.551,.142,-.113)
    paper(at(537),.434,.205,.221)
    metal(at(545),.117,1767,-.311)
    paper(at(593),.792,.079,-.31)
    for i in range(12):metal(at(648)+i*.069+.0034*i*i,.199/(1+i*.128),U(779,1848),U(-.267,.267),tail=.025)

def clean_voice(sig):
    y=frequency(sig,lambda f:(1+.53*bell((f-978)/324)+.371*bell((f-1933)/676)+.227*bell((f-3209)/515)))
    y=band(y,253,4180)
    # Transmitter AGC, a small speaker diaphragm resonance and the dropouts.
    envelope=np.sqrt(np.maximum(0,box(y*y,2400)))
    processed=y/(.26+envelope*.526)
    return band(np.tanh(1.13*processed),246,4386)

def performance():
    # Our original dry, retimed radio take. No model or network is needed
    # to reproduce the film. The alternate formant voice is self-contained.
    path=Path(__file__).with_name('rada-voice.wav')
    if not path.exists():
        return rada()
    with wave.open(str(path),'rb') as audio:
        if (audio.getnchannels(),audio.getsampwidth(),audio.getframerate(),audio.getnframes())!=(1,2,48000,240000):
            raise ValueError('Expected a five-second 48 kHz PCM16 mono dialogue take')
        x=np.frombuffer(audio.readframes(240000),dtype='<i2').astype(float)/32768
    # The operator starts quietly, then raises her voice. Limit the
    # transmitter gain separately for each of the three lines.
    frames=(168,196,257,288)
    stops=[(frame-frames[0])*2000 for frame in frames]
    lines=[]
    for i,frame in enumerate(frames[:-1]):
        line=x[stops[i]:stops[i+1]]
        lines.append((frame,line*(.129,.141,.151)[i]/rms(line)))
    return lines

def transmission():
    data=performance()
    # A short unsampled shortwave squelch and a two-tone station signature
    # precede both the original transmission and its delayed replay.
    call=np.zeros(round(sr*6.4))
    t=np.arange(len(call))/sr
    for frame,raw in data:
        i=(frame-144)*2000
        fx=clean_voice(raw)
        call[i:i+len(fx)]+=fx
    carrier=noise(t,234,4732,.121)
    pulse=sin(phase(1716+287*exp(-3*t)+29*hz(t,13.2)))
    switch=env(t,.012,.064)
    call+=carrier*(.047+.278*switch)+pulse*(.0078+.113*switch)
    for i,f in enumerate((988.,659.25,987.75)):
        dt=t-.217-i*.141
        call+=.201*hz(dt,f)*ramp(dt,0,.005)*ramp(dt,.090,.077)
    for f,d in [(144,.013),(146,.041),(166,.004),(190,.017),(251,.043),(282,.024),(287,.032)]:
        wind=bell((t-at(f)+at(144))/d)
        call+=carrier*wind*.147
    call*=ramp(t,0,.008)*ramp(t,6.357,6.222)
    # A narrow receiver cannot reproduce the clean full-range synth. A
    # drifting carrier, flutter and interference are printed onto the tape.
    flutter=(.981+.067*hz(t,8.52)+.033*hz(t,26.741))
    for k,depth,d in [(1.116,.51,.016),(1.966,.472,.021),(2.531,.29,.026),(3.36,.324,.016),(4.293,.55,.021),(5.355,.27,.043)]:
        flutter*=1-depth*bell((t-k)/d)
        call+=carrier*bell((t-k)/d)*depth*.152
    index=np.arange(len(call))
    call=np.interp(index+14*hz(t,3.14)+3.1*hz(t,15.28),index,call)*flutter
    live=band(call,254,3954)
    play(tx,at(144),live,.732,-.064,.203)
    inhale(at(156),.398,.131,.071)
    inhale(at(246),.362,.139,-.055)
    for s in [at(161),at(286)]:metal(s,.114,1197,-.142,tail=.028)
    # Tape acceleration transforms the already recorded waveform.
    t2=times(1.095)
    u=(t2/t2[-1])
    back=np.interp((1-(3-2*u)*u*u)*(len(call)-1),np.arange(len(call)),call)
    play(foley,at(429),band(back,203,4770)*sin(pi*u),.21,.097,.23)
    index=np.arange(len(call))
    wow=37*hz(t,1.126)+2.6*hz(t,9.103)+.47*hz(t,31.5)
    replay=np.interp(index+wow,index,call)
    replay=band(np.tanh(1.2*replay),367,3340)
    replay+=noise(t,889,6720,.361)*.011
    replay*=contour(t,[(0,.79),(.914,.76),(1.792,.64),(3.907,.56),(4.3,.96),(5.9,.93),(6.4,0)])
    play(tx,at(459),replay,.544,-.358,.411)
    for delay,g in [(.145,.067),(.29,.053),(.571,.033)]:
        play(tx,at(459)+delay,replay,g,.28,.362)

def mix():
    t=np.arange(n)/sr
    duck=contour(t,[(0,1),(5.763,1),(6.818,.327),(11.599,.355),(12.364,1),
                    (17.865,1),(19.76,.53),(24.538,.495),(25.22,.869),(26.945,1)])
    music[:]*=duck[None,:]
    ambience()
    track=music+foley+air+tx+returns
    for i in range(2):
        track[i]=band(track[i],26,17720)
    # Linked stereo compression, with a longer RMS window for cello and room.
    level=np.sqrt(np.maximum(0,box(np.mean(track**2,axis=0),int(sr*.194))))
    comp=(1+(level/.286)**2.72)**(-.169)
    y=track*comp[None,:]
    y*=ramp(t,0,.068)*ramp(t,29.993,29.219)
    y=.876*np.tanh(.505*y/.876)
    y[:,:8]=0;y[:,-8:]=0
    target=Path(__file__).with_name('88.7.wav')
    with wave.open(str(target),'wb') as out:
        out.setparams((2,2,sr,n,'NONE','NONE'))
        out.writeframes(np.rint(y.T*32767).astype('<i2').tobytes())
    peak=np.max(np.abs(y))
    print(target.name,'stereo 48 kHz,',n,'samples per channel, peak %.2f dBFS, RMS %.2f dBFS'%(20*np.log10(peak),20*np.log10(rms(y))))

if __name__=='__main__':
    weather()
    mechanism()
    transmission()
    score=Path(__file__).with_name('score.py')
    exec(compile(score.read_text(encoding='utf-8'),str(score),'exec'))
    mix()
