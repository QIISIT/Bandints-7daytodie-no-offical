// Procedural surfaces shared by the wardrobe in Unity and the Blender actors.
#define main makeRoadKit
#include "surfaces.cpp"
#undef main
struct Parkerised {
    Scars scars{2048,2048,1450,1076,.34f};
    Texel operator()(float x,float y)const {
        Randoms q(x,y);
        float cut=scars.map(x+.001f*q.grit,y+.002f*q.medium);
        float r=edgeWeight(x,y);
        float edge=smooth(.034f,.0f,r+.013f*q.fine+.013f*q.crust);
        float bare=smooth(.33f,.61f,.39f*q.medium+.36f*q.grit+.60f*q.fine+.40f*q.crust+.56f*q.sun+edge*.97f+.51f*cut);
        float bloom=smooth(.18f,.48f,.41f*q.dust+.5f*q.sun-.62f*q.crust+q.fine*.33f);
        float red=smooth(.41f,.86f,q.crust+.5f*q.medium+.25f*q.grit+.62f*q.sun);
        float brush=cloud(x*92.f,y*870.f,72,3,.49f);
        C c=mix(C(34,36,42),C(88,92,96),sat(.44f+q.dust+.5f*q.medium+.3f*q.sun));
        c=mix(c,C(135,104,69),.55f*bloom);
        c=mix(c,C(161,174,177),.72f*bare+.23f*cut);
        c=mix(c,C(158,77,32),.85f*red);
        c=c*(1+.12f*brush+.22f*q.fine-.5f*q.pit+.22f*q.medium)+18.f*q.grit;
        float z=.50f-.024f*cut+.008f*brush+.02f*q.grit+.028f*q.crust-.052f*q.pit+.024f*red-.036f*bare;
        return {c,z,.47f-.225f*bare+.11f*q.medium+.14f*q.fine+.22f*bloom+.15f*red,.73f+.19f*bare-.61f*bloom-.45f*red};
    }
};
struct Cotton {
    Scars rub{1800,1600,116,1234,.73f};
    Texel operator()(float x,float y)const {
        Randoms q(x,y);
        float weave=threads(x,y,390.f,1);
        float twill=.5f*cosf(tau*(x+y)*178.f+2.4f*q.medium);
        float cut=rub.map(x+.004f*q.fine,y+.001f*q.fine);
        float border=min(x,1-x)+.001f*q.crust;
        float seam=stitch(y,border-.027f,.0137f,.0021f);
        float trench=band(border-.027f,.0041f,.0012f);
        float dust=smooth(.32f,.7f,.47f*q.dust+.51f*q.medium+.21f*q.fine+.32f*q.sun+.3f*q.grit+powf(y,8.f)*.5f);
        C c=mix(C(47,45,42),C(81,80,76),sat(.51f+.47f*q.dust+.52f*q.sun));
        c=mix(c,C(151,114,74),dust*.7f);
        c=c*(1+.17f*weave+.12f*twill+.14f*q.crust+.17f*q.sun+.24f*q.medium-.35f*trench-.23f*q.pit+.36f*cut);
        c=mix(c,C(151,129,97),.77f*seam)+q.grit*19;
        float z=.53f+.061f*weave+.019f*twill+.017f*q.medium+.014f*q.fine+.035f*cut-.042f*trench+.075f*seam;
        return {c,z,.79f+.14f*q.medium+.14f*q.fine+.08f*weave,0};
    }
};
struct Amber {
    Scars cut{1536,768,221,883,.25f};
    Texel operator()(float x,float y)const {
        Randoms q(x,y);
        float edge=1-smooth(.0f,.15f,edgeWeight(x,y)+.047f*q.fine);
        float wear=edge*sat(q.fine*1.4f+.39f+q.dust*.74f);
        float abrasion=cut.map(x,y);
        float mist=smooth(.36f,.71f,q.sun*.29f+q.fine*.32f+q.crust*.45f+q.grit*.18f+.38f*edge);
        C c=mix(C(52,27,12),C(212,109,19),sat(.14f+powf(y,.7f)-.42f*edge+.044f*q.sun));
        c=mix(c,C(187,145,97),.33f*wear+.41f*abrasion+.41f*mist);
        float z=.52f-.019f*abrasion+.003f*wear+.013f*mist;
        return {c,z,.167f+.045f*q.sun+.14f*wear+.24f*mist+.13f*abrasion,.73f-.45f*mist-.24f*wear};
    }
};
int main(int argc,char**argv) {
    fs::path hq=argc>1?argv[1]:"Materials", game=argc>2?argv[2]:"Runtime";
    render(Parkerised(),"Iron","Iron",2048,2048,6.8f,hq,game);
    render(Cotton(),"Duck","Duck",2048,2048,5.3f,hq,game);
    render(Amber(),"Amber","Amber",1024,512,5.f,hq,game);
}
