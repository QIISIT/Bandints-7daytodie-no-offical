// Red Mile • authored procedural materials. All patterns below are mathematical or
// hand-drafted vector paths. There are no image inputs or external art dependencies.
// C++17, cairo, libpng, optional OpenMP. See make-textures.sh.
#include <cairo/cairo.h>
#include <png.h>
#include <algorithm>
#include <array>
#include <cstdint>
#include <cmath>
#include <cstring>
#include <filesystem>
#include <iostream>
#include <vector>
#include <string>
#include <random>
#include <stdexcept>
using namespace std;
namespace fs=std::filesystem;
using U=uint32_t;
using Byte=uint8_t;
#ifdef RM_ULTRA
constexpr int detail=2;
#else
constexpr int detail=1;
#endif
constexpr float pi=3.14159265359f,tau=2*pi;
inline float sat(float x){return max(0.f,min(1.f,x));}
inline float lerp(float a,float b,float t){return a+(b-a)*t;}
inline float sc(float x){return x*x*(3-2*x);}
inline float smooth(float a,float b,float x){return sc(sat((x-a)/(b-a)));}
inline float sq(float x){return x*x;}
inline float fract(float x){return x-floorf(x);}
inline float dist(float x,float y){return sqrtf(x*x+y*y);}
inline float band(float x,float f,float w){return smooth(f+w,f-w,abs(x));}
inline float tooth(float x){return abs(fract(x)-.5f)*2.f;}
inline U avalanche(U s){s^=s>>16;s*=0x7feb352dU;s^=s>>15;s*=0x846ca68bU;return s^(s>>16);}
inline float dice(int x,int y,U seed=1234){
    return (avalanche(U(x)*0xcc9e2d51u ^ U(y)*0x735a2d97u ^ seed)>>8)*(1.f/16777216.f);
}
inline float noise(float x,float y,U seed=556){
    int i=int(floorf(x)),j=int(floorf(y));
    float a=sc(x-i),b=sc(y-j);
    return lerp(lerp(dice(i,j,seed),dice(i+1,j,seed),a),lerp(dice(i,j+1,seed),dice(i+1,j+1,seed),a),b);
}
inline float cloud(float x,float y,U seed=423,int count=6,float persistence=.53f){
    float sum=0,amp=1;
    for(int i=0;i<count;i++){
        sum+=amp*(noise(x,y,seed+i*101)-.5f);
        float t=x*1.818f-y*.891f+47.f;
        y=x*.891f+y*1.818f+13.f;x=t;amp*=persistence;
    }
    return sum;
}
struct C {
    float r,g,b;
    C():r(0),g(0),b(0){}
    C(float R,float G,float B):r(R),g(G),b(B){}
    C operator*(float t)const{return C(r*t,g*t,b*t);}
    C operator+(const C& t)const{return C(r+t.r,g+t.g,b+t.b);}
    C operator+(float t)const{return C(r+t,g+t,b+t);}
};
inline C mix(C a,C b,float f){return a*(1-f)+b*f;}
inline Byte byteof(float x){return (Byte)clamp((int)(x+.5f),0,255);}
struct Texel {C ink;float z,rough,metal;};
static void savepng(fs::path p,const vector<Byte>& rgb,int w,int h,int channels=3) {
    fs::create_directories(p.parent_path());
    png_image im{};im.version=PNG_IMAGE_VERSION;im.width=w;im.height=h;
    im.format=channels==3?PNG_FORMAT_RGB:PNG_FORMAT_RGBA;
    if(!png_image_write_to_file(&im,p.c_str(),0,rgb.data(),0,nullptr))throw runtime_error("cannot write "+p.string());
}
struct Mask {
    int w,h; cairo_surface_t* surface;cairo_t* g;unsigned char* data;int stride;
    Mask(int width,int height):w(detail*width),h(detail*height) {
        surface=cairo_image_surface_create(CAIRO_FORMAT_A8,w,h);
        g=cairo_create(surface);cairo_scale(g,w,h);
        cairo_set_source_rgba(g,1,1,1,1);cairo_set_line_cap(g,CAIRO_LINE_CAP_ROUND);cairo_set_line_join(g,CAIRO_LINE_JOIN_ROUND);
        data=cairo_image_surface_get_data(surface);stride=cairo_image_surface_get_stride(surface);
    }
    ~Mask(){cairo_destroy(g);cairo_surface_destroy(surface);}
    Mask(const Mask&)=delete;
    void fresh(){cairo_surface_flush(surface);}
    void ink(float v=1){cairo_set_source_rgba(g,1,1,1,v);}
    void curve(float a,float b,float c,float d,float e,float f){cairo_curve_to(g,a,b,c,d,e,f);}
    void m(float x,float y){cairo_move_to(g,x,y);}
    void l(float x,float y){cairo_line_to(g,x,y);}
    void close(){cairo_close_path(g);}
    void fill(){cairo_fill(g);}
    void stroke(float width){cairo_set_line_width(g,width);cairo_stroke(g);}
    void dot(float x,float y,float radius){cairo_new_sub_path(g);cairo_arc(g,x,y,radius,0,tau);fill();}
    void ring(float x,float y,float radius,float width){cairo_new_sub_path(g);cairo_arc(g,x,y,radius,0,tau);stroke(width);}
    void poly(initializer_list<float> pts){
        bool first=true;auto i=pts.begin();while(i!=pts.end()){float x=*i++,y=*i++;if(first)m(x,y);else l(x,y);first=false;}close();fill();
    }
    float map(float u,float v)const {
        float a=clamp(u*w-.5f,0.f,w-1.005f),b=clamp(v*h-.5f,0.f,h-1.005f);
        int i=(int)a,j=(int)b;
        auto p=data+j*stride+i;
        return lerp(lerp(p[0],p[1],a-i),lerp(p[stride],p[stride+1],a-i),b-j)/255.f;
    }
};
struct Scars:Mask {
    Scars(int w,int h,int n,int seed,float bias=0):Mask(w,h){
        for(int i=0;i<n;i++){
            float x=dice(i,0,seed),y=dice(i,1,seed);
            float a=lerp(dice(i,2,seed)*pi,(dice(i,4,seed)-.5f)*.35f,bias);
            float dx=cosf(a),dy=sinf(a);
            float len=.002f+.17f*powf(dice(i,5,seed),6.f);
            int repeat=dice(i,7,seed)>.87f?4:1;
            for(int r=0;r<repeat;r++) {
                float L=len*(1-.14f*r);
                m(x-dy*.0019f*r,y+dx*.0019f*r);
                int seg=max(2,int(L*340));
                ink((.25f+dice(i,r+10,seed)*.73f)*(1-.09f*r));
                for(int j=1;j<=seg;j++){
                    float f=float(j)/seg,v=.0019f*r+(dice(i,j+13,seed)-.5f)*.00085f;
                    float X=x+dx*f*L-dy*v,Y=y+dy*f*L+dx*v;
                    if(dice(j,i+326,seed)>.93f)m(X,Y);else l(X,Y);
                }
                stroke(.00018f+.0016f*powf(dice(i,3+r,seed),4.f));
            }
        }
        fresh();
    }
};
struct Randoms {
    float grit,dust,sun,medium,fine,crust,pit;
    Randoms(float x,float y) {
        grit=dice(int(x*4096),int(y*4096),42312)-.5f;
        dust=cloud(x*4.1f+.32f,y*4.1f+.35f,63443);
        sun=cloud(x*8.1f,y*8.1f,7914,5);
        medium=cloud(x*36.f,y*36.f,470,5);
        fine=cloud(x*205.f,y*205.f,2055,4);
        crust=cloud(x*65.f,y*65.f,1228,6,.67f);
        pit=smooth(.48f,.66f,.6f*medium+crust*.28f+fine*.82f+.2f*grit);
    }
};
float edgeWeight(float u,float v) {return min(min(u,1-u),min(v,1-v));}
float threads(float u,float v,float freq,float type=0) {
    float x=u*freq+.08f*noise(46*u,114*v,152),y=v*freq+.11f*noise(u*93,54*v,318);
    float fx=cosf(x*tau),fy=cosf(y*tau);
    float over=smooth(-.46f,.46f,sinf(pi*(x-type*y*.32f))*sinf(pi*y));
    return lerp(fx,fy,over)*.43f+.24f*(fx+fy)+.1f*sinf(tau*1.68f*(x+y));
}
float stitch(float along,float offset,float length,float width,float skew=0) {
    float a=2.f*(fract((along-skew*offset)/length)-.5f);
    float b=offset/width;
    return smooth(1.25f,.14f,sq(a*1.22f)+sq(b));
}
// Rivet coordinates are shared with the curved sheet in gear.py.
static const float bolts[][2]={{.089f,.155f},{.911f,.155f},{.24f,.076f},{.76f,.076f},{.117f,.80f},{.883f,.80f},{.32f,.92f},{.68f,.92f}};
struct Enamel {
    Scars nicks;
    bool blue;
    explicit Enamel(bool blue=false):nicks(3072,3072,1800,471),blue(blue){ }
    Texel operator()(float x,float y)const{
        Randoms q(x,y);
        float scuff=nicks.map(x+.00068f*q.fine,y+.0008f*q.medium);
        float edge=edgeWeight(x,y),lip=band(edge-.018f,.005f,.002f);
        float g=cloud(15.f*x,15.f*y,75,6,.68f);
        float erosion=q.medium*.4f+q.crust*.44f+.17f*q.grit+.22f*g+.17f*q.sun;
        float groove=band(edge-.049f,.0023f,.0018f);
        float stripeU=y-.847f+.699f*x+.004f*q.medium+.005f*q.fine+.0021f*q.grit;
        float stripe=band(stripeU,.099f,.003f);
        float accent=band(stripeU+.129f,.007f,.0015f)*smooth(-.12f,.35f,q.crust+.28f);
        float tint=0,rust=0,recess=0;
        for(auto& b:bolts){
            float dx=x-b[0],dy=(y-b[1])*.78f;
            float d=dist(dx,dy);
            recess=max(recess,smooth(.054f,.010f,d+.009f*q.fine));
            tint=max(tint,smooth(.053f,.008f,d+.018f*q.medium));
            float run=band(dx+.004f*q.sun,.011f,.008f)*smooth(.155f,0.f,dy+.031f*q.dust)*smooth(-.018f,.018f,dy);
            rust=max(rust,run);
        }
        float sc=smooth(.085f,.7f,scuff+.15f*q.fine);
        float edgeLoss=smooth(.064f,.0f,edge+erosion*.031f-.013f*g);
        float scale=smooth(.37f,.63f,cloud(x*21.4f,y*21.4f,8928,5,.7f)+.26f*q.fine+.12f*q.sun);
        float wear=erosion*.89f+.60f*edgeLoss+.17f*lip+tint*.57f+rust*.32f+sc*.62f+.30f*scale;
        float chips=smooth(.415f,.481f,wear);
        float redUnder=smooth(.339f,.399f,wear+.07f*q.fine);
        float area=smooth(.18f,.47f,q.crust+.28f*q.medium-.16f*q.sun);
        float wornPaint=smooth(.45f,.51f,g+.32f*q.crust+.21f*q.sun+.21f*sc);
        C red=mix(C(75,23,19),C(149,48,37),sat(.63f+.52f*q.sun+.44f*q.dust+.19f*q.fine));
        if(blue)red=mix(C(11,36,57),C(41,132,156),sat(.63f+.52f*q.sun+.44f*q.dust+.19f*q.fine));
        C top=mix(red,blue?C(196,222,213):C(218,190,151),(max(stripe,accent))*(1-.92f*wornPaint));
        C oxide=mix(C(60,33,25),C(180,90,36),sat(.37f+q.crust+q.sun*.57f+q.fine*.4f));
        C base=mix(C(57,56,55),C(187,180,165),sat(.51f+g*.8f+q.fine));
        float rusted=sat(area*.95f+rust*.35f+.28f*edgeLoss+.19f*q.dust);
        float pit=smooth(.35f,.62f,erosion+.25f*scuff+.22f*q.fine);
        C c=mix(top,mix(C(53,31,29),oxide,.52f),redUnder*.83f);
        c=mix(c,mix(base,oxide,rusted),chips);
        float bright=smooth(.65f,.93f,scuff+.29f*q.fine+.28f*edgeLoss+.24f*scale);
        c=mix(c,C(224,214,194),bright*.86f);
        c=mix(c,oxide,.43f*rust+.2f*area*sat(-q.sun));
        c=c*(1+.144f*q.medium+.132f*q.fine-.14f*sc-.44f*recess-.21f*groove-.17f*pit);
        c=c+17.f*q.grit+7.f*q.crust+3.f*q.sun;
        float rough=.60f+q.medium*.07f+.09f*q.dust+q.fine*.05f+q.grit*.06f+stripe*.08f;
        rough=lerp(rough,.43f+rusted*.4f,redUnder); rough=lerp(rough,.23f,bright);
        float z=.55f+.045f*q.sun+.012f*g+.006f*q.fine+.003f*q.grit+.012f*q.dust;
        z+=.023f*stripe+.023f*accent-.032f*sc-.029f*redUnder-.089f*chips+.058f*lip-.065f*groove-.035f*q.pit-.148f*recess;
        return {c,z,rough,sat(.025f+chips*(1-rusted*.89f)+.66f*bright)};
    }
};
struct Splinters:Mask {
    // Faceted strips over broken polygon fields. No library camouflage swatches.
    Splinters():Mask(3000,3000) {
        cairo_set_operator(g,CAIRO_OPERATOR_SOURCE);
        for(int k=0;k<3;k++) for(int i=0;i<(k==0?34:k==1?54:100);i++){
            U r=311+k*551;
            float x=dice(i,1,r),y=dice(i,2,r);
            float a=.32f+dice(i,5,r)*.55f;
            if(dice(i,8,r)<.3f)a-=1.49f;
            float sz=(.21f+.75f*dice(i,3,r))*(k==0?.5f:k==1?.37f:.18f);
            float th=.1f+dice(i,4,r)*.28f;
            float px=-.4f+dice(i,6,r)*.15f;
            ink((1+int(dice(i,7,r)*4))/4.f);
            for(int ix=-1;ix<=1;ix++) for(int iy=-1;iy<=1;iy++){
                cairo_save(g);cairo_translate(g,x+ix,y+iy);cairo_rotate(g,-a);cairo_scale(g,sz,sz*th);
                if(k==2||dice(i,11,r)>.68f)poly({-.56f,-.5f,.46f,-.38f,.2f,.54f,px,.38f});
                else poly({-.62f,-.38f,.32f,-.49f,.52f,.20f,.17f,.44f,-.10f,.38f,px,1.26f,px-.13f,.13f});
                cairo_restore(g);
            }
        }fresh();
    }
};
struct Flowers:Mask {
    void rosette(float x,float y,float scale,int n) {
        cairo_save(g);cairo_translate(g,x,y);cairo_scale(g,scale,scale);
        for(int j=0;j<n;j++){
            cairo_rotate(g,tau/n);m(.19f,0);curve(.36f,-.24f,.70f,-.18f,.77f,0);curve(.70f,.18f,.36f,.24f,.19f,0);close();stroke(.049f);dot(.95f,0,.052f);
        }
        ring(0,0,.21f,.049f);dot(0,0,.056f);cairo_restore(g);
    }
    void drop(float x,float y,float angle,float size) {
        cairo_save(g);cairo_translate(g,x,y);cairo_rotate(g,angle);cairo_scale(g,size,size);
        auto shape=[&](){m(.50f,-.82f);curve(-.28f,-.89f,-.65f,-.05f,-.43f,.36f);curve(-.20f,.91f,.58f,.60f,.35f,.08f);curve(.16f,-.37f,.07f,-.56f,.50f,-.82f);close();};
        shape();stroke(.021f);
        cairo_save(g);cairo_scale(g,.84f,.84f);shape();stroke(.012f);
        cairo_scale(g,1.09f,1.09f);shape();
        double dash[]={.001,.071};cairo_set_dash(g,dash,2,0);stroke(.034f);cairo_restore(g);
        rosette(-.05f,.20f,.305f,10);rosette(-.12f,-.17f,.126f,7);
        m(-.24f,-.05f);curve(-.30f,-.21f,-.09f,-.52f,.20f,-.62f);stroke(.014f);
        m(-.02f,-.31f);curve(.025f,-.48f,.13f,-.60f,.14f,-.55f);curve(.07f,-.53f,.045f,-.27f,-.02f,-.31f);close();stroke(.012f);
        for(int j=0;j<5;j++)dot(.15f-.079f*j,-.385f+.039f*(j-2)*(j-2),.016f);
        cairo_restore(g);
    }
    Flowers():Mask(3072,3072){
        for(int j=-1;j<5;j++)for(int i=-1;i<5;i++){
            float x=(i+.46f)*.25f,y=(j+.49f)*.25f;
            drop(x-.027f,y,.51f+((i+j)&1)*pi,.148f);
            rosette(x+.096f,y,.049f,8);
            rosette(x+.082f,y+.120f,.031f,6);
            for(int n=0;n<11;n++)dot(x+.07f+.018f*sinf(n*.54f),y+.04f+.009f*n,.0017f);
        }
        for(float border:{.057f,.943f}) {
            for(int i=0;i<48;i++) rosette((i+.5f)/48,border,.009f,8);
            for(float d:{-.016f,.016f,-.020f,.020f}){m(0,border+d);l(1,border+d);stroke(.0012f);}
        }fresh();
    }
};
struct Fabric {
    const Mask &motif;
    int palette;
    static constexpr int count=3;
    Texel operator()(float x,float y)const {
        const bool scarf=palette>=3;
        Randoms q(x,y);
        float u=x+.004f*q.dust+.00068f*q.fine;
        float v=y+.006f*q.sun+.00054f*q.fine;
        float weave=threads(x,y,scarf?388:422,scarf?1:0);
        float ripU=band(tooth(x*27+.051f*q.sun),.063f,.034f);
        float ripV=band(tooth(y*27+.051f*q.sun),.063f,.034f);
        float rip=scarf?0:max(ripU,ripV);
        float fibre=cloud(u*30.f,v*690.f,4782,3)+cloud(u*640,v*39,1478,2)*.46f;
        float dis=.86f*q.fine+.5f*q.grit+q.medium*.39f+.15f*q.dust;
        float fade=smooth(.47f,.92f,dis);
        float lint=smooth(.47f,.78f,dis+.32f*fibre);
        float edge=min(y,1-y);
        float hem=band(edge-.026f,.016f,.003f);
        float holes=band(edge-.024f,.0014f,.002f);
        float white=stitch(x,edge-.0215f,.016f,.0022f,.26f);
        white+=stitch(x+.008f,edge-.033f,.016f,.0022f,-.23f);
        float stain=smooth(.08f,.88f,.65f*q.crust-q.dust+.4f*q.fine);
        float print=motif.map(u,v);
        C shirt;
        if(scarf) {
            shirt=mix(C(79,24,21),C(147,48,31),sat(.5f+q.dust+.41f*q.medium));
            if(palette==4)shirt=mix(C(10,42,62),C(37,144,176),sat(.5f+q.dust+.41f*q.medium));
            shirt=mix(shirt,palette==4?C(203,218,196):C(229,197,154),print*(1-.68f*fade)*.84f);
        }else {
            static const C palettes[3][5]={
                {{85,79,56},{50,49,41},{121,104,73},{41,39,38},{100,91,63}},
                {{169,145,111},{117,107,81},{197,181,150},{79,76,58},{139,118,90}},
                {{60,55,50},{48,45,44},{88,78,68},{32,31,33},{66,63,62}}
            };
            float index=print*4.f;
            int a=clamp(int(index),0,3);
            auto c=palettes[palette];
            shirt=mix(c[a],c[a+1],index-a);
        }
        float fray=smooth(.038f,.0f,edge+q.fine*.014f+q.sun*.009f);
        float oil=smooth(.34f,.64f,q.dust+.24f*q.crust+.14f*q.fine+.27f*q.sun);
        float relief=.65f*weave+.22f*q.fine+.31f*fibre+.28f*q.grit;
        float abrasion=sat(.11f*stain+.15f*fade+.28f*fray+.20f*lint+.07f*rip);
        C c=mix(shirt,C(207,175,132),abrasion);
        c=mix(c,C(193,153,107),white*.92f);
        c=c*(1+.18f*q.sun+.21f*q.dust-.24f*oil-.14f*holes-.06f*hem-.16f*q.pit+.21f*relief);
        c=c+6*q.fine+7*q.medium+8*q.grit+6*fibre;
        float z=.48f+.025f*q.dust+.021f*q.sun+.009f*q.medium+.01f*q.fine;
        z+=.055f*relief+.027f*rip+.05f*hem-.048f*holes+.072f*white+.044f*lint+.11f*fray*q.fine;
        if(scarf)z+=.014f*print;
        return {c,z,.82f+.12f*q.dust-.13f*oil+.04f*relief,0};
    }
};
struct Insignia {
    Mask skull{1800,2880},stripes{1800,2880};
    bool blue;
    explicit Insignia(bool variant=false):blue(variant){
        if(blue){
            // A snapped guardrail over two chevrons, embroidered in undyed thread.
            skull.poly({.13f,.205f,.48f,.205f,.398f,.325f,.493f,.319f,.328f,.493f,.13f,.493f});
            skull.poly({.87f,.205f,.64f,.205f,.506f,.365f,.615f,.357f,.516f,.493f,.87f,.493f});
            cairo_set_operator(skull.g,CAIRO_OPERATOR_CLEAR);
            for(float x:{.213f,.788f})for(float y:{.261f,.431f})skull.dot(x,y,.023f);
            skull.fresh();
            for(float v:{.564f,.711f})stripes.poly({.19f,v,.5f,v+.096f,.81f,v,.81f,v+.079f,.5f,v+.18f,.19f,v+.079f});
            stripes.fresh();return;
        }
        skull.poly({.153f,.223f,.316f,.143f,.684f,.143f,.847f,.223f,.831f,.370f,.675f,.421f,.671f,.553f,.329f,.553f,.325f,.421f,.169f,.370f});
        cairo_set_operator(skull.g,CAIRO_OPERATOR_CLEAR);
        skull.poly({.23f,.245f,.456f,.322f,.409f,.334f,.282f,.320f,.242f,.305f});
        skull.poly({.77f,.245f,.544f,.322f,.591f,.334f,.718f,.320f,.758f,.305f});
        skull.poly({.5f,.345f,.556f,.392f,.50f,.381f,.444f,.392f});
        for(int i=-1;i<2;i++) {
            float x=.5f+.091f*i;
            skull.poly({x-.014f,.564f,x-.014f,.441f,x,.435f,x+.014f,.441f,x+.014f,.564f});
        }
        skull.fresh();
        stripes.poly({.211f,.733f,.604f,.574f,.604f,.628f,.211f,.787f});
        stripes.poly({.211f,.825f,.788f,.592f,.788f,.646f,.211f,.879f});
        stripes.poly({.393f,.841f,.788f,.682f,.788f,.736f,.393f,.895f});
        stripes.fresh();
    }
    Texel operator()(float x,float y)const {
        float v=y*1.6f;
        Randoms q(x,v);
        float exitX=.5f-abs(x-.5f),exitY=.8f-abs(v-.8f);
        float diag=(exitX+exitY-.175f)*.707107f;
        float d=min({exitX,exitY,diag});
        float along=(d==exitX?v:(d==exitY?x:(exitX-exitY)*.7071f));
        float a=x+.0035f*q.medium+.0025f*q.fine+.0015f*q.grit;
        float b=y+.0023f*q.medium+.0021f*q.fine+.0012f*q.grit;
        float decal=skull.map(a,b),hash=stripes.map(a,b);
        float embroidery=threads(x,v,162,.25f);
        float stitchline=cosf((v+.0018f*q.fine+.0018f*q.medium)*tau*129);
        float warp=threads(x*.82f,v*1.27f,191,.8f);
        float holes=smooth(.36f,.61f,q.fine+.6f*q.medium+.3f*q.crust+q.grit*.46f);
        float crack=smooth(.35f,.52f,q.crust+.46f*q.fine+.32f*q.sun+.31f*q.grit);
        float wear=sat(.82f*holes+.53f*crack+.19f*sat(embroidery+.15f));
        float ridge=band(d-.022f,.026f,.003f);
        float thread=cosf(tau*(along*76.f+.65f*sin((d-.021f)*26.f)+q.fine*.22f));
        float seam=stitch(along,d-.061f,.028f,.0038f,.22f);
        float groove=band(d-.051f,.009f,.004f);
        float corner=smooth(.30f,.004f,dist(exitX,exitY));
        float oxid=dist(x-.5f,v-.118f);
        float eyelet=smooth(.096f,.050f,oxid);
        float ink=max(decal,hash)*(1-wear*.92f);
        C red=mix(C(70,14,12),C(126,31,15),sat(.57f+.55f*q.sun+q.dust));
        if(blue)red=mix(C(9,42,71),C(23,122,157),sat(.57f+.55f*q.sun+q.dust));
        C c=mix(red,blue?mix(C(229,235,212),C(103,215,220),hash):mix(C(229,205,167),C(235,158,38),hash),ink);
        c=mix(c,blue?C(166,207,206):C(194,106,61),seam);
        c=mix(c,C(182,146,97),sat(holes*.24f+corner*.14f+crack*.11f));
        c=c*(1.f+.23f*embroidery+.108f*stitchline+.08f*warp+.1f*q.medium-.51f*groove-.49f*eyelet+.17f*q.dust);
        c=mix(c,C(34,26,23)*(1+.42f*thread+.24f*warp+.21f*q.fine)+12*q.medium,ridge);
        c=c+9*q.grit+10*q.fine;
        float z=.42f+.037f*embroidery+.017f*stitchline+.016f*warp+.025f*q.fine+.013f*q.grit+.022f*q.dust;
        z+=.070f*ink+.15f*seam+.17f*ridge+.061f*ridge*thread-.084f*groove-.037f*holes-.1f*eyelet;
        return {c,z,.82f+.08f*q.dust+.04f*embroidery-.08f*ink,0};
    }
};
struct Harness {
    Scars cuts{1600,1600,780,463,0.81f};
    Texel operator()(float x,float y)const {
        auto q=Randoms(x,y);
        float scratch=cuts.map(x+.001f*q.medium,y+.001f*q.fine);
        float d=min(y,1-y),seam=stitch(x+.0012f*q.medium,d-.115f-.006f*q.medium,.024f,.013f,.09f);
        float groove=band(d-.115f,.021f,.009f);
        float edge=smooth(.072f,0.f,d+.045f*q.fine+.018f*q.medium);
        float stripe=band(y-.5f+.018f*q.fine+.023f*q.medium,.126f,.01f);
        float patina=smooth(.18f,.52f,q.medium+.64f*q.fine+.35f*q.crust+scratch*.63f+.42f*edge);
        float lines=cloud(x*59,y*32,571,5,.42f);
        float vein=smooth(.10f,.0f,abs(lines)*2)*sat(q.fine*2+.6f);
        C c=mix(C(43,33,30),C(88,59,37),sat(.48f+.52f*q.dust+q.medium*.38f));
        c=mix(c,C(194,81,26),stripe*(1-patina)*.9f*smooth(.39f,.42f,x));
        c=mix(c,C(156,106,64),sat(patina*.51f+edge*.64f+.56f*scratch));
        c=c*(1-.32f*groove-.26f*vein+.24f*q.sun+.15f*q.fine-.33f*q.pit+.21f*q.crust);
        c=mix(c,C(189,133,82),seam);
        c=c+12*q.grit+7*q.fine;
        float z=.47f-.08f*edge-.055f*scratch-.028f*vein+.066f*lines+.032f*q.fine+.021f*q.grit;
        z+=.1f*seam-.048f*groove-.022f*q.pit+.03f*q.sun;
        return {c,z,.53f+.1f*q.dust+.14f*q.medium+.096f*scratch+.16f*seam,0};
    }
};
struct Tokens {
    Scars scratches{1200,1200,620,771};
    Mask stamp{1800,1800};
    Tokens(){
        stamp.ring(.5,.5,.464,.013);
        stamp.ring(.5,.5,.405,.005);
        for(int i=0;i<84;i++) {
            float a=i*tau/84.f;
            stamp.dot(.5f+cosf(a)*.433f,.5f+sinf(a)*.433f,.007f);
        }
        for(int i=0;i<3;i++) {
            float x=.321f+.095f*i;
            stamp.poly({x,.786f,x+.05f,.786f,x+.147f,.684f,x+.097f,.684f});
        }
        // Original road toll token: a front-on bus with two headlights.
        stamp.m(.253f,.61f);stamp.l(.253f,.372f);stamp.curve(.25f,.238f,.292f,.201f,.50f,.205f);
        stamp.curve(.708f,.201f,.75f,.238f,.747f,.372f);stamp.l(.747f,.61f);stamp.close();stamp.stroke(.022f);
        stamp.poly({.30f,.33f,.49f,.33f,.49f,.46f,.30f,.46f});stamp.poly({.51f,.33f,.70f,.33f,.70f,.46f,.51f,.46f});
        stamp.poly({.29f,.61f,.358f,.61f,.358f,.667f,.29f,.667f});stamp.poly({.71f,.61f,.642f,.61f,.642f,.667f,.71f,.667f});
        stamp.poly({.4f,.254f,.6f,.254f,.6f,.282f,.4f,.282f});
        for(float x:{.321f,.679f})stamp.ring(x,.539f,.039f,.018f);
        for(int j=0;j<3;j++){stamp.m(.41f,.522f+.026f*j);stamp.l(.59f,.522f+.026f*j);stamp.stroke(.012f);}
        stamp.fresh();
    }
    Texel operator()(float x,float y)const {
        Randoms q(x,y);
        float radius=dist(x-.5f,y-.5f);
        float mark=stamp.map(x+.001f*q.fine,y+.001f*q.fine);
        float rim=band(radius-.487f,.011f,.005f);
        float scratch=scratches.map(x,y);
        float worn=smooth(.3f,.66f,q.medium*.57f+q.sun*.7f+.72f*q.fine+.24f*q.grit);
        float tarnish=smooth(.05f,.66f,q.crust-.48f*q.medium-.51f*q.dust+.32f*q.fine);
        C c=mix(C(97,58,29),C(202,146,83),sat(.57f+.35f*q.dust+.62f*q.medium+.52f*q.fine+rim));
        c=mix(c,C(46,55,44),.83f*tarnish);
        c=c*(1-.54f*mark-.33f*worn+.18f*q.sun+.25f*q.grit);
        c=mix(c,C(245,209,144),sat(.82f*scratch+.56f*rim));
        float z=.51f+.17f*rim-.12f*mark-.043f*scratch-.036f*worn+.011f*q.grit+.014f*q.fine+.014f*q.crust;
        return {c,z,.41f+.26f*tarnish+.12f*q.medium+.08f*q.fine+.12f*mark,.91f-.45f*tarnish};
    }
};
template<typename Surface> void render(const Surface& shader,string name,string family,int w,int h,float focus,fs::path out,fs::path game) {
    w*=detail;h*=detail;focus*=detail;
    cout<<"  "<<name<<"  "<<w<<"x"<<h<<flush;
    vector<Texel> field(w*h);
    #pragma omp parallel for schedule(dynamic,8)
    for(int i=0;i<h;i++) for(int j=0;j<w;j++)field[i*w+j]=shader((j+.5f)/w,(i+.5f)/h);
    bool all=name==family;
    for(int scale:{1,2,4}) {
        // Ultra uses an independently sampled colour plate at double resolution.
        // Surface properties stay at HD, with normals integrated over a 2x2 footprint.
        if(detail==2 && (scale==4 || (scale==2 && !all)))continue;
        int W=w/scale,H=h/scale;
        bool preview=scale==4;
        fs::path base=preview?fs::path("swatches"):scale==1?out:game;
        vector<Byte> rgb(W*H*3),normal(W*H*3),mra(W*H*4);
        auto getZ=[&](int i,int j){return field[clamp(i,0,h-1)*w+clamp(j,0,w-1)].z;};
        float divisor=1.f/(scale*scale);
        #pragma omp parallel for schedule(dynamic,12)
        for(int i=0;i<H;i++)for(int j=0;j<W;j++){
            int idx=i*W+j;
            C c{},grad{};float z=0,metal=0,r=0;
            for(int a=i*scale;a<(i+1)*scale;a++)for(int b=j*scale;b<(j+1)*scale;b++){
                const auto &t=field[a*w+b];
                c=c+t.ink;
                if(!all || preview || (detail==2 && scale==1)) continue;
                float dx=(getZ(a,b-1)-getZ(a,b+1))*focus*.5f;
                float dy=(getZ(a+1,b)-getZ(a-1,b))*focus*.5f;
                grad=grad+C(dx,dy,1)*(1/sqrtf(1+dx*dx+dy*dy));
                r+=sat(t.rough);z+=sat(t.z);metal+=sat(t.metal);
            }
            c=c*divisor;
            rgb[idx*3]=byteof(c.r);rgb[idx*3+1]=byteof(c.g);rgb[idx*3+2]=byteof(c.b);
            if(!all || preview || (detail==2 && scale==1))continue;
            grad=grad*(1/sqrtf(sq(grad.r)+sq(grad.g)+sq(grad.b)));
            normal[idx*3]=byteof(127.5f+127.5f*grad.r);normal[idx*3+1]=byteof(127.5f+127.5f*grad.g);normal[idx*3+2]=byteof(127.5f+127.5f*grad.b);
            mra[idx*4]=byteof(metal*divisor*255);mra[idx*4+1]=byteof(r*divisor*255);
            mra[idx*4+2]=byteof(z*divisor*255);mra[idx*4+3]=255-mra[idx*4+1];
        }
        if(detail==1 || scale==1)savepng(base/(name+"_C.png"),rgb,W,H);
        if(all && !preview && (detail==1 || scale==2)) {
            savepng(base/(name+"_N.png"),normal,W,H);
            savepng(base/(name+"_M.png"),mra,W,H,4);
        }
    }
    cout<<" done"<<endl;
}
int main(int argc,char**argv){
    fs::path hq=argc>1?argv[1]:"Materials", game=argc>2?argv[2]:"Runtime";
    render(Enamel(true),"Patina","Mile",2048,2048,7.5f,hq,game);
    render(Insignia(true),"Breaker","Breaker",1024,1640,7.1f,hq,game);
    auto flowers=Flowers();
    render(Fabric{flowers,4},"Icewrap","Kerchief",2048,2048,5.7f,hq,game);
    if(argc>3 && string(argv[3])=="--crew-only")return 0;
    render(Enamel(),"Mile","Mile",2048,2048,7.5f,hq,game);
    render(Insignia(),"Badge","Badge",1024,1640,7.1f,hq,game);
    auto splinter=Splinters();
    int i=0;
    for(string name:{"Pine","Dune","Cinder"}) render(Fabric{splinter,i++},name,"Pine",2048,2048,6.f,hq,game);
    render(Fabric{flowers,3},"Kerchief","Kerchief",2048,2048,5.7f,hq,game);
    render(Harness(),"Leather","Leather",2048,1024,7.f,hq,game);
    render(Tokens(),"Brass","Brass",1024,1024,7.f,hq,game);
    return 0;
}
