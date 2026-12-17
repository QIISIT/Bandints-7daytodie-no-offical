actors=collection('02    /    Люди с трассы')
roster(actors,order)
cast['Sentry'][2]['LeftHand'].location.x=.241
cast['Lookout'][2]['LeftHand'].location.x=.225
cast['Cashier'][2]['LeftHand'].location.x=.273
def lightset(place,key=1):
    p=V(place)
    def soft(n,off,w,size,col,ar=1,h=1.279):
        lighting(actors,n,tuple(p+V(off)),tuple(p+Z*h),w*key,size,col,ar)
    soft('Холодный ключ',(-1.557,-2.097,3.316),172,1.75,(.624,.782,1.),.85)
    soft('Красный контур',(1.25,.59,2.38),261,1.1,(1,.214,.058),.657)
    soft('Небо',(1.25,-2.235,1.455),62,1.32,(.661,.873,1.),.359)
    soft('Огонь',(-1.12,-1.036,.516),36,1.57,(1,.371,.145),.6)
lightset((0,-8.01,.02),.87)
lightset((5,-6.35,4.01),.712)
lightset((1.81,-12.16,-2.115),.83)
lightset((-.72,-16.21,-2.115),.91)
lightset((-1.13,-21.26,-2.115),1.128)
# The two rifle platforms cover one another. The sentry spots motion, shoulders and fires.
shots={'Sentry':[246],'Lookout':[361,365,369,386,390,394],'Breacher':[403],'Cashier':[583,588,593,598]}
poses=defaultdict(dict)
banner=(0,-8.21,.015)
for f in list(range(0,166,6))+list(range(166,262)):
    u=ease(171,194,f);aiming=ease(193,223,f)
    bck=recoil(f,shots['Sentry'])
    poses['Sentry'][f]=action('Sentry',f,(5.11,-6.345,4.019),heading=-.33,raised=aiming,aimdir=-1.423,angle=-.094,look=mix(.523,.117,u)+.021*sin(f*.074),down=.056*aiming,step=.089,bang=bck,lean=.059+.036*aiming,duck=.084*aiming)
muzzle('Sentry',shots['Sentry'],poses['Sentry'],.784)
for f in range(1,242,5):
    action('Marksman',f,(-5.21,-6.16,4.022),heading=.39,raised=.12*ease(34,81,f),look=.43*sin(f*.042-1.12),lean=.072)
    action('Bruiser',f,(1.01,-5.57,.021),heading=-.333,look=.47*sin(f*.072-.88))
    action('RoadCaptain',f,(-2.08,-6.11,.02),heading=.327,look=.26*sin(f*.045+2.68))
    action('Cashier',f,banner,heading=-.14,look=-.331+.0048*min(88,f))
    action('Runner',f,(-.879,-7.665,.02),heading=.217,look=.285*sin(f*.058))
action('Marksman',410,(-5.21,-6.16,4.022),heading=.37,raised=.12,look=-.14)
for f in range(252,341):
    cycle=(f-250)/15.48
    y=-12.844-(f-255)*1.581/15.48
    step=(f-257)/79
    action('Runner',f,(-.488-.36*step+.19*sin(step*5),y,-2.118),heading=-.125,look=.051+.329*sin(step*4+.6),running=1,cycle=cycle,stride=1.581,lean=.084,down=.068,swing=ease(295,324,f)*.34)
for f in list(range(0,332,6))+list(range(332,413)):
    u=ease(336,357,f);lean=ease(358,384,f)
    bck=recoil(f,shots['Lookout']);swap=ease(391,411,f)
    poses['Lookout'][f]=action('Lookout',f,(1.834,-12.026,-2.114),heading=-.145,raised=u,aimdir=-1.709+.14*lean,angle=-.031,look=mix(.406,-.165,u)+.073*lean,down=.029,step=.137,bang=bck,lean=.074+.036*u,tilt=-.113*lean,duck=.268-.148*u+.124*swap)
    u=ease(373,398,f);bang=recoil(f,shots['Breacher'])
    poses['Breacher'][f]=action('Breacher',f,(2.737,-11.55,-2.118),heading=-.557,raised=u,aimdir=-1.372,angle=-.026,look=-.293+u*.446,down=-.038,duck=.179*(1-u),step=.077,bang=bang)
for n,l in [('Lookout',.441),('Breacher',.653)]:muzzle(n,shots[n],poses[n],l)
for f in range(482,609):
    u=ease(492,528,f);aiming=ease(544,578,f)
    bck=recoil(f,shots['Cashier'])
    poses['Cashier'][f]=action('Cashier',f,banner,heading=mix(-.157,-.064,u),raised=aiming,aimdir=-1.457,angle=.003,look=mix(-.29,.09,u)-.036*aiming+.025*sin(.077*f),down=.135*(1-u)+.027*aiming,step=.051,tilt=.09*u,lean=.021+aiming*.064,bang=bck)
    action('Runner',f,(-.845,-7.776,.02),heading=.145,look=.327-.581*ease(497,555,f),swing=.145+.338*ease(521,579,f),lean=.133)
    action('Marksman',f,(.896,-7.762,.017),heading=-.246,look=-.344+.527*ease(483,536,f),lean=.019)
muzzle('Cashier',shots['Cashier'],poses['Cashier'],.548)
wind()
spinning_air(fx,'Пепел',248,(0,-11,1.49),4.21,-2.8,4,0,602,'Пыль',False,.0051)
spinning_air(fx,'Сажа',70,(.14,-9.79,1.441),1.25,-.84,1.192,480,606,'Искра',True,.0033)
spinning_air(fx,'Окалина',79,(5.08,-7.35,5.516),1.917,-1.263,1.829,163,263,'Пыль',False,.0048)
print('ACTORS KEYED',len(sc.objects),flush=True)
