vec3 marsh(vec2 p){
    float k=fb(p*3.+vec2(.01*t,0.));
    float horiz=.344+.012*sin(8.*p.x+.18*t);
    float waterline=.604+.012*sin(13.*p.x+.22*t)+.015*sin(4.*p.x-.13*t);
    float ground=.776+.02*sin(4.*p.x+2.*k)+.013*sin(21.*p.x);
    float skyY=waterline+.028*sin(8.*p.x);
    vec3 sky=mix(vec3(.222,.36,.37),vec3(.76,.73,.61),sat((p.y-skyY)*2.8));
    float dist=(p.y-waterline)/(ground-waterline);
    float reflection=fb(vec2(p.x*8.+.23*sin(28.*p.y+t),p.y*49.+t*.044));
    vec3 water=mix(vec3(.042,.192,.183),vec3(.222,.432,.35),sat((reflection-.25)*2.));
    water+=.11*vec3(.7,.64,.43)*exp(-abs(p.y-waterline)*17.);
    water+=.11*bell((reflection-.52)*35.)*S(.62,.78,p.y)*S(ground+.03,waterline,p.y);
    vec3 c=mix(sky,water,S(waterline-.006,waterline+.003,p.y));
    for(int i=0;i<23;i++){
        float z=float(i);
        float x=fract(z*.61803398875)*1.31-.15;
        float scale=.22+.32*fract(z*.39419);
        float horizon=skyY+.006*sin(z*3.);
        float tree=sat(.12*scale-abs(p.x-x))*S(horizon-.013*scale,horizon,p.y);
        float detail=fb(vec2((p.x-x)*48./scale,(p.y-horizon)*42./scale));
        c=mix(c,vec3(.042,.112,.083)+.15*detail,tree);
        float lilyX=fract(z*.3576)*1.25-.1;
        float lilyY=.632+.022*fract(z*.173);
        vec2 v=(p-vec2(lilyX,lilyY))/vec2(.012*scale,.0038*scale);
        float radial=length(v);
        float leaf=sat((1.06-radial)*55.);
        leaf*=step(.03,abs(v.x)-.004);
        vec3 lily=vec3(.27,.389,.187)+.14*fb(vec2(v.x*15.,v.y*12.));
        c=mix(c,lily,leaf*S(.79,.65,ground-p.y));
        float reflectionLeaf=bell((p.x-lilyX+.0015*sin(t*2.+z))*(.64/(.006*scale)))*bell((p.y-(1.264-lilyY))*(.56/(.0026*scale)));
        c+=vec3(.17,.24,.12)*reflectionLeaf*S(.95,.49,reflection);
    }
    float land=S(ground-.004,ground+.004,p.y);
    vec3 grass=mix(vec3(.12,.195,.114),vec3(.37,.37,.219),fb(p*30.));
    c=mix(c,grass,land);
    c+=vec3(.29,.318,.173)*bell((p.y-ground)*100.);
    return c;
}

vec3 scenic(vec2 p){
    bool bridge=(shot==13);
    bool village=(shot==19);
    bool rainshot=(shot==9);
    if(shot==8){
        vec3 c=marsh(p);
        vec2 q=(p-vec2(.55,.631)+vec2(.16*u,0.))/vec2(.128,.118)+.5;
        vec4 boat=plate(hero,q);
        return blend(c,boat);
    }
    if(bridge){
        vec4 far=plate(back,p);
        vec4 arch=plate(mid,p);
        vec4 near=plate(front,p);
        vec3 c=mix(vec3(.027,.056,.058),vec3(.26,.35,.32),sat((p.y-.09)*.42));
        c=blend(c,far);
        c=blend(c,arch);
        c=blend(c,near);
        float waterline=.845+.002*sin(p.x*18.+t*1.8);
        float rip=fb(vec2(p.x*75.+.13*sin(t+p.y*40.),p.y*27.+t*.13));
        vec3 water=mix(vec3(.059,.123,.117),vec3(.3,.35,.29),.4*sat(rip));
        water+=.27*bell((rip-.58)*50.)*bell((p.y-waterline-.006*sin(p.x*180.))*168.)*step(.43,fract(p.x*66.));
        c=mix(c,water,S(waterline-.008,waterline+.008,p.y));
        c=blend(c,plate(hero,(p-vec2(.52,.698))/vec2(.092,.142)+.5));
        return c;
    }
    if(village){
        vec4 far=plate(back,p);
        vec4 leaf=plate(mid,p);
        vec4 roof=plate(front,p);
        vec3 c=mix(vec3(.052,.107,.102),vec3(.47,.36,.194),sat((p.y-.06)*.32));
        c=blend(c,far);c=blend(c,leaf);c=blend(c,roof);
        return c;
    }
    float cloud=fb(vec2(p.x*3.1+.018*t,p.y*3.8-.012*t));
    vec3 sky;
    if(rainshot) sky=mix(vec3(.084,.145,.16),vec3(.36,.39,.345),sat((p.y-.22)*1.8+cloud*.56));
    else sky=mix(vec3(.21,.284,.294),vec3(.78,.598,.36),sat((p.y-.19)*2.4+cloud*.24));
    sky+=vec3(.41,.25,.115)*bell((p.y-.2-cloud*.21)*5.);
    vec3 c=sky;
    float sun=length((p-vec2(.72,.23))*vec2(1.,1.3));
    c=mix(c,vec3(1.,.73,.39),exp(-sun*8.)*sat((1.-sun)*.35));
    float farline=.405+.13*bell((p.x-.5)*1.75)+.025*sin(13.*p.x)+.012*sin(37.*p.x);
    float far=S(farline-.008,farline+.008,p.y);
    vec3 mountain=vec3(.121,.213,.183)+.105*fb(p*12.);
    c=mix(c,mountain,far);
    float dx=abs(p.x-.5);
    float craterLine=.327+.78*dx+.036*bell(dx/.052)-.069*bell((dx-.073)/.022);
    float volcano=S(craterLine-.005,craterLine+.005,p.y);
    float strata=sin((p.y-craterLine)*68.+fb(p*11.)*3.);
    vec3 volcanic=vec3(.075,.136,.112)+.09*fb(vec2(p.x*6.,p.y*9.));
    volcanic+=vec3(.035,.045,.036)*(.5+.5*strata);
    float caldera=bell((dx-.074)*155.)*bell((p.y-.325)*110.);
    volcanic+=vec3(.22,.184,.116)*caldera;
    c=mix(c,volcanic,volcano);
    c+=vec3(.38,.27,.15)*bell((p.y-craterLine)*155.)*sat(volcano*.8+.08);
    float midline=.515+.12*bell((p.x-.52)*2.)+.018*sin(8.*p.x)+.012*sin(24.*p.x);
    float mid=S(midline-.007,midline+.007,p.y);
    c=mix(c,vec3(.096,.164,.129)+.07*fb(p*19.+3.),mid);
    float frontline=.7+.029*sin(7.*p.x)+.013*sin(29.*p.x);
    float fg=S(frontline-.006,frontline+.006,p.y);
    c=mix(c,vec3(.047,.088,.064)+.038*fb(p*36.),fg);
    if(!rainshot){
        vec2 q=(p-vec2(.794,.228))/vec2(.057,.126)+.5;
        vec4 balloon=plate(hero,q);
        c=blend(c,balloon);
    }
    if(rainshot){
        float houseTop=.413+.027*sin(p.x*18.);
        float houseBottom=.82;
        float building=step(.64,p.y)*step(p.y,houseBottom)*step(.12,p.x)*step(p.x,.62);
        float X=(p.x-.12)/.5;
        float roofline=.48-.15*X-.18*sin(3.14159*X);
        float roof=step(roofline-.007,p.y)*step(p.y,houseTop)*step(.09,p.x)*step(p.x,.65);
        c=mix(c,vec3(.079,.095,.083),building*.93);
        c=mix(c,vec3(.135,.104,.069),roof*.96);
        for(int i=0;i<7;i++){
            float x=.17+float(i)*.067;
            float win=bell((p.x-x)*148.)*S(.55,.54,p.y)*S(p.y,.8,p.y)*step(p.y,.72);
            c=mix(c,vec3(.76,.43,.15),win*.62);
        }
        c=mix(c,vec3(.025,.043,.041),sat(.42*rain(p)));
        vec2 q=vec2((p.x-.5)*16./9.,p.y);
        float dome=curve(q);
        float ribs=.11+.89*pow(abs(sin(atan(q.x,O.y-q.y)*13.+.17)),.62);
        vec3 cloth=vec3(.63,.053,.018)*ribs;
        cloth+=vec3(.26,.05,.012)*fb(vec2(p.x*18.,p.y*74.));
        c=mix(c,cloth,edge(dome+.019));
        c+=vec3(.96,.54,.17)*stroke(dome,.0031);
        c+=vec3(.16,.028,.009)*bell(dome*300.)*edge(dome-.002);
        c=blend(c,plate(hero,(p-vec2(.773,.708))/vec2(.105,.163)+.5));
    }
    return c;
}
