using System;
using System.Collections.Generic;
using UnityEngine;

namespace RedMile {
    // All routes are built from loaded terrain. The patrol gets a snapshot of
    // the area, never a live waypoint on the player who caused the encounter.
    internal static class PatrolRoutes {
        public static Vector3 Flat(Vector3 v){v.y=0;return v;}
        public static Vector3 Right(Vector3 v){return new Vector3(v.z,0,-v.x);}
        public static Vector3 Heading(float angle){
            float r=angle*Mathf.Deg2Rad;
            return new Vector3(Mathf.Sin(r),0,Mathf.Cos(r));
        }
        static bool Ground(World w,Vector3 p,bool road,out Vector3 spot){
            spot=p;
            int x=Mathf.FloorToInt(p.x),z=Mathf.FloorToInt(p.z);
            if(w.GetChunkFromWorldPos(x,z)==null)return false;
            int y=w.GetTerrainHeight(x,z);
            if(y<5 || y>246 || w.IsWater(x,y+1,z))return false;
            var b=w.GetBlock(x,y,z);
            if(b.isair)return false;
            string n=b.Block.GetBlockName();
            if(road && n!="terrAsphalt" && n!="terrGravel")return false;
            if(!road && !n.StartsWith("terr",StringComparison.Ordinal))return false;
            for(int k=1;k<=3;k++){
                var cap=w.GetBlock(x,y+k,z);
                if(!cap.isair && (cap.ischild || cap.Block.isMultiBlock || cap.Block.IsCollideMovement))return false;
            }
            spot.y=y+1.07f;
            return true;
        }
        public static bool Allowed(World w,Vector3 p,int margin){
            int x=Mathf.FloorToInt(p.x),z=Mathf.FloorToInt(p.z);
            return w.IsPositionInBounds(p) && !w.IsPositionRadiated(p) &&
                !w.IsWithinTraderPlacingProtection(new Bounds(p,new Vector3(2*margin+2,12,2*margin+2))) &&
                !FortPlan.Protected(w,x,z,margin);
        }
        public static bool Surface(World w,Vector3 p,out Vector3 spot){
            return Ground(w,p,false,out spot) && Allowed(w,spot,1);
        }
        public static bool Stand(World w,Vector3 p,out Vector3 spot){
            return Ground(w,p,false,out spot) && Mathf.Abs(p.y-spot.y)<2.1f && Allowed(w,spot,1);
        }
        static bool Open(World w,Vector3 p){
            if(!Allowed(w,p,5) || w.isPositionInRangeOfBedrolls(p))return false;
            foreach(var player in w.Players.list)if(player && Flat(player.position-p).sqrMagnitude<34*34)return false;
            foreach(var f in Outposts.List())if(Flat(f.Point.ToVector3()-p).sqrMagnitude<21*21)return false;
            foreach(var other in w.Entities.list)if(other is EntityAlive && other && (other.position-p).sqrMagnitude<7*7)return false;
            return true;
        }
        static int Width(World w,Vector3 at,Vector3 side){
            Vector3 test;
            int n=0;
            for(int i=1;i<=5;i++){
                if(!Ground(w,at+side*i,true,out test) || Mathf.Abs(test.y-at.y)>1.05f)break;
                n++;
            }
            return n;
        }
        // Reject bends tighter than the 4x4 can take. Score how much road is
        // left on both sides, so a wider junction does not drag us to a curb.
        static bool Bend(World w,Vector3 at,Vector3 f,Vector3 want,bool first,out Vector3 point){
            point=at;
            float score=float.NegativeInfinity;
            int max=first?16:5;
            for(int i=0;i<max;i++){
                float a=first?22.5f*i:(i%2==0?-1:1)*((i+1)/2)*11f;
                Vector3 d=first?Heading(a):Quaternion.Euler(0,a,0)*f;
                float approach=Vector3.Dot(d,want);
                if(first && approach<.13f)continue;
                Vector3 p,mid;
                if(!Ground(w,at+d*4f,true,out p) || Mathf.Abs(p.y-at.y)>1.1f ||
                   !Ground(w,at+d*2f,true,out mid) || Mathf.Abs(mid.y-at.y)>1.1f)continue;
                Vector3 across=Right(d);
                int l=Width(w,p,-across),r=Width(w,p,across);
                if(l<1 || r<1)continue;
                float s=Mathf.Min(3,Math.Min(l,r))-.23f*Math.Abs(r-l)+(first?2.6f*approach:-.05f*Math.Abs(a));
                if(s<=score)continue;
                score=s;point=p;
            }
            return score>float.NegativeInfinity;
        }
        // Probe the width occupied by the body as well as the centre line.
        // The driver repeats this check for new obstacles while travelling.
        public static bool Strip(World w,Vector3 at,Vector3 dir,float from,float to,bool moving=false){
            var side=Right(dir);
            float last=at.y;
            for(float i=from;i<=to+.01f;i+=.88f){
                var row=at+dir*i;
                Vector3 mid;
                if(!Ground(w,row,!moving,out mid) || Mathf.Abs(mid.y-last)>(moving && i==from?2.15f:1.35f))return false;
                last=mid.y;
                for(int j=-2;j<=2;j++){
                    if(j==0)continue;
                    Vector3 shoulder;
                    if(!Ground(w,row+side*(j*.65f),false,out shoulder) || Mathf.Abs(shoulder.y-mid.y)>1.05f)return false;
                }
            }
            return true;
        }
        static List<Vector3> Drive(World w,Vector3 start,Vector3 aim,bool intercept){
            Vector3 next;
            var want=Flat(aim-start).normalized;
            if(!Bend(w,start,Vector3.zero,want,true,out next))return null;
            Vector3 f=Flat(next-start).normalized,side=Right(f);
            float offset=(Width(w,start,side)-Width(w,start,-side))*.5f;
            Vector3 p;
            if(!Ground(w,start+side*offset,true,out p) || !Open(w,p) || !Strip(w,p,f,-3f,4.1f))return null;
            var path=new List<Vector3>(30){p};
            float best=float.MaxValue;
            int near=0;
            for(int i=1;i<=29;i++){
                if(!Bend(w,p,f,want,false,out next))break;
                f=Flat(next-p).normalized;
                if(!Strip(w,p,f,.8f,4.45f) || !Allowed(w,next,4))break;
                p=next;path.Add(p);
                float d=Flat(p-aim).sqrMagnitude;
                if(d<best){near=i;best=d;}
                if(intercept && (best<13*13 || i-near>3))break;
            }
            if(intercept && near+1<path.Count)path.RemoveRange(near+1,path.Count-near-1);
            if(path.Count<7 || best>(intercept?28*28:41*41))return null;
            return path;
        }
        public static List<Vector3> Road(World w,Vector3 aim,bool intercept,System.Random rng){
            float origin=rng.Next(360);
            int tries=0;
            for(int ring=0;ring<3;ring++){
                for(int k=0;k<52;k++){
                    var from=aim+Heading(origin+ring*4+k*(360f/52))*(64-11*ring);
                    Vector3 p;
                    if(!Ground(w,from,true,out p) || Mathf.Abs(p.y-aim.y)>20f)continue;
                    var course=Drive(w,p,aim,intercept);
                    if(course!=null)return course;
                    if(++tries==15)return null;
                }
            }
            return null;
        }
        public static List<Vector3> Walk(World w,Vector3 aim,bool intercept,System.Random rng,bool preferRoad){
            if(preferRoad){
                var street=Road(w,aim,false,rng);
                if(street!=null){
                    var stops=new List<Vector3>();
                    for(int i=0;i<street.Count-1;i+=3)stops.Add(street[i]);
                    stops.Add(street[street.Count-1]);
                    return stops;
                }
            }
            float direction=rng.Next(360);
            for(int k=0;k<36;k++){
                Vector3 f=Heading(direction+k*137.51f);
                Vector3 side=Right(f)*(k%2==0?1:-1);
                Vector3 start;
                if(!Ground(w,aim-f*(45+k%4*5),false,out start) ||
                    Mathf.Abs(start.y-aim.y)>17 || !Open(w,start))continue;
                var path=new List<Vector3>(12){start};
                Vector3 prev=start;
                int count=intercept?5:9;
                for(int i=1;i<=count;i++){
                    float t=i/5f;
                    Vector3 pos=Vector3.LerpUnclamped(start,aim,t);
                    pos+=side*(intercept?Mathf.Sin(t*Mathf.PI)*4:Mathf.Sin(t*1.77f)*15f);
                    Vector3 next;
                    if(!Ground(w,pos,false,out next) || Mathf.Abs(next.y-prev.y)>5f || !Allowed(w,next,2)){
                        if(!Ground(w,pos-side*4,false,out next) || Mathf.Abs(next.y-prev.y)>5f || !Allowed(w,next,2))break;
                    }
                    prev=next;path.Add(next);
                }
                if(path.Count>=6)return path;
            }
            return null;
        }
    }
}
