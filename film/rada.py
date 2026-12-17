"""Alternative Russian radio voice, synthesized from phonemes. No recorded voice,
sample library, speech model, or connection to an external service is used.
The same waveform is fed to the receiver after the tape rewinds.
"""
import numpy as np

RATE = 48000
TAU = 2 * np.pi

# F1, F2, F3, F4 in Hz, periodic source gain, breath gain, noise centre,
# noise width. Upper case marks a stressed vowel or an articulated release.
PHONES = {
    'E': (640, 1960, 2780, 3710, .97, .048, 3200, 2000),
    'e': (515, 2060, 2830, 3670, .83, .048, 3230, 2000),
    'i': (394, 2220, 2985, 3700, .82, .041, 3220, 1800),
    'I': (319, 2500, 3140, 3760, 1., .039, 3590, 1930),
    'A': (862, 1390, 2790, 3640, 1., .058, 3560, 2000),
    'a': (712, 1370, 2650, 3720, .87, .081, 3320, 1900),
    'u': (538, 1440, 2720, 3570, .74, .083, 3360, 1900),
    'j': (298, 2460, 3080, 3880, .53, .035, 3300, 1770),
    'm': (272, 1020, 2210, 3120, .57, .019, 2420, 1220),
    'M': (266, 1630, 2420, 3200, .52, .024, 2870, 1070),
    'n': (304, 1610, 2590, 3360, .55, .019, 2400, 1110),
    'N': (309, 2180, 2830, 3680, .55, .023, 3150, 1260),
    'r': (444, 1640, 2160, 3390, .62, .087, 1730, 1110),
    'v': (249, 1440, 2500, 3310, .23, .021, 2700, 1450),
    'd': (318, 1760, 2630, 3740, .43, .346, 3410, 1270),
    'D': (311, 2220, 2900, 3900, .38, .416, 3860, 1290),
    't': (363, 1590, 2710, 3670, .04, .57, 4650, 1750),
    'T': (301, 2200, 2910, 3860, .05, .64, 5010, 1450),
    'k': (371, 1530, 2310, 3830, .03, .49, 1550, 750),
    'p': (287, 947, 2380, 3640, .015, .448, 1920, 1310),
    'g': (333, 2110, 2560, 3810, .39, .39, 2290, 801),
    's': (345, 2160, 2890, 3960, .008, .651, 5320, 1480),
    'z': (403, 1470, 2310, 3600, .43, .54, 2440, 855),
    '_': (431, 1540, 2580, 3510, 0, 0, 3240, 1530),
}

# Starting video frame, followed by phone, length in milliseconds, pitch in
# Hz and deliberate stress changes. The radio audio outlasts the first cut.
READING = [
    (168, [
        ('E',132,208,.91),('_',42,213,0),('t',31,215,.92),('u',109,195,.682),
        ('_',57,194,0),('r',64,207,.91),('A',185,231,1.09),('v',51,211,.83),
        ('d',21,193,.86),('a',164,175,.825),
    ]),
    (195, [
        ('M',88,194,.952),('i',79,207,.73),('N',71,204,1.06),('j',27,211,.842),
        ('A',147,229,1.02),('v',53,225,.77),('D',31,214,1.02),('E',154,237,1.07),
        ('r',47,220,.78),('z',101,196,.94),('a',82,188,.75),('_',43,190,0),
        ('t',24,193,.78),('n',73,201,.91),('a',88,209,.88),('_',62,225,0),
        ('k',41,228,1.),('A',158,249,1.11),('s',141,224,.9),('e',102,205,.76),
        ('_',62,208,0),('s',112,221,.86),('j',23,217,.68),('E',173,195,1.),
        ('M',122,165,.91),
    ]),
    (256, [
        ('p',32,204,1.06),('a',114,217,.846),('m',87,222,.98),('a',109,231,.96),
        ('v',42,236,.77),('g',28,251,.86),('I',186,263,1.14),('_',39,247,0),
        ('T',47,234,1.06),('e',246,178,.87),
    ]),
]

def moving_average(sig,k):
    h=np.concatenate(([0.],np.cumsum(np.pad(sig,(k//2,k-1-k//2),mode='edge'))))
    return (h[k:]-h[:-k])/k

def voice_line(phones,rng,whisper=.308):
    frames=[]
    pitch_points=[]

    chunks=[('_',17,phones[0][2],0)]+phones+[('_',42,phones[-1][2],0)]
    f=0
    for name,dur,pitch,stress in chunks:
        formants=np.array(PHONES[name][:4],float)
        formants*=rng.uniform(.985,1.018,4)
        gain,air,center,width=PHONES[name][4:]
        pitch_points.extend([(f+dur*.04,pitch+rng.uniform(-5,5)),(f+dur*.73,pitch+rng.uniform(-8,6))])
        for j in range(dur):
            u=(j+.5)/dur
            envelope=(.747+.268*np.sin(np.pi*u))*stress
            g=gain*envelope
            asp=air*envelope
            if name=='r':
                g*=1-.93*np.exp(-((u-.277)/.104)**2)-.76*np.exp(-((u-.733)/.093)**2)
            if name in ('p','d','D','t','T','k','g'):
                asp*=1.52*np.exp(-u*3.71)+.087
            if name in ('s','z'):asp*=.69+.38*np.sin(np.pi*u)
            frames.append((*formants,g,asp,center,width))
        f+=dur
    params=np.asarray(frames)
    for i in range(8):
        k=51 if i<4 else 25 if i==4 else 9
        params[:,i]=moving_average(moving_average(params[:,i],k),k)
    count=round(f*RATE/1000)
    t=np.arange(count)/RATE
    xp,fp=zip(*pitch_points)
    pitch=moving_average(np.interp(t*1000,xp,fp),1243)
    pitch+=4.22*np.sin(TAU*5.73*t)+1.82*np.sin(TAU*11.2*t+.71)
    pitch+=4.4*np.sin(TAU*2.34*t)+2.91*np.sin(TAU*8.35*t+1)
    pitch+=np.interp(t,t[::251],rng.normal(0,3.187,len(t[::251])))
    phase=(np.cumsum(pitch)/RATE)%1
    opened=.674+.031*np.sin(TAU*4.48*t)
    # Smooth opening and faster closure of the glottis. The first difference
    # approximates radiation at the lips. Mixed excitation supplies the breath.
    rise=opened*.738
    glottis=np.where(phase<rise,.5-.5*np.cos(np.pi*phase/rise),
        np.where(phase<opened,.5+.5*np.cos(np.pi*(phase-rise)/(opened-rise)),0))
    voiced=np.diff(glottis,prepend=0)*56
    voiced-=.36*np.sin(TAU*phase+.26)
    voiced+=.47*np.sin(2*TAU*phase-.267)-.125*np.cos(3*TAU*phase)
    voiced*=1+np.interp(t,t[::379],rng.uniform(-.3,.13,len(t[::379])))
    voiced+=.053*rng.standard_normal(len(voiced))
    breath=rng.standard_normal(count)
    pulses=voiced+whisper*breath*(.87+.348*glottis)
    win=1056;hop=132
    h=np.sqrt(np.hanning(win))
    main=np.pad(pulses,win)
    hiss=np.pad(breath,win)
    out=np.zeros_like(main)
    freq=np.fft.rfftfreq(win,1/RATE)
    for j in range(0,len(out)-win,hop):
        k=min(len(params)-1,max(0,(j-win//2)//48))
        F1,F2,F3,F4,gain,asp,center,width=params[k]
        if gain+asp<.0001:continue
        def reson(f,w):
            return (1/(1+((freq-f)/w)**2))**.838
        air=(np.exp(-.5*((freq-center)/width)**2)+.179*reson(2510,780))
        air*=freq/(freq+940)
        poles=(1.15*reson(F1,113)+1.44*reson(F2,173)+1.191*reson(F3,231)+.697*reson(F4,269))
        shaped=poles*(.89+freq/5310)
        # Avoid very faint high vowels by tracking the local spectral energy.
        voice=np.fft.irfft(np.fft.rfft(main[j:j+win]*h)*shaped,n=win)
        power=np.sqrt(np.mean(voice**2))
        voice=(.266/(.119+power))*voice
        noise=np.fft.irfft(np.fft.rfft(hiss[j:j+win]*h)*air,n=win)
        noise*=.259/(.11+np.sqrt(np.mean(noise**2)))
        out[j:j+win]+=h*(gain*voice+asp*noise)
    y=out[win:win+count]*(2*hop/win)
    hold=np.interp(t,[0,.013,.057,t[-1]-.163,t[-1]-.111,t[-1]-.034,t[-1]],[0,.128,.91,.878,.771,.019,0])
    return y*hold*(.93+.119*np.sin(TAU*4.167*t)+.051*np.sin(TAU*11.8*t))

def rada():
    rng=np.random.default_rng(198807)
    return [(f,voice_line(phones,rng)) for f,phones in READING]
