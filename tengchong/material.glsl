vec3 fire(vec2 p,float d,float a){
    vec2 q=vec2(a*R-.045*t,sqrt(abs(d)+.0001)*.8+t*.026);
    float v=turb(q*6.+fb(q*4.+t*.067));
    float v2=turb(q*23.+2.*v+vec2(0.,.05*t));
    float lava=sat(1.06-2.55*(v*.61+v2*.39));
    vec3 rock=vec3(.05,.034,.042)*(.68+v)+vec3(1.4,.31,.034)*pow(lava,2.)+vec3(1.,1.,.45)*pow(lava,6.);
    float patch=fb(vec2(a*4.+.17*t,2.))+fb(vec2(a*19.,t*.21))*.25;
    float rim=exp(-abs(d)*36.);
    float shine=bell((p.x+.56-.31*t)*2.15);
    if(shot==0||shot==24){
        float light=shot==0?S(.0,.85,u):1.;
        float x=shot==0?p.x+.64-.8*u:p.x-.31;
        vec3 heat=vec3(1.,.28,.055);
        vec3 c=vec3(.028,.023,.033)+heat*(.12*bell((p.y-.6)*4.)+.21*rim)*patch*light;
        c=mix(c,rock*(.056+.12*light),edge(d));
        c+=heat*light*(.045*bell(d*9.)+1.4*bell(d*420.)+.28*rim)*S(1.6,.05,abs(x))*(.38+patch);
        c+=vec3(1.,.57,.19)*light*(2.*bell(d*210.)*bell(x*3.)+.54*bell(d*34.)*bell(x*5.));
        c+=vec3(1.8,1.35,.9)*light*bell(d*46.)*bell(x*16.);
        return dust(p,c,.26*light);
    }
    vec3 c=mix(vec3(.117,.034,.026),vec3(.85,.25,.055),exp(min(d*5.,0.))*patch);
    c+=vec3(.27,.115,.016)*fb(p*6.+vec2(0,t*.4));
    c=mix(c,rock*(.7+.7*shine)+vec3(.42,.1,.016)*rim,edge(d+(v-.35)*.015));
    c+=vec3(1.2,.56,.143)*(.55*rim+bell(d*340.)+.45*bell(d*86.))*(.4+patch);
    return dust(p,c,1.35);
}
vec3 contour(vec2 p,float d,float a){
    float z=fb(p*3.+vec2(.06*t,2.));
    float val=d*(1.+(z-.5)*1.12)+.005*n(p*92.);
    float v=val*52.-t*3.65;
    float w=length(vec2(dFdx(v),dFdy(v)));
    float s=abs(fract(v)-.5);
    float lines=1.-S(.022,.041+w,s);
    vec3 c=mix(vec3(.70,.19,.094),vec3(.3,.08,.06),sat(d*2.+.1))* (.72+.45*z);
    c=mix(c,bone,.76*lines*S(.035,.18,abs(d))*(1.-.78*bell(p.x*2.6)*bell((p.y-.3)*5.)));
    c+=vec3(.4,.24,.1)*bell(d*12.);
    c=mix(c,bone,stroke(d,.0025));
    c=mix(c,bone,stroke((fract(a*140.+t)-.5)/90.,.00043)*step(0.,d)*step(d,.019+.016*step(.8,fract((a*140.+t)*.2+.1))));
    return c;
}
vec3 craft(vec2 p,float d,float a){
    float k=fb(p*3.+vec2(.07*t,0.));
    bool red=shot==10||shot==20;
    bool china=shot==11;
    bool roof=shot==12;
    bool yellow=shot==16||shot==18;
    bool fan=shot==15;
    vec3 air=mix(vec3(.035,.103,.116),vec3(.28,.438,.445),sat(k*1.25+.22*p.y-.18));
    if(china||roof)air+=vec3(.5,.467,.397);
    if(fan||yellow||shot==17)air=mix(vec3(.085,.055,.024),vec3(.56,.24,.05),sq(k)*1.09);
    if(shot==14)air=vec3(.126,.014,.015)+.23*k*vec3(1.,.4,.11);
    float angle=a+.153*t;
    float rib=fract(angle*(fan?21.:12.));
    vec2 q=vec2(angle*R,d);
    float fiber=fb(q*vec2(327.,28.))*.35+fb(q*185.)*.26+.39*fb(q*12.);
    float sheen=bell((p.x-.46+u*.62)*4.);
    float r=abs(rib-.5);
    vec3 c=vec3(.96,.198,.042)*(.77+.51*(fiber-.47)+.16*sheen+.22*(rib-.5));
    if(fan)c=vec3(.98,.809,.54)*(.62+.3*rib+.24*fiber);
    if(red||fan){
        c*=1.-(.18+.2*sat(d*2.))*r*2.;
        c+=vec3(.4,.22,.11)*bell((r-.46)*49.);
        c*=1.-.78*bell((r-.495)*66.);
        c*=1.-.49*bell((d-.008)*428.)-.33*bell((d-.024)*912.);
        c+=vec3(.2,.185,.079)*stroke(d-.031,.0012);
        if(red){
            c+=vec3(.28,.087,.017)*sheen;
            c*=1.-.19*bell((d-.169)*277.);
            float threading=abs(d-.17-.048*(1.-2.*r));
            c+=vec3(.32,.186,.06)*stroke(threading,.00074);
            c+=.22*stroke(d-.165,.00087);
        }
    }else if(china){
        float v=.054*sin(angle*67.);
        c=vec3(.917,.921,.87)*(.85+.27*fiber);
        float blue=stroke(d-.016,.011)+stroke(d-.042,.0033)+stroke(d-.2,.004);
        blue+=stroke(d-.113-v,.0041)+stroke(d-.113+v,.002);
        for(int j=0;j<5;j++){
            vec2 z=vec2((fract(angle*10.663)-.5)*.145,d-.113);
            z=rot(1.25664*float(j))*z;
            blue+=S(.017,.011,length((z-vec2(0.,.021))*vec2(1.62,.71)));
        }
        c=mix(c,vec3(.039,.167,.35)*(.61+fiber),sat(blue));
    }else if(roof){
        float tube=fract((a+.14*t)*14.)-.5;
        float v=sqrt(sat(1.-sq(tube*2.)));
        float glint=bell((tube+.215)*11.);
        float row=fract((d+.017*v)*10.);
        c=vec3(.12,.166,.184)*(.54+fiber)*(1.+v-tube+.59*glint);
        c*=.32+.68*S(0.,.31,row);
        c+=vec3(.3,.335,.34)*(glint*sat(fiber-.16)+.5*bell((row-.948)*39.))*v;
        d-=.014*(1.-v);
    }else if(yellow){
        float rip=fb(vec2(a*39.+5.*u,17.));
        d+=(rip-.55)*.041-.048*bell((a+.18-.13*u)*73.);
        float theta=atan(p.x+.27-u*.34,1.42-p.y);
        float z=fb(vec2(258.*theta,7.*d));
        float vein=sin(theta*854.+z*2.5)*.5+.5;
        float l=fb(vec2(16.*theta,d*3.6))+.3*z+.09*vein;
        c=mix(vec3(.885,.293,.008),vec3(1.,.948,.256),sat(l-.22+.33*sheen));
        c*=.88+.15*fiber+.102*vein-.24*pow(1.-vein,8.);
        if(shot==16)c*=vec3(.785,.928,.468);
        c+=vec3(.31,.28,.112)*bell(d*82.);
    }else if(shot==17){
        float growth=fb(q*5.)*.83+.17*fb(q*74.);
        float band=fract(d*(66.+growth*24.)+growth*5.);
        c=mix(vec3(.223,.101,.054),vec3(.89,.548,.26),(.19+fiber*.72+.24*band)*S(.0,.16,band));
    }else{
        c=vec3(.55,.037,.006)*(.52+.82*fiber+sheen*.46);
        c+=vec3(1.,.595,.211)*(.72*bell((d-.023)*138.)+.37*bell((d-.045)*43.))*(.28+sheen);
        c*=1.-.91*S(.049,.104,d);
        c+=vec3(.4,.096,.033)*exp(-d*d*114.);
    }
    c=mix(air,c,edge(d));
    c+=vec3(.56,.395,.216)*bell(d*481.);
    if(red||roof)c+=.23*rain(p);
    return c;
}
vec3 mineral(vec2 p,float d,float a){
    vec2 q=vec2(a-.075*t,sqrt(abs(d)+.001)*.61);
    float z=fb(5.*q+fb(q*4.3));
    float w=turb(6.*q+z*3.);
    float v=fb(q*8.+w*1.7);
    vec3 air=mix(vec3(.015,.062,.07),vec3(.143,.304,.305),exp(-abs(d)*6.));
    vec3 c=mix(vec3(.016,.15,.126),vec3(.51,.85,.64),sat(w*.86+z*.51+v*.58-.36));
    c=mix(c,vec3(.94,.98,.79),.62*S(.53,.8,w)*v);
    c*=.6+.42*bell((d-.08)*5.);
    c+=vec3(.29,.46,.4)*bell((d-.019)*39.);
    c+=vec3(.84,.93,.85)*bell((d-.014)*140.)*bell((p.x-.54+u*.9)*3.);
    return mix(air,c,edge(d))+vec3(.65,.77,.67)*bell(d*340.);
}
vec3 pool(vec2 p,float d,float a){
    vec2 q=vec2(a*R+.037*t,sqrt(abs(d)+.0004));
    float z=fb(p*3.+vec2(-.13,.35)*t+fb(3.*p-t*.1));
    float v=fb(p*8.+vec2(-.14,.39)*t+2.*z);
    vec3 mist=mix(vec3(.028,.107,.13),vec3(.71,.79,.74),sat((z*.83+v*.55)*(.37+p.y*.86)));
    float water=fb(q*9.+t*.29+vec2(fb(q*12.-t*.4),fb(q*7.+t*.33)));
    float caustic=abs(water-.48);
    vec3 c=mix(vec3(.015,.135,.147),vec3(.44,.875,.76),sat(.9-abs(d)*1.6+water-.5));
    c+=vec3(.54,.65,.52)*(.32*bell(caustic*38.)+.16*bell((water-.61)*33.));
    c+=.36*vec3(.8,.95,.9)*S(.49,.79,water)*bell(d*7.);
    if(shot==5){
        c=vec3(.022,.044,.062)+vec3(.056,.14,.18)*water;
        mist=vec3(.018,.026,.037)+.09*z;
        c+=(.56+.41*cos(vec3(1.,3.,4.)+d*28.+a*7.+v*4.))*(.76*exp(-abs(d)*15.)+.15)*(.58+z);
    }
    c=mix(mist,c,edge(d+(shot==4?.012*(water-.5):0.)));
    c+=vec3(.7,.94,1.)*(.56*bell(d*244.)+.26*bell(d*21.));
    for(int j=0;j<4;j++){
        float m=float(j);
        vec2 k=p*(18.-4.*m)+vec2(2.7*m,t*(1.5+m*.63));
        vec4 id=rand(floor(k));
        vec2 off=fract(k)-.5+.5*(id.rg-.5)+.076*sin(4.*t+id.a*14.);
        float rad=.027+id.b*id.b*.15;
        float r=length(off)/rad;
        float op=S(.56,.92,id.w)*(shot==4?S(-.06,.14,d):1.);
        float light=bell(length(off/rad+vec2(.44,.58))*4.);
        c+=op*(vec3(.65,.88,.94)*(.5*bell((r-.94)*13.)+.25*bell((r-.74)*6.))*(.45+.44*cos(atan(off.y,off.x)+1.1))+light);
    }
    return c;
}
