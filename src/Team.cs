using System;
using System.Collections.Generic;
using HarmonyLib;
using UnityEngine;

namespace RedMile {
    // Allegiance is per actor, never a global rewrite of 'bandits', players or traders.
    // Zero is unassigned. The two actual values in saved CVars are 1 and 2.
    internal static class Team {
        internal const string Oath="rmAllegiance", Crew="rmCrewSide";
        static readonly string[] requests={"rmJoinMile","rmJoinBreakers","rmResign"};
        static readonly string[] badges={"rmPactMile","rmPactBreakers"};
        static readonly string[] orders={"rmWingCall","rmWingHold","rmWingStop"};
        static readonly List<EntityAlive> people=new List<EntityAlive>();
        static readonly List<EntityAlive> units=new List<EntityAlive>();
        static float next;
        public static int Agreements,Clashes,Rejected;
        internal static string Title(int side){return Localization.Get(side==0?"rmTeam0":side==1?"rmTeam1":"rmFree");}
        internal static bool Soldier(EntityAlive actor){
            return actor && actor.EntityClass!=null && Fighter.Classify(actor.EntityClass.entityClassName)!=Role.None;
        }
        internal static int Member(EntityPlayer p){
            if(!p || p.Buffs==null)return -1;
            int side=(int)p.GetCVar(Oath)-1;
            return side==0 || side==1?side:-1;
        }
        internal static bool IsAlly(EntityPlayer p,int side){return side>=0 && Member(p)==side;}
        internal static int Side(EntityAlive soldier){
            return soldier && soldier.Buffs!=null && soldier.GetCVar(Crew)==2f?1:0;
        }
        internal static void Assign(EntityAlive e,int side){
            if(!Soldier(e) || e.Buffs==null || side<0 || side>1)return;
            e.Buffs.SetCustomVar(Crew,side+1,true,CVarOperation.set,true);
            Disengage(e);
        }
        // Return 0 to leave a completely unrelated interaction to the engine.
        internal static int Relation(EntityAlive a,EntityAlive b) {
            if(!a || !b || a==b)return 0;
            bool first=Soldier(a),second=Soldier(b);
            if(!first && !second)return 0;
            if(a.EntityClass?.entityClassName=="rmRada" || b.EntityClass?.entityClassName=="rmRada")return 1;
            if(first && second)return Side(a)==Side(b)?1:-1;
            var other=first?b:a;
            if(other is EntityZombie)return -1;
            var player=other as EntityPlayer;
            if(!player)return 0;
            return IsAlly(player,Side(first?a:b))?1:-1;
        }
        static void Disengage(EntityAlive e){
            if(Relation(e,e.GetAttackTarget())>0)e.SetAttackTarget(null,0);
            if(Relation(e,e.GetRevengeTarget())>0)e.SetRevengeTarget(null);
        }
        static void Value(EntityAlive __0,EntityAlive __1,ref float __result) {
            int r=Relation(__0,__1);if(r!=0)__result=r>0?1000f:0f;
        }
        static void Tier(EntityAlive __0,EntityAlive __1,ref FactionManager.Relationship __result) {
            int r=Relation(__0,__1);
            if(r!=0)__result=r>0?FactionManager.Relationship.Love:FactionManager.Relationship.Hate;
        }
        static void Enemy(Entity __0,Entity __1,ref bool __result){
            int r=Relation(__0 as EntityAlive,__1 as EntityAlive);if(r!=0)__result=r<0;
        }
        static void Friendly(Entity __0,Entity __1,ref bool __result){
            int r=Relation(__0 as EntityAlive,__1 as EntityAlive);if(r!=0)__result=r>0;
        }
        static void Damage(Entity __0,Entity __1,ref bool __result){
            var a=__0 as EntityAlive;var b=__1 as EntityAlive;
            if(Relation(a,b)>0)__result=false;
            else if(Soldier(a) && Soldier(b) && Side(a)!=Side(b))__result=true;
        }
        static bool Target(EntityAlive __instance,EntityAlive __0){
            return !__0 || Relation(__instance,__0)<=0;
        }
        static void Temporary(EntityAlive __instance,ref bool __result){
            if(__result && Soldier(__instance) && __instance.Buffs!=null &&
               (__instance.GetCVar("rmWingLeader")>0 || __instance.GetCVar("rmRaidPost")>0))__result=false;
        }
        static void Identity(EntityAlive __instance,ref string __result){
            if(!Soldier(__instance)||string.IsNullOrEmpty(__result))return;
            __result=Title(Side(__instance))+" • "+__result;
        }
        static void Hook(Harmony h,Type owner,string name,string method,bool before=false){
            if(owner==null)return;
            var code=AccessTools.DeclaredMethod(owner,name);
            if(code==null)return;
            var patch=new HarmonyMethod(typeof(Team),method);
            if(before)h.Patch(code,prefix:patch);else h.Patch(code,postfix:patch);
        }
        public static void Install(){
            try{
                var h=new Harmony("redmile.factions");
                Hook(h,typeof(FactionManager),"GetRelationshipTier",nameof(Tier));
                Hook(h,typeof(FactionManager),"GetRelationshipValue",nameof(Value));
                var target=AccessTools.TypeByName("EntityTargetingUtilities");
                Hook(h,target,"IsAlly",nameof(Friendly));
                Hook(h,target,"IsEnemy",nameof(Enemy));
                Hook(h,target,"IsEnemyByFaction",nameof(Enemy));
                Hook(h,target,"CanDamage",nameof(Damage));
                Hook(h,target,"CanTakeDamage",nameof(Damage));
                var sd=AccessTools.TypeByName("EntityAliveSDXV4");
                Hook(h,typeof(EntityAlive),"SetAttackTarget",nameof(Target),true);
                Hook(h,typeof(EntityAlive),"SetRevengeTarget",nameof(Target),true);
                Hook(h,sd,"SetAttackTarget",nameof(Target),true);
                Hook(h,sd,"SetRevengeTarget",nameof(Target),true);
                Hook(h,sd,"get_EntityName",nameof(Identity));
                Hook(h,sd,"IsSavedToFile",nameof(Temporary));
                Log.Out("[RedMile] faction relations installed");
            }catch(Exception ex){Log.Warning("[RedMile] faction hook: "+ex);}
        }
        internal static bool Shield(EntityAlive target,DamageSource src) {
            if(!target || !(src is DamageSourceEntity) || target.world==null || (!Soldier(target) && !(target is EntityPlayer)))return false;
            if(Relation(target,target.world.GetEntity(src.getEntityId()) as EntityAlive)<=0)return false;
            ++Rejected;return true;
        }
        internal static void Tell(EntityPlayer p,string text){
            if(p && (p is EntityPlayerLocal || p.isEntityRemote))GameManager.ShowTooltipMP(p,text);
        }
        internal static string Change(World w,EntityPlayer p,int side){
            if(!p || p.Buffs==null || p.IsDead() || side< -1 || side>1)return Localization.Get("rmNeedPlayer");
            int old=Member(p);
            if(side==old)return Title(old);
            if(p.Buffs.HasBuff("rmPactLock") || (side>=0 && old>=0))return Localization.Get("rmPactWait");
            Wing.Dismiss(w,p);
            p.Buffs.SetCustomVar(Oath,side+1,true,CVarOperation.set,true);
            foreach(var badge in badges)if(p.Buffs.HasBuff(badge))p.Buffs.RemoveBuff(badge);
            if(side>=0)p.Buffs.AddBuff(badges[side]);
            p.Buffs.AddBuff("rmPactLock");
            foreach(var ent in w.Entities.list){
                var s=ent as EntityAlive;
                if(!Soldier(s) || s.IsDead() || s.Buffs==null)continue;
                Disengage(s);Squad.ForgetTarget(s,p);
            }
            Agreements++;
            string text=Localization.Get("rmSigned")+" "+Title(side);
            Tell(p,text);return text;
        }
        // Only unclaimed ambient and encounter units use this fallback. Scripted
        // garrisons, convoys and companions all get a side when spawned.
        static void Adopt(World w,EntityAlive e){
            if(e.GetCVar(Crew)!=0)return;
            var p=w.GetClosestPlayer(e.position,95f,false);
            int side=Member(p);
            int team=side<0?(int)((w.GetWorldTime()/750+(uint)w.Seed)&1):1-side;
            Assign(e,team);
        }
        static void Commands(World w,EntityPlayer p){
            if(!p || p.Buffs==null || p.IsDead())return;
            for(int i=0;i<requests.Length;i++)if(p.Buffs.HasBuff(requests[i])){
                p.Buffs.RemoveBuff(requests[i]);
                Change(w,p,i<2?i:-1);
            }
            for(int i=0;i<orders.Length;i++)if(p.Buffs.HasBuff(orders[i])){
                p.Buffs.RemoveBuff(orders[i]);
                Tell(p,Wing.Order(w,p,i));
            }
        }
        public static void Clear(World w){
            Wing.Clear(w);people.Clear();units.Clear();next=0;
        }
        public static void Tick(World w,float now){
            if(now<next || w.Players==null)return;
            next=now+.54f;
            foreach(var p in w.Players.list)Commands(w,p);
            Wing.Tick(w,now);
            if(w.Players.list.Count==0)return;
            people.Clear();units.Clear();
            foreach(var ent in w.Entities.list){
                var e=ent as EntityAlive;
                if(!e || e.IsDead() || e.IsMarkedForUnload() || e.Buffs==null)continue;
                if(e is EntityZombie && !e.IsSleeping){people.Add(e);continue;}
                if(!Soldier(e))continue;
                Adopt(w,e);
                if(e.AttachedToEntity || e.IsSleeping)continue;
                units.Add(e);people.Add(e);
            }
            foreach(var e in units){
                Disengage(e);
                var present=e.GetAttackTarget();
                if(present && !present.IsDead() && !present.IsMarkedForUnload() && (present.position-e.position).sqrMagnitude<40*40)continue;
                EntityAlive chosen=null;
                float distance=Fighter.Classify(e.EntityClass.entityClassName)==Role.Sentry?54*54:34*34;
                foreach(var candidate in people){
                    if(e==candidate || (candidate.position-e.position).sqrMagnitude>=distance || candidate.IsIgnoredByAI())continue;
                    float d=(candidate.position-e.position).sqrMagnitude;
                    if(Relation(e,candidate)!=-1 || (d>9*9 && !e.IsInViewCone(candidate.position+Vector3.up) && candidate.GetAttackTarget()!=e))continue;
                    if(!e.CanSee(candidate))continue;
                    chosen=candidate;distance=d;
                }
                if(!chosen)continue;
                e.SetAttackTarget(chosen,130);
                if(Soldier(chosen))Clashes++;
                // Zombies can notice a nearby gunman without losing a closer player target.
                var z=chosen as EntityZombie;
                if(z && distance<=18*18 && !z.GetAttackTarget() && !z.GetRevengeTarget() && z.CanSee(e))z.SetAttackTarget(e,95);
            }
        }
    }
}
