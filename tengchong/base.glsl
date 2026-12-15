#version 330
in vec2 st;
out vec4 frag;
uniform float t,u,height,captionFade;
uniform int shot,caption;
uniform sampler2D randoms,words,back,mid,front,hero;
const float PI=3.14159265359,R=1.51;
const vec2 O=vec2(0.,2.055);
const vec3 bone=vec3(.995,.93,.807),ink=vec3(.072,.09,.10);
#define S smoothstep
#define sat(a) clamp(a,0.,1.)
float sq(float a){return a*a;}
float bell(float a){return exp(-a*a);}
float edge(float s){return S(-.85/height,.85/height,s);}
float stroke(float p,float w){return edge(w-abs(p));}
float curve(vec2 p){return R-length(p-O);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
vec4 rand(vec2 p){return textureLod(randoms,(p+.5)/1024.,0.);}
float n(vec2 p){vec2 f=fract(p);return rand(floor(p)+f*f*(3.-2.*f)).r;}
float h(vec2 p){return rand(floor(p)).g;}
float fb(vec2 p){
    float v=0.,a=.51;
    for(int i=0;i<6;i++){v+=a*n(p);p=mat2(1.66,1.21,-1.21,1.66)*p+17.4;a*=.5;}
    return v;
}
float turb(vec2 p){
    float v=0.,a=.46;
    for(int i=0;i<7;i++){v+=a*abs(2.*n(p)-1.);p=mat2(1.88,1.,-1.,1.88)*p+18.4;a*=.57;}
    return v;
}
vec3 blend(vec3 a,vec4 b){return mix(a,b.rgb,b.a);}
vec2 uv(vec2 p){return vec2(p.x*.5625+.5,p.y);}
vec4 plate(sampler2D tex,vec2 q){return texture(tex,q);}
vec3 dust(vec2 p,vec3 c,float amt){
    for(int j=0;j<3;j++){
        float z=float(j);vec2 a=p*(32.-z*11.)+vec2(.23*t,t*(.84+z*.23));
        vec4 r=rand(floor(a));
        vec2 b=fract(a)-.2-.6*r.yz+.12*sin(t*3.+r.w*25.);
        float k=length(b);
        c+=amt*vec3(1.,.57,.24)*S(.8,1.,r.x)*(.85*bell(k/(.03+.011*z))+.08*bell(k/.2));
    }
    return c;
}
float rain(vec2 p){
    float v=0.;
    for(int i=0;i<3;i++){
        float z=float(i);
        vec2 q=vec2(p.x+.21*p.y,p.y-t*(1.45+z*.42))*vec2(95.-24.*z,23.-6.*z);
        vec4 k=rand(floor(q));
        v+=S(.69,.98,k.x)*bell((fract(q.x)-k.y)*11.)*bell((fract(q.y)-.5)*3.5);
    }
    return v;
}
