using System.Collections.Generic;
using UnityEngine;

namespace RedMile {
    // A low-priority order in rmSquad. The combat, healing and cover tasks
    // keep their own paths whenever they win utility selection.
    internal sealed class PatrolMember {
        static readonly Dictionary<int,PatrolMember> registry=new Dictionary<int,PatrolMember>();
        public readonly EntityAlive Unit;
        public readonly int Slot;
        readonly int id;
        public int PreviousHP;
        public bool Marching,RestoreAI;
        public Vector3 Goal,Watch;
        public float Pace;
        float nextPath,nextLook;
        bool ownsPath;
        public PatrolMember(EntityAlive actor,int slot){
            Unit=actor;Slot=slot;PreviousHP=actor.Health;
            id=actor.entityId;registry[id]=this;
        }
        public static void Clear(){registry.Clear();}
        public void Forget(){
            Marching=false;
            PatrolMember owner;
            if(registry.TryGetValue(id,out owner) && owner==this)registry.Remove(id);
        }
        public EntityPlayer Spot(World w,int side,Vector3 facing){
            EntityPlayer result=null;
            float range=Unit.sightRange>0?Mathf.Min(29,Unit.sightRange):29;
            float best=range*range;
            foreach(var p in w.Players.list){
                if(!p || p.IsDead() || p.IsSpectator || p.IsIgnoredByAI() || p.IsSafeZoneActive() ||
                   (Convoys.IsAlly!=null && Convoys.IsAlly(p,side)))continue;
                var delta=p.position-Unit.position;
                float d=delta.sqrMagnitude;
                if(d>=best || w.IsWithinTraderArea(WorldGrid.At(p.position)))continue;
                if(facing==Vector3.zero){
                    if(!Unit.IsInViewCone(p.position+Vector3.up))continue;
                }else if(Vector3.Dot(facing,PatrolRoutes.Flat(delta).normalized)<.18f)continue;
                if(p.IsCrouching && d>5*5 && (d>14*14 || !Unit.CanSeeStealth(Mathf.Sqrt(d),p.Stealth.lightLevel)))continue;
                if(!Unit.CanSee(p))continue;
                best=d;result=p;
            }
            return result;
        }
        public void WatchRoad(World w,int side,float t){
            if(t<nextLook || Unit.AttachedToEntity || Unit.IsSleeping || Unit.GetAttackTarget())return;
            nextLook=t+.61f;
            var p=Spot(w,side,Vector3.zero);
            if(!p)return;
            // The driver shares only a last sighting. Each fighter must
            // independently reacquire a visible hostile before engaging.
            Unit.SetAttackTarget(p,90);
            nextLook=t+1.6f;
        }
        public bool Fighting(){
            var target=Unit.GetAttackTarget();
            if(target && !target.IsDead())return true;
            Squad.State order;
            return Squad.Read(Unit,out order);
        }
        public static bool Read(EntityAlive actor,out PatrolMember member){
            member=null;
            return actor && registry.TryGetValue(actor.entityId,out member) &&
                member.Unit==actor && member.Marching && !actor.AttachedToEntity &&
                !actor.IsDead() && !actor.IsSleeping && !member.Fighting() && !actor.HasInvestigatePosition;
        }
        public void March(Vector3 destination,Vector3 look,float pace){
            if(!Marching || (Goal-destination).sqrMagnitude>4)nextPath=0;
            Goal=destination;Watch=look;Pace=pace;Marching=true;
        }
        public void Advance(){
            if((Unit.position-Goal).sqrMagnitude<2.1f){
                StopPath();
            }else if(Time.time>=nextPath){
                var nav=Unit.getNavigator();
                if(nav!=null && !nav.isPlanningPath()){
                    nextPath=Time.time+.91f+.09f*Slot;
                    Unit.FindPath(Goal,Pace,false,null);
                    ownsPath=true;
                }
            }
            Unit.SetLookPosition(Watch+Vector3.up*1.27f);
        }
        void StopPath(){
            if(!ownsPath || !Unit)return;
            ownsPath=false;
            var nav=Unit.getNavigator();
            if(nav!=null)nav.clearPath();
            if(Unit.moveHelper!=null)Unit.moveHelper.Stop();
        }
        public static void Stop(EntityAlive e){
            PatrolMember m;
            if(e && registry.TryGetValue(e.entityId,out m) && m.Unit==e){
                m.StopPath();
                m.nextPath=Time.time+.24f;
            }
        }
    }
}
namespace UAI {
    public sealed class UAIConsiderationRedMilePatrolling : UAIConsiderationBase {
        public override float GetScore(Context c,object target){
            RedMile.PatrolMember m;
            return RedMile.PatrolMember.Read(c.Self,out m)?1f:0f;
        }
    }
    public sealed class UAITaskRedMilePatrol : UAITaskBase {
        public override void Start(Context c){
            base.Start(c);
            c.ActionData.Started=true;c.ActionData.Executing=true;
            Update(c);
        }
        public override void Update(Context c){
            RedMile.PatrolMember m;
            if(!RedMile.PatrolMember.Read(c.Self,out m)){Stop(c);return;}
            m.Advance();
        }
        public override void Stop(Context c){
            RedMile.PatrolMember.Stop(c.Self);
            base.Stop(c);
        }
    }
}
