def reeds(seed,x,y,z,k=1,tall=1,mat='Трава'):
    for j in range(int(23*k)):
        dx,dy=R(-.27,.27)*k,R(-.27,.27)*k
        h=R(.23,.843)*tall*k
        p=V((x+dx,y+dy,z));c=p+V((dx*.45,dy*.69,h*.66));t=p+V((dx*1.15+.087,dy*1.58,h))
        side=V((R(-.02,.02),R(-.021,.021),.005))
        seed.add(mat if j%3 else 'Тростник',[p-side,p+side,c+side*.74,c-side*.74,t],[(0,1,2,3),(3,2,4)])
def snag(seed,x,y,z,height,complexity=4):
    p=V((x,y,z));axis=V((R(-.14,.14),R(-.14,.14),1))
    def branch(start,d,h,r,level):
        extent=h*R(.344,.678)
        p=start+extent*V(d)
        a=V((R(-.15,.15),R(-.154,.154),R(-.02,.015)))
        end=p+(h-extent)*(d+a)
        seed.rod('Стволы' if level>2 else 'Сучья',start,p,r,r*.731,8 if level>1 else 5)
        seed.rod('Стволы' if level>2 else 'Сучья',p-d*.03*r,end,r*.74,r*.38 if level else r*.15,6 if level>1 else 4)
        if level<1:return
        for count in range(3 if level>1 else 2):
            basis=R(0,tau)
            pt=p.lerp(end,R(.02,.94)) if count else start.lerp(p,R(.43,.97))
            new=(d*R(.22,.88)+V((cos(basis),sin(basis),R(-.086,.81)))).normalized()
            branch(pt,new,h*R(.26,.61),r*R(.245,.523),level-1)
    branch(p,axis,height,height*.032,complexity)
def weedy(c,r):
    g=Factory(c,'Обочина')
    for i in range(158):
        x,y=R(-r-2.82,r+2.82),R(-r-2.82,r+2.82)
        if abs(x)<r+.68 and abs(y)<r+.68 or abs(x)<2 and abs(y)>r:continue
        reeds(g,x,y,-2.17,R(.52,1.23),R(.81,1.44))
    for a in [-1,1]:
        for j in range(2):
            snag(g,R(r+1.47,r+2.54)*a,r*R(.14,.86),-2.20,R(2.72,4.47),3)
        for t in range(-2,3):
            v=t*2.65
            if abs(v)<1.55:continue
            x,y=v,a*(r+2.44)
            g.rod('Дюраль',(x,y,-2.17),(x,y,-1.20),.061)
            g.rod('Стоп',(x,y,-1.67),(x,y,-1.42),.074);g.rod('Полоса',(x,y,-1.38),(x,y,-1.27),.074)
    g.finish()
