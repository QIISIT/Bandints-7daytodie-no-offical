using System;
using System.Collections.Generic;
using UnityEngine;
using static RedMile.PatrolRoutes;

namespace RedMile {
    internal static partial class Convoys {
        sealed class Patrol {
            public readonly List<PatrolMember> Members=new List<PatrolMember>(3);
            public EntityRedMileTruck Truck;
            public ConvoyDriver Driver;
            public readonly int Id,Side;
            public int DropId;
            readonly List<Vector3> path;
            EntitySupplyCrate crate;
            Vector3 cargo;
            readonly Vector3 origin,outward;
            float assigned,departure;
            int leg=1,step=1;
            float foot,gate,stuck,holding,contact=-60,parkedAt;
            bool contest,departing;
            Vector3 lastLead;
            public Patrol(int id,int side,List<Vector3> course,EntitySupplyCrate supply){
                Id=id;Side=side;path=course;assigned=gate=stuck=Time.time;
                origin=lastLead=course[0];outward=Flat(origin-course[1]).normalized;
                crate=supply;
                if(supply){
                    DropId=supply.entityId;cargo=supply.position;contest=true;
                }
            }
            public Vector3 Position {
                get{
                    if(Driver!=null && Truck)return Truck.position;
                    foreach(var m in Members)if(m.Unit && !m.Unit.IsDead())return m.Unit.position;
                    return Truck?Truck.position:path[0];
                }
            }
            public string Describe(){
                int alive=0;
                foreach(var m in Members)if(m.Unit && !m.Unit.IsDead())alive++;
                string state=Driver!=null?"4x4 "+Mathf.RoundToInt(Driver.Metres)+" m":holding>0?"perimeter":
                    departing?"withdrawal":"foot "+leg+"/"+(path.Count-1);
                return "#"+Id+" "+Team(Side)+" | "+state+" | "+Location(Position)+" | crew "+alive+"/"+Members.Count+
                       (contest?" | crate #"+DropId:"");
            }
            static bool Present(World w,Entity actor){
                return actor && !actor.IsMarkedForUnload() && w.GetEntity(actor.entityId)==actor;
            }
            public bool Available(Vector3 at){
                return !contest && !departing && Time.time-contact>5 && Flat(at-Position).sqrMagnitude<119*119;
            }
            void Approach(World w,Vector3 at){
                path.Clear();path.Add(at);
                int count=Mathf.Max(1,Mathf.CeilToInt(Flat(cargo-at).magnitude/11));
                for(int i=1;i<count;i++){
                    Vector3 spot;
                    if(Surface(w,Vector3.Lerp(at,cargo,(float)i/count),out spot))path.Add(spot);
                }
                path.Add(cargo);
                leg=step=1;
            }
            public void Divert(EntitySupplyCrate target,float t){
                crate=target;DropId=target.entityId;cargo=target.position;contest=true;
                assigned=gate=stuck=t;lastLead=Position;
                if(Driver!=null)Driver.Divert(cargo,t);else Approach(target.world,lastLead);
            }
            void Park(World w,float t){
                var d=Driver;
                if(d==null)return;
                Driver=null;parkedAt=t;onFoot++;roadMetres+=d.Metres;
                last=d.Reason??"crew";
                d.Dismount();
                var at=Position;
                if(d.Sighted)Radio(w,Side,at,"rmRoadBrake",64);
                stuck=gate=t;lastLead=at;
                if(contest)Approach(w,at);
                else if(departing)ExitRoute(w,at);
                else{
                    float best=float.MaxValue;
                    for(int i=0;i<path.Count;i++){
                        float distance=Flat(at-path[i]).sqrMagnitude;
                        if(distance<best){best=distance;leg=i;}
                    }
                    step=leg<2?1:-1;
                    leg=Mathf.Clamp(leg+step*2,0,path.Count-1);
                }
            }
            void RemoveTruck(World w){
                if(!Present(w,Truck))return;
                for(int i=0;i<Truck.GetAttachMaxCount();i++)if(Truck.GetAttached(i))return;
                w.RemoveEntity(Truck.entityId,EnumRemoveEntityReason.Despawned);
                Truck=null;
            }
            public void Remove(World w){
                if(Driver!=null){
                    try{Driver.Dismount();}catch(Exception e){Warn(e);}
                    Driver=null;
                }
                foreach(var m in Members){
                    m.Forget();
                    var e=m.Unit;
                    // Dead characters and their drops stay under normal game
                    // ownership. Never reclaim anyone who joined another ride.
                    if(!Present(w,e) || e.IsDead() || e.AttachedToEntity)continue;
                    w.RemoveEntity(e.entityId,EnumRemoveEntityReason.Despawned);
                }
                RemoveTruck(w);
            }
            void ExitRoute(World w,Vector3 at){
                var d=Flat(origin-at);
                var f=d.sqrMagnitude<9f?outward:d.normalized;
                int count=Mathf.Clamp(Mathf.CeilToInt(d.magnitude/10)+3,5,11);
                path.Clear();path.Add(at);
                for(int i=1;i<=count;i++){
                    Vector3 spot;
                    if(!Surface(w,at+f*(10*i),out spot) || Mathf.Abs(spot.y-at.y)>5)break;
                    path.Add(spot);
                    at.y=spot.y;
                }
                step=1;leg=path.Count>1?1:0;
            }
            void Withdraw(World w,float t){
                contest=false;holding=0;
                departing=true;departure=gate=stuck=t;
                if(Driver!=null)Driver.Stop(t,"withdraw");
                else ExitRoute(w,Position);
            }
            void Waypoint(float t){
                arrivals++;
                gate=stuck=t;
                if(leg+step>=path.Count || leg+step<0){
                    if(departing)return;
                    step=-step;
                }
                leg+=step;
            }
            static float Range(World w,Vector3 point){
                float closest=float.MaxValue;
                foreach(var p in w.Players.list){
                    if(!p || p.IsSpectator)continue;
                    closest=Math.Min(closest,Flat(point-p.position).sqrMagnitude);
                }
                return closest;
            }
            bool AtCrate(World w){
                foreach(var m in Members){
                    var e=m.Unit;
                    if(Present(w,e) && !e.IsDead() && !e.AttachedToEntity &&
                       Flat(e.position-cargo).sqrMagnitude<7*7 && Mathf.Abs(e.position.y-cargo.y)<4f)return true;
                }
                return false;
            }
            void PassTruck(World w,PatrolMember m,ref Vector3 spot,ref Vector3 look){
                // Parked vehicles need not be part of the voxel navigation
                // graph. Cross behind the tailgate or ahead of the bonnet.
                if(!Truck || (m.Unit.position-Truck.position).sqrMagnitude>7*7)return;
                Vector3 f=Flat(Truck.qrotation*Vector3.forward).normalized,right=Right(f);
                Vector3 from=m.Unit.position-Truck.position;
                float side=Vector3.Dot(from,right),along=Vector3.Dot(from,f);
                if(side*Vector3.Dot(spot-Truck.position,right)>=0 || Mathf.Abs(side)>3.7f)return;
                float end=Mathf.Abs(along)>1f?Mathf.Sign(along):(m.Slot==2?-1f:1f);
                float lane=Mathf.Abs(along)<3.2f?2.4f:-2.4f;
                Vector3 next;
                if(Stand(w,Truck.position+f*end*4.95f+right*Mathf.Sign(side)*lane,out next))spot=look=next;
            }
            void March(World w,PatrolMember leader,float t){
                var at=leader.Unit.position;
                Vector3 goal=path[leg];
                if(holding>0 && t-holding>=68){Withdraw(w,t);goal=path[leg];}
                if(holding==0 && contest && AtCrate(w)){
                    holding=t;perimeters++;Radio(w,Side,cargo,"rmDropRing",145f);
                }
                if(holding==0){
                    if((at-lastLead).sqrMagnitude>1.25f){stuck=t;lastLead=at;}
                    if(!(departing && leg==path.Count-1) && (!contest || leg<path.Count-1) &&
                       (Flat(at-goal).sqrMagnitude<3.4f*3.4f || t-stuck>7f || t-gate>21f))
                        Waypoint(t);
                    goal=path[leg];
                }
                Vector3 f=Flat(goal-at).normalized;
                Vector3 right=Right(f);
                foreach(var m in Members){
                    var e=m.Unit;
                    if(!Present(w,e) || e.IsDead())continue;
                    Vector3 spot,look;
                    float pace;
                    if(holding>0){
                        var d=Heading(m.Slot*360f/Members.Count+Id*53);
                        if(!Stand(w,cargo+d*(m.Slot==0?3.7f:5.1f),out spot))spot=e.position;
                        look=spot+d*8f;pace=2.7f;
                    }else{
                        int wing=m.Slot==1?1:-1;
                        Vector3 offset=e==leader.Unit?Vector3.zero:right*(1.83f*wing)-f*1.85f;
                        if(!Stand(w,goal+offset,out spot) && !Stand(w,goal,out spot)){
                            m.Marching=false;continue;
                        }
                        look=spot+f*3f;
                        pace=contest?Mathf.Min(4.6f,e.GetMoveSpeedAggro()):
                            Mathf.Clamp(e.GetMoveSpeed()+.48f,1.9f,2.8f);
                        if(Flat(at-e.position).sqrMagnitude>8*8)pace=Mathf.Max(pace,3.8f);
                    }
                    PassTruck(w,m,ref spot,ref look);
                    m.March(spot,look,pace);
                }
            }
            public bool Tick(World w,float t){
                if(Driver!=null && Driver.Halted(w,t))Park(w,t);
                if(t<foot)return true;
                foot=t+.36f;
                PatrolMember leader=null,free=null;
                bool combat=false,killed=true;
                foreach(var m in Members){
                    var e=m.Unit;
                    if(!Present(w,e)){
                        if(!e || !e.IsDead())killed=false;
                        continue;
                    }
                    if(e.IsDead())continue;
                    killed=false;
                    if(leader==null)leader=m;
                    if(Driver==null)m.WatchRoad(w,Side,t);
                    if(m.Fighting())combat=true;
                    else if(free==null)free=m;
                }
                if(leader==null){
                    if(killed && contest && Intact(w,crate)){
                        Radio(w,Side,cargo,"rmDropFree",130f);secured++;
                    }
                    return false;
                }
                if(contest && !Intact(w,crate)){
                    Radio(w,Side,cargo,"rmDropGone",130f);
                    Withdraw(w,t);rescued++;
                }
                if(Driver!=null)return Range(w,Position)<(contest?165*165:133*133);
                if(Truck && t-parkedAt>27 && Range(w,Truck.position)>45*45)RemoveTruck(w);
                if(combat)contact=t;
                float distance=Range(w,leader.Unit.position);
                if(distance>145*145 && t-contact>6)return false;
                if(t-contact<4f){
                    // Contact can occupy a scout without stopping every
                    // unengaged member from securing the supply perimeter.
                    if((contest || departing) && free!=null)leader=free;
                    else{
                        foreach(var m in Members)m.Marching=false;
                        gate=stuck=t;return true;
                    }
                }
                if(t-assigned>185 && !departing)Withdraw(w,t);
                if(departing && distance>44*44 && t-departure>8 && (leg==path.Count-1 || t-departure>45))return false;
                March(w,leader,t);
                return true;
            }
        }
    }
}
