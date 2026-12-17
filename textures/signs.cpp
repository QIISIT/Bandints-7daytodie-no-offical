// Original roadside enamel panels. The last row doubles as the crew's shop sign.
#define main rm_unused_surfaces
#include "surfaces.cpp"
#undef main
struct DirectionSigns {
    Mask stencil{2048,2048};
    Scars scratches{2048,2048,2350,1829,.38};
    DirectionSigns(){
        auto g=stencil.g;
        auto spell=[&](string txt,float x,float y,float w,float h){
            cairo_save(g);
            cairo_select_font_face(g,"DejaVu Sans",CAIRO_FONT_SLANT_NORMAL,CAIRO_FONT_WEIGHT_BOLD);
            cairo_set_font_size(g,.096);
            cairo_text_extents_t bounds;cairo_text_extents(g,txt.c_str(),&bounds);
            cairo_translate(g,x,y);cairo_scale(g,w/bounds.width,h/bounds.height);
            cairo_move_to(g,-bounds.x_bearing,-bounds.y_bearing);
            cairo_text_path(g,txt.c_str());cairo_fill(g);cairo_restore(g);
        };
        string names[]={"ШЛАГБАУМ","РЕТРАНСЛЯТОР","КАССА №7","КРАСНАЯ МИЛЯ"};
        string nums[]={"01","02","07","RM"};
        string tags[]={"П Л А Т Н Ы Й   П Р О Е З Д","С В Я З Ь     /     8 8 . 7","П Р И Ё М   П Л А Т Е Ж Е Й","П Р О Е З Д   З А К Р Ы Т"};
        for(int i=0;i<4;++i){
            float y=i*.25f;
            spell(names[i],.244f,.043f+y,.686f,.106f);
            spell(nums[i],.051f,y+.065f,.132f,.125f);
            spell(tags[i],.249f,.182f+y,.441f,.026f);
            spell(i==3?"ROAD   /   07":"R E D   M I L E",.753f,y+.182f,.171f,.025f);
        }
        stencil.fresh();
    }
    Texel operator()(float x,float y)const{
        int ix=int(x*2048*detail),iy=int(y*2048*detail);
        float row=fract(4*y)*.25f,d=min(min(x,1-x),min(row,.25f-row));
        float fine=dice(ix,iy,1482)-.5f,grain=cloud(x*122,y*122,778,4);
        float soot=cloud(x*12,y*12,199,6),bleach=cloud(x*4,y*4,73,5);
        float k=stencil.map(x+grain*.00073f,y+fine*.00048f),s=scratches.map(x,y);
        C base(37,45,48),red(171,49,28),bone(242,224,182),dark(27,25,21);
        C paint=base;
        if(row>.165f&&x>.22f)paint=red;
        if(x<.21f)paint=C(234,150,48);
        if(x>.944f || x<.035f || (x>=.21f && x<.225f)) paint=fract((x+.66f*row)*16)<.5f?dark:bone;
        if(row<.03&&x>.23&&x<.945)paint=red;
        if(row>.157f&&row<.165&&x>.22)paint=C(192,172,132);
        if(row>.186&&row<.204 && x>.709&&x<.735)paint=bone;
        paint=mix(paint,x<.21f?dark:bone,k);
        if(d<.017)paint=base;
        float lip=band(d-.015f,.0021f,.00058f);
        paint=mix(paint,bone,lip*.76f);
        float edge=smooth(.019f,.0f,d);
        float ch=smooth(.44f,.64f,soot*.63f+grain*.64f+edge*.41f+fine*.33f+bleach*.25f);
        float oxide=smooth(.25f,.72f,grain*.8f+soot*.7f+edge*.51f+fine*.28f);
        float rub=smooth(.41f,.61f,grain*.62f-bleach*.57f+soot*.5f+.57f*edge);
        C rust=mix(C(64,43,28),C(181,92,41),sat(.43f+grain+fine*.63f));
        float taint=noise(x*317,y*7)*noise(x*92,y*5);
        float drip=.5*taint*taint*(.5f+2.f*row);
        paint=paint*(.95f+.21f*soot+.21f*bleach+.095f*grain+.085f*fine-drip);
        paint=mix(paint,rust,sat(ch+.58f*oxide+.37f*rub));
        paint=mix(paint,C(172,168,149),sat(.68f*s+.33f*rub));
        float z=.49f+.013f*k+.038f*lip-.073f*ch-.14f*rub-.048f*s+.011f*grain+.012f*fine;
        return {paint,z,.53f+.32f*oxide-.22f*s+.085f*grain+.08f*fine,.31f+.61f*rub-.23f*oxide+.11f*s};
    }
};
int main(int argc,char** argv) {
    render(DirectionSigns(),"Signs","Signs",2048,2048,6.1f,argc>1?argv[1]:"Wayfinding",argc>2?argv[2]:"../build/2-RedMile/Forts");
    return 0;
}
