"""Relief-print plates. All coordinates for landscapes in 2160p."""
from film import Image, ImageDraw, ImageFilter, np, Path
from math import sin,cos,sqrt,pi,atan2,hypot
import random
r=random.Random(441)
U=r.uniform
pick=r.choice
def page(w=3840,h=2160):
    global im,g
    im=Image.new('RGBA',(w,h))
    g=ImageDraw.Draw(im)
def save(name):
    im.save('cache/'+name+'.png',compress_level=2)
def tint(col,b):
    if isinstance(col,str):col=bytes.fromhex(col.lstrip('#'))
    return tuple(max(0,min(255,int(x*b))) for x in col[:3])
def poly(points,col):g.polygon(points,col)
def line(points,col,w=1):g.line(points,col,max(1,int(w)),joint='curve')
def el(x,y,w,h,col):g.ellipse((x-w,y-h,x+w,y+h),col)
def rect(x,y,w,h,col):g.rectangle((x,y,x+w,y+h),col)

def sprites():
    page(768,1024)
    poly([(321,779),(368,954),(408,954),(448,779)],'#2b2520')
    for x in [327,345,408,443]:line([(x,800),(385+(x-385)*.48,938)],'#271e17',4)
    rect(346,941,76,53,'#372426')
    rect(347,940,77,8,'#92512f')
    for i in range(10):line([(347,951+4*i),(421,951+4*i)],'#573323',1)
    def axis(k,t):
        y=22+t*822
        a=k*pi/22
        rad=356*sin(pi*(t**.81))**(.51+t*.32)+64*t*t
        return (384+rad*sin(a),y+(.06*sin(pi*t)-.09)*rad*cos(a))
    for j in range(-11,11):
        for i in range(160):
            col=('#ae2815','#f2a034','#e6591b','#fce0a7','#bc2d17','#e86c20')[(j+1)%6]
            if 27<i<30 or 102<i<105 or 108<i<110:col='#f9d58a'
            if i>128:col='#60261e'
            for b in range(4):
                x=j+b*.25
                def f(q,k):return axis(q,k/160)
                light=(.76+.27*sin((i+28)*.023))*(.73+.42*cos(.152*x-.76))*(.85+.166*sin((b+.5)*pi/4))
                poly([f(x,i),f(x+.25,i),f(x+.25,i+1),f(x,i+1)],tint(col,light))
    save('balloon')
    page(512,512)
    line([(365,463),(294,401),(263,330)],'#9a4d12',6)
    def point(a,z):
        rad=(239+6*sin(38*a)+4*sin(62*a)+8*sin(12*a)-31*np.exp(-500*a*a))*z
        return (261+sin(a)*rad,333-cos(a)*rad)
    for i in range(390):
        a=(i-195)/160
        col=tint('#ffbc24',U(.83,1.12)*(.93+.15*sin(8*a)))
        poly([(261,333),point(a,1),point(a+.007,1)],col)
        if i%2==0:line([point(a,.1),point(a,1)],'#ffe363',1)
    save('leaf')
    page(1024,512)
    dark='#1e2825'
    poly([(40,348),(270,389),(690,391),(985,355),(857,426),(250,428),(106,400)],dark)
    line([(46,351),(270,389),(690,391),(979,356)],'#cf7437',9)
    poly([(165,377),(217,293),(554,290),(658,394)],'#673d28')
    for i in range(15):line([(240+23*i,292),(297+i*23,386)],'#ac743c',6)
    el(247,366,72,76,dark)
    rect(172,368,140,36,dark)
    poly([(745,375),(719,292),(700,253),(701,177),(737,151),(766,189),(752,269),(784,366)],dark)
    el(727,128,24,33,dark)
    poly([(652,123),(719,75),(804,131)],'#482b19')
    line([(736,181),(798,255),(832,246)],dark,15)
    line([(703,185),(762,220),(806,195)],dark,14)
    line([(776,125),(939,487)],dark,8)
    save('boat')
    page(640,800)
    poly([(248,744),(291,602),(329,617),(290,742)],'#22221c')
    poly([(370,741),(300,595),(376,588),(396,736)],'#24251e')
    el(273,742,32,10,'#171717')
    el(401,740,25,10,'#171717')
    poly([(222,650),(260,465),(245,356),(310,306),(361,327),(376,477),(421,661)],'#183031')
    line([(313,433),(394,464),(404,410)],'#273838',46)
    el(309,268,48,68,'#ad7756')
    el(282,260,52,79,'#181b1a')
    el(233,282,27,25,'#171918')
    line([(307,86),(412,486)],'#622810',10)
    for i in range(14):
        def b(j):return (37+j*41,336-4*j-56*sin(j*pi/14))
        poly([(282,77),b(i),b(i+1)],tint('#d82f0c',.6+.038*i))
        line([(282,77),b(i)],'#912915',3)
    el(281,77,9,16,'#561315')
    save('walker')

def arch():
    page()
    def point(a,dd):
        return (1920+(3261.6-dd)*sin(a),4438.8-(3261.6-dd)*cos(a))
    for y in range(11):
        offset=.019*(y%2)
        for x in range(-23,23):
            a=x*.035+offset
            pts=[point(a,y*56),point(a+.035,y*56),point(a+.035,y*56+56),point(a,y*56+56)]
            if y>5 and abs(a)<.46 and point(a,y*56)[1]<2080:continue
            co=pick(['#62615a','#77756a','#7a7668','#585851','#514e47'])
            poly(pts,tint(co,1.2-y*.06))
            line(pts+[pts[0]],'#252524',4)
            line(pts[:2],tint(co,1.4),3)
    for j in range(-32,32):
        a=j*.022
        poly([point(a,190),point(a+.022,190),point(a+.022,285),point(a,285)],tint('#393931',U(.72,1.3)))
        line([point(a,190),point(a,285)],'#151c1d',3)
    for rad,col,width in [(0,'#242925',23),(-11,'#b5a388',5),(40,'#39372f',10),(57,'#b4a38c',4),(188,'#302f2a',14),(176,'#b5a486',4),(-97,'#2d332e',17),(-102,'#afa188',4),(-49,'#333c36',12)]:
        line([point(a/1000,rad) for a in range(-730,730,2)],col,width)
    for j in range(-18,19):
        a=j*.042
        line([point(a,-116),point(a,0)],'#2c332e',29)
        line([point(a-.003,-122),point(a-.003,0)],'#7e7660',6)
        x,y=point(a,-117)
        el(x,y,20,14,'#303b34')
        el(x-4,y-8,15,6,'#9d8968')
    save('bridge1')
def roof(x,y,w,c='#303437',flare=.125):
    # Individual fired tiles follow the lifted corners.
    def plane(z,k):
        return (x+z*w*(.404+.096*k),y+w*(k*.195-flare*abs(z)**5*(.55+.45*k)+.017*z))
    def band(v):return [plane(i/40,v) for i in range(-40,41)]
    poly([*band(0),*band(1)[::-1]],c)
    for i in range(138):
        z=i/69.-1
        line([plane(z,0),plane(z,1)],tint(c,U(1.2,2.18)),w*.003)
    for i in range(11):
        line(band(i/11),tint(c,1.1),w*.001)
    for j,k,l in [(1,.026,1.),(.96,.005,2.4),(0,.018,.67),(-.045,.006,2.4)]:
        line(band(j),tint(c,l),w*k)
    for i in [-1,1]:
        px,py=plane(i,0)
        poly([(px-i*w*.067,py+w*.023),(px+i*w*.033,py-w*.043),(px+i*w*.018,py+w*.005),(px,py+w*.012)],tint(c,.8))
        line([plane(i,0),plane(i,1)],tint(c,.71),w*.019)
        line([plane(i,0),plane(i,1)],tint(c,1.96),w*.005)
    for i in range(71):
        X,Y=plane(i/35-1,1)
        el(X,Y,w*.0047,w*.0052,tint(c,U(1.2,1.87)))
def house(x,y,w,high=2,flare=.09):
    dark='#25282a'
    red=pick(['#5f3421','#48291c','#773c26','#44322c'])
    plaster=pick(['#e4d3b0','#faf0d6','#c8b697','#d8d1c1'])
    for j in range(high):
        Y=y-(j+1)*w*.207
        rect(x-w*.391,Y,w*.782,w*.212,plaster)
        rect(x-w*.31,Y,w*.62,w*.211,red)
        for post in range(-4,5):
            X=x+post*w*.068
            rect(X-w*.028,Y,w*.056,w*.14,dark)
            for k in range(6):rect(X+w*(k-3)*.009,Y,w*.002,w*.135,tint(red,1.44))
            for k in range(3):rect(X-w*.028,Y+w*(.04+.033*k),w*.05,w*.004,tint(red,1.39))
        for k in range(-2,3):rect(x+w*(k*.151-.007),Y,w*.014,w*.207,tint(red,.67))
        rect(x-w*.38,Y,w*.76,w*.031,tint(dark,1.6))
        for side in [-1,1]:
            X=x+w*.34*side
            line([(X,Y),(X,Y+.068*w)],'#391512',w*.003)
            el(X,Y+.08*w,w*.022,w*.029,'#bb3312')
            el(X-.006*w,Y+.079*w,.012*w,.026*w,'#ef5a14')
            line([(X,Y+w*.109),(X,Y+.126*w)],'#b7210e',w*.004)
        roof(x,Y-w*.183,w,dark,flare)

def foliage(X,Y,sz,col,ng=58):
    for j in range(ng):
        q=U(0,2*pi)
        rad=U(.14,1.)
        x=X+sz*cos(q)*rad
        y=Y+.69*sz*sin(q)*rad
        b=U(.76,1.23)*(.92-.25*sin(q)*rad)
        rr=sz*U(.04,.235)
        el(x,y,rr,rr*.76,tint(col,b))
        for k in range(9):
            xx,yy=x+U(-rr,rr),y+U(-rr,rr)
            rad=sz*U(.017,.085)
            poly([(xx,yy),(xx+rad*2,yy-rad),(xx+.5*rad,yy+rad)],tint(col,b*U(.8,1.36)))

def tree(x,y,s,col,age=5,autumn=False):
    def arm(X,Y,a,z,level):
        bark='#3a3028' if autumn else '#22322e'
        coords=[(X,Y)]
        for i in range(4):
            a+=U(-.28,.28)
            X+=sin(a)*z*.25
            Y-=cos(a)*z*.25
            coords.append((X,Y))
        w=.025*z*(level+.8)
        line(coords,bark,w)
        line([(xx-w*.36,yy) for xx,yy in coords],tint(bark,1.7),w*.16)
        if level>0:
            for d in [-1,1]:
                arm(X,Y,a+U(.19,.78)*d,z*U(.6,.86),level-1)
            if level>=3:
                arm(*coords[2],a+pick([-1,1])*U(.61,1.08),z*.61,level-1)
        else:
            foliage(X,Y,z*1.18,tint(col,U(.71,1.27)))
    arm(x,y,U(-.2,.2),s*.322,age)

def plates():
    page()
    for i in range(24):
        x=U(-40,3900)
        tree(x,1670,U(420,960),pick(['#698579','#4b6863','#365751']),3)
    for i in range(17):
        house(i*247,1700,U(290,545),pick([1,2]))
    for side in [1,-1]:
        for i in range(4):
            x=1920+side*(1125+290*i)
            tree(x-260*side,1720,700+i*215,'#28443e',4)
            house(x,1770,490+146*i,2,.132)
    house(598,1740,748,2,.16)
    house(3424,1570,598,3,.148)
    for i in range(56):
        foliage(i*72,1705,U(93,157),'#193736',24)
    save('bridge0')
    page()
    for i in [-1,1]:
        tree(1920+i*1850,1910,2190,'#162c2a',5)
        for j in range(100):
            x=1920+i*U(1270,2050)
            y=U(-200,60)+.34*(1820-abs(x-1920))
            if j<64:foliage(x,y,U(78,253),'#1b322f')
            else:
                for l in range(3):
                    X=x+U(-64,64)
                    coords=[(X+sin(k*.17)*11-k*1.5,y+k*17) for k in range(int(U(22,61)))]
                    line(coords,'#263e34',2)
                    for X,Y in coords:
                        poly([(X,Y),(X+U(-8,9),Y+9),(X+U(-23,12),Y+42)],pick(['#223d33','#324337','#515b44']))
    save('bridge2')
    page()
    for i in range(18):
        x=i*241
        dist=abs(x-1920)/1920
        tree(x,1615,U(620,876)+640*dist**2,'#d38b1d',4,True)
    for i in range(10):
        x=i*434
        house(x,1760,U(480,820),2)
    save('village0')
    page()
    for i in range(44):
        x=i*93
        y=4438.8-sqrt(3261.6**2-(x-1920)**2)
        foliage(x,y+270,250,'#a1510d',96)
        tree(x,2130,2190-y,'#e58d0d',4,True)
    for i in range(63):
        x=i*62
        y=4438.8-sqrt(3261.6**2-(x-1920)**2)
        foliage(x,y+166,180,'#ed9e0d',107)
    save('village1')
    page()
    house(1360,2495,1690,2,.103)
    house(2834,2580,1360,2,.117)
    for i in [0,1]:
        tree(3750*i+60,2200,2090,'#eba516',6,True)
        for j in range(40):
            x=U(25,1200)
            foliage(x if not i else 3840-x,U(-214,106)-.16*x,240,'#e69b05',95)
    save('village2')
if __name__=='__main__':
    sprites()
    arch()
    plates()
