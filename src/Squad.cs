using System;
using System.Collections.Generic;
using UnityEngine;

namespace RedMile {
    // Single authority. Orders are short-lived waypoints, never direct transform changes.
    internal static class Squad {
        internal enum Move { None, Rally, Hook, Push, Displace, Break }
        internal sealed class State {
            public EntityAlive Unit;
            public Fighter Kit;
            public int Target=-1,Side,Round,PreviousHP;
            public Vector3 LastSeen,Anchor,Destination,From,Travel,LastStep;
            public float SeenAt=-99f,ContactAt=-99f,HoldingSince,NextMove,NextBreak,LastHurt=-99f,Since,Until,LastAdvance,LastPath;
            public bool SeenNow,Reload,Running,Called,Assessed,Restored;
            public float NextRead,LastVolley=-10f;
            public Move Order;
        }
        struct Dispatch {public Vector3 Point;public float Expires;}
        static readonly List<Dispatch> calls=new List<Dispatch>();
        static readonly Dictionary<int,State> memory=new Dictionary<int,State>();
        static readonly List<State> active=new List<State>();
        static readonly List<int> stale=new List<int>();
        static int round;
        public static int Contacts,Relays,Hooks,Pushes,Displacements,Retreats,Rallies,Starts,Arrivals,Stalls;
        public static void Reset(){
            calls.Clear();memory.Clear();active.Clear();stale.Clear();round=0;
        }
        public static void Signal(Vector3 point) {
            // A radio ping gives away a fixed location. Moving away never updates it.
            if(calls.Count>=48)calls.RemoveAt(0);
            calls.Add(new Dispatch{Point=point,Expires=Time.time+645f});
        }
        public static bool SameVolley(EntityAlive e,float now) {
            State s;
            if(!memory.TryGetValue(e.entityId,out s)||s.Unit!=e)return false;
            if(now-s.LastVolley<.26f)return true;
            s.LastVolley=now;return false;
        }
        public static bool Read(EntityAlive e,out State s) {
            return memory.TryGetValue(e.entityId,out s) && s.Unit==e && s.Order!=Move.None && Time.time<s.Until;
        }
        internal static void ForgetTarget(EntityAlive unit,EntityPlayer p){
            State s;
            if(!Team.IsAlly(p,Team.Side(unit)) || !memory.TryGetValue(unit.entityId,out s) || s.Target!=p.entityId)return;
            s.Order=Move.None;s.Target=-1;s.SeenNow=false;s.SeenAt=-99f;
        }
        static bool Reloading(EntityAlive e) {
            if(e.inventory==null)return false;
            var item=e.inventory.holdingItemData;
            if(item==null || item.actionData==null)return false;
            for(int j=0;j<item.actionData.Count;j++) {
                var gun=item.actionData[j] as ItemActionRanged.ItemActionDataRanged;
                if(gun!=null && (gun.isReloading || gun.isWeaponReloading))return true;
            }
            return false;
        }
        static void Watch(State s,float t) {
            var e=s.Unit;
            s.SeenNow=s.Reload=false;
            if(e.Health<s.PreviousHP-2) s.LastHurt=t;
            s.PreviousHP=e.Health;
            var p=e.GetAttackTarget() ?? e.GetRevengeTarget();
            if(!p || p.IsDead() || p.IsIgnoredByAI() || Team.Relation(e,p)!=-1)return;
            if(p is EntityPlayer user && (user.IsSpectator || user.IsSafeZoneActive()))return;
            // Sight is required for a new report. Never turn a hearing-only event into a position update.
            if((p.position-e.position).sqrMagnitude>85*85 || !e.IsInViewCone(p.position+Vector3.up) || !e.CanSee(p))return;
            Vector3 pos=p.position;
            if(s.Target!=p.entityId || t-s.SeenAt>4f) {
                ++Contacts;
                s.Target=p.entityId;s.ContactAt=t;s.SeenAt=-99f;s.Anchor=pos;s.HoldingSince=t;s.Travel=Vector3.zero;
                if(s.Order!=Move.Break)s.Order=Move.None;
            }
            float dt=t-s.SeenAt;
            if(dt>.01f && dt<.75f){
                Vector3 step=Vector3.ClampMagnitude((pos-s.LastSeen)/dt,6f);
                s.Travel=Vector3.Lerp(s.Travel,step,.48f);
            } else s.Travel=Vector3.zero;
            if((s.Anchor-pos).sqrMagnitude>2.6f*2.6f) {s.HoldingSince=t;s.Anchor=pos;}
            s.SeenNow=true;s.SeenAt=t;s.LastSeen=pos;s.Reload=Reloading(p);
        }
        static void Radio(State self,float t) {
            if(self.SeenNow || self.Kit.Skill<2)return;
            State report=null;
            float range=27*27;
            foreach(var other in active) {
                if(!other.SeenNow || other.Kit.Skill<2 || self==other || Team.Side(self.Unit)!=Team.Side(other.Unit)) continue;
                float distance=(self.Unit.position-other.Unit.position).sqrMagnitude;
                if(distance>=range || (self.Target!=other.Target && t-self.SeenAt<2f))continue;
                range=distance;report=other;
            }
            if(report==null)return;
            bool fresh=self.Target!=report.Target || t-self.SeenAt>3f;
            if(fresh){
                ++Relays;
                self.ContactAt=t;
                if(self.Kit.Role!=Role.Sentry && self.Unit.GetAttackTarget()==null)
                    self.Unit.SetInvestigatePosition(report.LastSeen,85,true);
            }
            self.Target=report.Target;self.SeenAt=report.SeenAt;self.LastSeen=report.LastSeen;self.Travel=report.Travel;
            self.Anchor=report.Anchor;self.HoldingSince=report.HoldingSince;self.Reload=report.Reload;
        }
        // Conservative, short voxel probes. The game's own navigator still decides reachability.
        static bool Floor(World w,Vector3 p,out Vector3 foot){
            foot=Vector3.zero;
            int x=Mathf.FloorToInt(p.x),z=Mathf.FloorToInt(p.z),baseY=Mathf.FloorToInt(p.y+.22f);
            if(baseY<3 || baseY>251 || w.GetChunkFromWorldPos(x,z)==null)return false;
            for(int i=0;i<5;i++) {
                int y=baseY+(i==0?0:(i%2==1?1:-1)*((i+1)/2));
                if(!w.IsAir(x,y,z)||!w.IsAir(x,y+1,z))continue;
                var pos=new Vector3i(x,y-1,z);
                var b=w.GetBlock(pos);
                if(b.isair||!b.Block.IsMovementBlocked(w,pos,b,BlockFace.Top)||w.IsWithinTraderArea(pos))continue;
                foot=new Vector3(x+.5f,y+.04f,z+.5f);return true;
            }
            return false;
        }
        static bool Occluded(World w,Vector3 a,Vector3 b){
            Vector3 d=b-a;
            // Only score nearby, useful cover. Shots are always resolved by the unmodified weapon ray.
            float dist=d.magnitude;
            if(dist<1.5f)return false;
            d/=dist;
            for(float along=.62f;along<Mathf.Min(7f,dist-.55f);along+=.56f){
                Vector3 p=a+d*along;
                var b0=w.GetBlock(Mathf.FloorToInt(p.x),Mathf.FloorToInt(p.y),Mathf.FloorToInt(p.z));
                if(!b0.isair && b0.Block.IsCollideSight)return true;
            }
            return false;
        }
        static bool Position(World w,State s,Move move,Vector3 other,out Vector3 selected) {
            var start=s.Unit.position;
            Vector3 f=s.LastSeen-start;f.y=0;
            float dist=f.magnitude;
            selected=start;
            if(dist<1.5f)return false;
            f/=dist;
            Vector3 across=new Vector3(f.z,0,-f.x);
            float preferred=s.Side;
            if(move==Move.Hook) {
                float lateral=Vector3.Dot(other-start,across);
                if(Mathf.Abs(lateral)>1.5f)preferred=lateral>0?-1:1;
            }
            bool withdraw=move==Move.Break;
            float best=-100f;
            Vector3 goal=s.LastSeen+Vector3.up*1.43f;
            for(int i=0;i<12;i++) {
                int k=i/2;
                float sign=(i%2==0?preferred:-preferred);
                float shift,forward;
                switch(move) {
                    case Move.Hook: shift=4.6f+k*.96f; forward=Mathf.Min(dist-3.5f,dist*(.18f+.10f*(k%3))+2.5f);break;
                    case Move.Push: shift=1.7f+(k%3)*.82f; forward=Mathf.Min(dist-2.8f,5.1f+.9f*k);break;
                    case Move.Break: shift=2.1f+k*1.1f; forward=-1.5f-(k%3)*1.67f;break;
                    default:shift=2.9f+k*.71f; forward=1.6f*(k%3-1);break;
                }
                var p=start+across*sign*shift+f*forward;
                if(move==Move.Hook || move==Move.Push) p+=Vector3.ClampMagnitude(s.Travel*.38f,1.8f);
                Vector3 dest;
                if(!Floor(w,p,out dest) || (dest-start).sqrMagnitude<3f || (dest-s.LastSeen).sqrMagnitude<4f)continue;
                bool blocked=Occluded(w,dest+Vector3.up*1.46f,goal);
                bool crouch=blocked||Occluded(w,dest+Vector3.up*.89f,goal);
                float score=withdraw?(blocked?17f:crouch?12f:1.5f):(blocked?-3.2f:crouch?7:3);
                if(sign==preferred)score+=1.8f;
                if(move==Move.Hook) score+=Mathf.Min(4f,(dest-other).magnitude*.26f);
                if(move==Move.Push) score-=.47f*(dest-s.LastSeen).magnitude;
                if(dest.y>start.y && !withdraw)score+=1.5f;
                if(dest.y<start.y-1.1f)score-=2f;
                if(Occluded(w,start+Vector3.up,dest+Vector3.up))score-=3.5f;
                score-=.26f*(dest-start).magnitude;
                foreach(var mate in active) if(mate!=s && (mate.Unit.position-dest).sqrMagnitude<6.25f)score-=6;
                if(score>best){selected=dest;best=score;}
            }
            return best>-50f;
        }
        static void Issue(State s,Move move,Vector3 dest,float now,float duration,float cooldown) {
            s.Order=move;s.Destination=dest;s.Running=false;s.Since=now;s.Until=now+duration;s.NextMove=now+cooldown*(1-.041f*s.Kit.Tier);
            s.From=s.Unit.position;s.LastStep=s.From;s.LastAdvance=now;s.LastPath=-5;
            s.Side=-s.Side;
            switch(move){
                case Move.Break:++Retreats;s.NextBreak=now+12f;break;
                case Move.Displace:++Displacements;break;
                case Move.Hook:++Hooks;break;
                case Move.Push:++Pushes;break;
                case Move.Rally:++Rallies;s.Called=true;break;
            }
        }
        static void Plan(World w,State s,float t) {
            var e=s.Unit;
            if(s.Order!=Move.None && t>=s.Until)s.Order=Move.None;
            if(s.Kit.Role==Role.Sentry || e.Buffs.HasBuff("SdcsIsHealing") || e.IsSleeping || e.IsSwimming()) {s.Order=Move.None;return;}
            if(s.Order==Move.None && t>=s.NextMove && (s.Target<0 || t-s.SeenAt>2f)){
                Vector3 guide;
                if(Wing.Destination(e,out guide) || War.Destination(e,out guide)){
                    Issue(s,Move.Rally,guide,t,2.2f,1.6f);return;
                }
            }
            if(s.Target<0 || t-s.SeenAt>7f) {
                if(!s.Called && s.Target<0 && e.Buffs.HasBuff("rmPursuit")){
                    float radius=42*42;
                    Vector3 point=Vector3.zero;
                    foreach(var call in calls) {
                        float d=(e.position-call.Point).sqrMagnitude;
                        if(d>=radius || d<16)continue;
                        radius=d;point=call.Point;
                    }
                    if(radius<42*42) {
                        Vector3 step=point-e.position;
                        Vector3 side=new Vector3(step.z,0,-step.x).normalized;
                        Vector3 dest;
                        if(Floor(w,point-step.normalized*2.8f+side*s.Side*3.4f,out dest))
                            Issue(s,Move.Rally,dest,t,8f,0);
                    }
                }
                return;
            }
            if(s.Kit.Skill<2)return;
            var dist=(s.LastSeen-e.position).magnitude;
            bool hurt=t-s.LastHurt<1.55f;
            bool critical=e.Health<e.GetMaxHealth()*.41f;
            Vector3 choice;
            if(critical && t>s.NextBreak && dist>2.4f && dist<36f && (hurt||s.SeenNow) && s.Order!=Move.Break) {
                s.NextBreak=t+2f;
                if(Position(w,s,Move.Break,s.LastSeen,out choice)) {
                    Issue(s,Move.Break,choice,t,2.9f,4.5f); return;
                }
            }
            if(s.Order!=Move.None){
                if(s.Order!=Move.Break && (dist<3.8f || (s.Order==Move.Push && dist<5f)))s.Order=Move.None;
                return;
            }
            if(critical || t<s.NextMove || dist<5.4f || dist>42f || t-s.ContactAt<.68f || Reloading(e))return;
            State anchor=null;
            bool occupied=false;
            foreach(var mate in active) {
                if(mate==s || Team.Side(mate.Unit)!=Team.Side(e) || mate.Target!=s.Target || t-mate.SeenAt>4.3f || (e.position-mate.Unit.position).sqrMagnitude>29*29)continue;
                if(mate.Order!=Move.None && mate.Order!=Move.Rally){occupied=true;break;}
                if(!mate.Kit.Shooter || mate.Unit.Health<mate.Unit.GetMaxHealth()*.35f || Reloading(mate.Unit))continue;
                if(anchor==null || mate.SeenNow&&!anchor.SeenNow || mate.Kit.Elite && !anchor.Kit.Elite && mate.SeenNow==anchor.SeenNow)anchor=mate;
            }
            if(occupied)return;
            var mode=Move.None;
            bool fast=s.Kit.Skill==3;
            float dwell=t-s.HoldingSince,blind=t-s.SeenAt;
            bool lost=blind>(fast?.57f:1.1f) && blind<4.4f;
            if(s.Reload && blind<.55f && dist<18f && !s.Kit.Elite)mode=Move.Push;
            else if(hurt && dist>7.5f && s.Kit.Shooter)mode=Move.Displace;
            else if(anchor!=null && !s.Kit.Elite && dist<30f && (s.Kit.Mobile || !s.SeenNow || anchor.Kit.Elite)
                    && (lost || dwell>(fast?1.10f:1.65f)) && blind<5f)mode=Move.Hook;
            else if(anchor==null && s.Kit.Shooter && dwell>3.2f && s.SeenNow && dist>10f && t-s.ContactAt>3.4f)
                mode=Move.Displace;
            if(mode==Move.None)return;
            s.NextMove=t+1.25f;
            if(Position(w,s,mode,anchor!=null?anchor.Unit.position:s.LastSeen,out choice)) {
                float cooldown=(s.Kit.Elite?9.5f:s.Kit.Mobile?6.1f:7.1f)*(fast?.82f:1f);
                Issue(s,mode,choice,t,mode==Move.Hook?3.75f:2.7f,cooldown);
            }
        }
        public static void Tick(World w,float now){
            ++round;
            for(int i=calls.Count-1;i>=0;i--)if(now>calls[i].Expires)calls.RemoveAt(i);
            active.Clear();
            foreach(var entity in w.Entities.list) {
                EntityAlive e=entity as EntityAlive;
                if(!e || e.EntityClass==null || Fighter.Classify(e.EntityClass.entityClassName)==Role.None || e.IsDead() || e.AttachedToEntity || e.isEntityRemote || e.Buffs==null || e.IsMarkedForUnload())continue;
                State s;
                if(!memory.TryGetValue(e.entityId,out s) || s.Unit!=e) {
                    s=new State {Unit=e,Kit=Fighter.Of(e),Side=(e.entityId&1)==0?1:-1,PreviousHP=e.Health};
                    memory[e.entityId]=s;
                }
                active.Add(s);s.Round=round;Training.Assess(s,now);
                Watch(s,now);
            }
            if(memory.Count>active.Count) {
                stale.Clear();
                foreach(var item in memory) if(item.Value.Round!=round)stale.Add(item.Key);
                foreach(int id in stale)memory.Remove(id);
            }
            foreach(var s in active)Radio(s,now);
            // The entry player must move before the supporting shooter considers leaving cover.
            for(int pass=0;pass<2;pass++) foreach(var s in active) if(s.Kit.Mobile==(pass==0))Plan(w,s,now);
        }
        public static void Advance(UAI.Context context,State s) {
            float now=Time.time;
            var e=context.Self;
            if(!s.Running) {
                s.Running=true;s.LastAdvance=now;Starts++;
            }
            var distance=(e.position-s.Destination).sqrMagnitude;
            if(distance<1.7f){s.Order=Move.None;++Arrivals;return;}
            if((e.position-s.LastStep).sqrMagnitude>.24f) {s.LastStep=e.position;s.LastAdvance=now;}
            if(now-s.LastAdvance>1.18f) {s.Order=Move.None;++Stalls;return;}
            if(now-s.LastPath>.65f && (e.getNavigator()==null || !e.getNavigator().isPlanningPath())) {
                s.LastPath=now;
                e.FindPath(s.Destination,e.GetMoveSpeedAggro(),false,null);
            }
            e.SetLookPosition((s.Order==Move.Rally || s.Order==Move.Break?s.Destination:s.LastSeen)+Vector3.up*1.28f);
        }
    }
}
namespace UAI {
    public sealed class UAIConsiderationRedMileOrder : UAIConsiderationBase {
        public override float GetScore(Context c,object target) {
            RedMile.Squad.State state;
            return RedMile.Squad.Read(c.Self,out state)?1f:0f;
        }
    }
    public sealed class UAITaskRedMileStep : UAITaskBase {
        public override void Start(Context c) {
            base.Start(c);
            c.ActionData.Started=true;c.ActionData.Executing=true;
            Update(c);
        }
        public override void Update(Context c) {
            RedMile.Squad.State s;
            if(!RedMile.Squad.Read(c.Self,out s) || c.Self.IsDead()) {Stop(c);return;}
            RedMile.Squad.Advance(c,s);
            if(s.Order==RedMile.Squad.Move.None)Stop(c);
        }
        public override void Stop(Context c) {
            if(c.Self){
                RedMile.Squad.State s;
                if(RedMile.Squad.Read(c.Self,out s))s.Order=RedMile.Squad.Move.None;
                var nav=c.Self.getNavigator();if(nav!=null)nav.clearPath();
                if(c.Self.moveHelper!=null)c.Self.moveHelper.Stop();
            }
            base.Stop(c);
        }
    }
}
