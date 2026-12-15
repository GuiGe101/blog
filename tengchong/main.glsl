void main(){
    vec2 p=vec2((st.x-.5)*16./9.,st.y);
    float d=curve(p);
    float a=atan(p.x,O.y-p.y);
    vec3 c;
    if(shot<2||shot==23||shot==24)c=fire(p,d,a);
    else if(shot==2||shot==22)c=contour(p,d,a);
    else if(shot==4||shot==5)c=pool(p,d,a);
    else if(shot==6||shot==21)c=mineral(p,d,a);
    else if(shot>=10&&shot<=20&&shot!=13&&shot!=19)c=craft(p,d,a);
    else if(shot==25)c=landscape(p,d);
    else c=scenic(st);
    if(caption>0){
        float y=caption==5?.292:.298;
        float s=caption==5?.815:.659;
        vec2 q=(p-vec2(0.,y))/vec2(s,s*.5)+.5;
        vec4 text=texture(words,q);
        bool dark=shot==3||shot==7||shot==11||shot==12||shot==19||shot==25;
        float alpha=caption==5?S(19.86,20.49,t):captionFade;
        c=mix(c,dark?ink:bone,text.a*alpha);
        if(caption==5&&text.g<.56)c=mix(c,text.rgb,text.a*alpha);
    }
    c*=1.02-.158*dot(p-vec2(0.,.47),p-vec2(0.,.47));
    vec2 graincoord=p*1310.+vec2(243.,78.);
    vec3 gr=rand(graincoord).rgb-.5;
    float paper=n(p*880.)+.5*n(p*521.)-.75;
    c+=.054*gr.rrr+.014*gr+.036*paper;
    frag=vec4(c,1.);
}
