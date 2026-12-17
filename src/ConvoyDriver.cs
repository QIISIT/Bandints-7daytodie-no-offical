using System;
using System.Collections.Generic;
using UnityEngine;
using static RedMile.PatrolRoutes;

namespace RedMile {
    // Drive the stock rigid body and suspension through normal vehicle inputs.
    // Never move an occupied truck by setting its position or rotation.
    internal sealed class ConvoyDriver {
        readonly List<Vector3> road;
        readonly List<PatrolMember> team;
        readonly int faction;
        int leg=1,health;
        float check,progress,brakeAt,yieldUntil;
        Vector3 previous;
        public readonly EntityRedMileTruck Truck;
        public string Reason {get;private set;}
        public float Metres {get;private set;}
        public bool Sighted {get;private set;}
        public Vector3 Contact {get;private set;}
        public ConvoyDriver(EntityRedMileTruck rig,List<Vector3> course,List<PatrolMember> members,int side){
            Truck=rig;road=course;team=members;faction=side;
            previous=rig.position;progress=Time.time;
            health=rig.Health;
        }
        public void Board(){
            Truck.Crew=new EntityAlive[team.Count];
            for(int i=0;i<team.Count;i++)Truck.Crew[i]=team[i].Unit;
            Truck.movementInput=new MovementInput{moveForward=.34f};
            foreach(var rider in team){
                var e=rider.Unit;
                rider.RestoreAI=e.hasAI;e.hasAI=false;
                e.StartAttachToEntity(Truck,rider.Slot);
                if(e.AttachedToEntity!=Truck || Truck.GetAttached(rider.Slot)!=e)
                    throw new InvalidOperationException("Patrol seat unavailable");
            }
            int hour=Truck.world.WorldHour;
            if((hour<6 || hour>=20) && !Truck.IsHeadlightOn)Truck.ToggleHeadlight();
        }
        public void Divert(Vector3 destination,float t){
            float initial=Flat(destination-Truck.position).magnitude,best=initial;
            int end=-1;
            // Stay on the known road while it still brings us closer. The
            // last stretch to a crate in a field belongs to the foot team.
            for(int i=leg;i<road.Count && best>14f;i++){
                float d=Flat(road[i]-destination).magnitude;
                if(d<best){best=d;end=i;}
            }
            if(end<leg || initial-best<8f || initial<19f)Stop(t,"cargo");
            else if(end+1<road.Count)road.RemoveRange(end+1,road.Count-end-1);
        }
        public void Stop(float t,string reason){
            if(Reason!=null)return;
            Reason=reason;brakeAt=t;
        }
        void Inspect(World w,Vector3 forward,float t,float speed){
            var at=Truck.position;
            var seen=team[0].Spot(w,faction,forward);
            if(seen){
                Sighted=true;Contact=seen.position;
                Stop(t,"contact");return;
            }
            float distance=4.2f+speed*.72f;
            if(!Strip(w,at,forward,1.6f,distance,true) || !Allowed(w,at+forward*distance,3)){
                Stop(t,"obstacle");return;
            }
            foreach(var e in w.Entities.list){
                if(!(e is EntityAlive) || !e || e==Truck || e.AttachedToEntity==Truck || e.IsDead())continue;
                Vector3 d=e.position-at;
                if(Mathf.Abs(d.y)>3.5f || d.sqrMagnitude>14*14)continue;
                float ahead=Vector3.Dot(d,forward);
                float clearance=e is EntityVehicle?3.8f:2.1f;
                if(ahead>0 && ahead<distance+clearance && Mathf.Abs(Vector3.Dot(d,Right(forward)))<clearance){
                    if(yieldUntil==0)yieldUntil=t+2.2f;
                    if(t>=yieldUntil)Stop(t,"traffic");
                    return;
                }
            }
            yieldUntil=0;
        }
        public bool Halted(World w,float t){
            if(!Truck || Truck.IsDead() || Truck.IsMarkedForUnload() || !Truck.vehicleRB || w.GetEntity(Truck.entityId)!=Truck)
                return true;
            var at=Truck.position;
            Vector3 f=Flat(Truck.qrotation*Vector3.forward).normalized;
            float velocity=Flat(Truck.vehicleRB.velocity).magnitude;
            if(Truck.Health<health)Stop(t,"hit");
            health=Truck.Health;
            foreach(var rider in team){
                var e=rider.Unit;
                if(!e || e.IsDead() || e.AttachedToEntity!=Truck)Stop(t,"crew");
                else{
                    if(e.Health<rider.PreviousHP)Stop(t,"wounded");
                    rider.PreviousHP=e.Health;
                }
            }
            float step=Flat(at-previous).magnitude;
            if(step>.35f){
                Metres+=step;
                progress=t;previous=at;
            }
            if(t-progress>4.1f || Truck.timeInWater>.1f || (Truck.qrotation*Vector3.up).y<.72f)
                Stop(t,"stalled");
            if(Reason==null && t>=check){check=t+.18f;Inspect(w,f,t,velocity);}
            while(leg<road.Count-1 && Flat(road[leg]-at).sqrMagnitude<4.6f*4.6f)leg++;
            var goal=Flat(road[leg]-at);
            float remaining=goal.magnitude;
            if(leg==road.Count-1 && remaining<5.2f)Stop(t,"route");
            if(remaining>13f || Vector3.Dot(f,goal)<-.5f)Stop(t,"detour");
            var input=Truck.movementInput;
            if(input==null)Truck.movementInput=input=new MovementInput();
            if(Reason!=null || yieldUntil!=0){
                input.moveForward=0;input.jump=true;Truck.Steering=0;
                return Reason!=null && (velocity<.7f || t-brakeAt>2.25f);
            }
            // Pure-pursuit steering. A short look-ahead point follows bends
            // without alternating between full left and full right.
            float sine=Vector3.Dot(goal.normalized,Right(f));
            Truck.Steering=Mathf.Clamp(Mathf.Atan2(5.6f*sine,Mathf.Max(4.6f,remaining))*Mathf.Rad2Deg,-27,27);
            float desired=6.6f-.11f*Mathf.Abs(Truck.Steering);
            if(leg==road.Count-1)desired=Mathf.Min(desired,3.5f);
            input.rotation=input.cameraRotation=Truck.qrotation.eulerAngles;
            input.jump=velocity>desired+2.1f;
            input.moveForward=input.jump?0:Truck.GetWheelsOnGround()<2?.12f:Mathf.Clamp(.42f+.22f*(desired-velocity),0,.81f);
            return false;
        }
        public void Dismount(){
            if(Truck && Truck.movementInput!=null){
                Truck.movementInput.moveForward=0;
                Truck.movementInput.jump=true;
            }
            for(int i=team.Count-1;i>=0;i--){
                var rider=team[i];var e=rider.Unit;
                if(!e)continue;
                if(Truck && e.AttachedToEntity==Truck){
                    e.SendDetach();
                    if(e.AttachedToEntity==Truck)e.Detach();
                }
                e.hasAI=rider.RestoreAI;
                if(!e.IsDead() && Sighted)e.SetInvestigatePosition(Contact,90,true);
            }
            if(Truck){
                Truck.Crew=null;
                if(Truck.IsHeadlightOn)Truck.ToggleHeadlight();
            }
        }
    }
}
