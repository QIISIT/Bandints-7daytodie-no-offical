using System;
using System.Reflection;
using HarmonyLib;
using UnityEngine;

namespace RedMile {
    internal enum Role : byte { None,Runner,Bruiser,Lookout,Breacher,Marksman,Cashier,RoadCaptain,Sentry }
    internal struct Fighter {
        public Role Role;
        public int Skill,Tier,Rank;
        public bool Elite { get {return Role==Role.Cashier || Role==Role.Sentry || Role==Role.Marksman;} }
        public bool Mobile { get {return Role==Role.Runner || Role==Role.Breacher || Role==Role.RoadCaptain || Role==Role.Bruiser;} }
        public bool Shooter { get {return Role>=Role.Lookout;} }
        public static Role Classify(string n) {
            switch(n) {
                case "rmRunner":return Role.Runner;
                case "rmBruiser":return Role.Bruiser;
                case "rmLookout":return Role.Lookout;
                case "rmBreacher":return Role.Breacher;
                case "rmMarksman":return Role.Marksman;
                case "rmCashier":return Role.Cashier;
                case "rmRoadCaptain":return Role.RoadCaptain;
                case "rmSentry":return Role.Sentry;
                default:return Role.None;
            }
        }
        public static Fighter Of(EntityAlive e) {
            if(!e || e.EntityClass==null)return default(Fighter);
            var info=e.EntityClass;
            Role r=Classify(info.entityClassName);
            if(r==Role.None)return default(Fighter);
            int level=info.Properties.GetInt("RMSkill");
            return new Fighter {Role=r,Skill=Mathf.Clamp(level,1,3),Tier=Training.Tier(e),Rank=Training.Rank(e,Training.Held(e))};
        }
    }
    // NPCCore 3.5.02 reads a few process-wide settings without an actor argument.
    // A short thread-local scope shadows their return values for just the current
    // Red Mile method call. No settings, arrays or shared NPC definitions are modified.
    internal static class Veterans {
        [ThreadStatic] static Fighter actor;
        static readonly float[] marks={91f,84f,68f}, assault={85f,70f,47f};
        static readonly float[] veteran={95f,89f,78f}, brutal={91f,79f,59f};
        public static int AimRolls,Delays,Bursts,FlankChecks,DamageChecks;
        static bool initialized;
        static int ok,missing;
        static HarmonyMethod Hook(string name){return name==null?null:new HarmonyMethod(typeof(Veterans),name);}
        static void Patch(Harmony h,string type,string method,string enter,string exit,bool scope=false) {
            try {
                var target=AccessTools.Method(type+":"+method);
                if(target==null)throw new MissingMethodException(type,method);
                h.Patch(target,Hook(enter),Hook(exit),null,scope?Hook(nameof(Leave)):null,null);
                ok++;
            }catch(Exception e){
                ++missing; Log.Warning("[RedMile] Optional adjustment skipped: "+type+"."+method+" "+e.Message);
            }
        }
        public static void Install(){
            if(initialized)return;
            initialized=true;
            const string ctl="AvatarSdcsNpcController";
            var h=new Harmony("redmile.tactics.v350");
            Training.Install(h);
            Patch(h,"SdcsBanditAim","TryAim",nameof(Enter),null,true);
            Patch(h,"SdcsAimDelay","Arm",nameof(Enter),null,true);
            Patch(h,"SdcsAimDelay","Engage",nameof(Enter),null,true);
            Patch(h,"SdcsGunBurstPatch","Prefix",nameof(Enter),null,true);
            Patch(h,"UAI.UAIConsiderationSdcsSquadFlank","GetScore",nameof(EnterContext),null,true);
            Patch(h,ctl,"get_BanditHitChances",null,nameof(Chances));
            Patch(h,ctl,"BanditAimDelayRange",null,nameof(Reaction));
            Patch(h,ctl,"BanditPlayerDamageOf",null,nameof(PlayerDamage));
            Patch(h,ctl,"get_GunBurstTargetRpsAuto",null,nameof(Automatic));
            Patch(h,ctl,"get_GunBurstTargetRpsSemi",null,nameof(Semiauto));
            Patch(h,ctl,"get_CoverSquadFlankHiddenSeconds",null,nameof(Hidden));
            Patch(h,ctl,"get_CoverSquadFlankCooldownSeconds",null,nameof(Cooldown));
            Log.Out("[RedMile] NPCCore tactical hooks "+ok+" ready, "+missing+" unavailable");
        }
        static void Enter(EntityAlive __0,out Fighter __state){__state=actor;actor=Fighter.Of(__0);}
        static void EnterContext(UAI.Context __0,out Fighter __state){__state=actor;actor=Fighter.Of(__0.Self);}
        static void Leave(Fighter __state){actor=__state;}
        static void Chances(ref float[] __result) {
            if(actor.Skill<2)return;
            ++AimRolls;
            __result=actor.Elite ? (actor.Skill==3?veteran:marks) : (actor.Skill==3?brutal:assault);
        }
        static void Reaction(ref float __1,ref float __2) {
            if(actor.Skill<2)return;
            ++Delays;
            float multiplier=(actor.Skill==3?.72f:1f)*(1-.026f*actor.Tier-.023f*actor.Rank);
            __1=multiplier*(actor.Elite?.19f:.26f);
            __2=multiplier*(actor.Elite?.34f:.47f);
        }
        static void PlayerDamage(EntityAlive __0,ref float __result) {
            Fighter who=Fighter.Of(__0);
            if(who.Skill<2 || __result<=0f)return;
            ++DamageChecks;
            // Respect non-default damage settings and capped or disabled damage.
            __result=Math.Max(__result,Math.Min(1f,__result*(who.Skill==3?1.8f:1.52f)));
        }
        static void Automatic(ref float __result) {
            if(actor.Skill<2)return;
            ++Bursts; __result=(actor.Skill==3?6.0f:4.45f)*(1+.028f*actor.Rank);
        }
        static void Semiauto(ref float __result) {
            if(actor.Skill<2)return;
            ++Bursts; __result=(actor.Skill==3?3.1f:2.45f)*(1+.023f*actor.Rank);
        }
        static void Hidden(ref float __result) {
            if(actor.Skill<2)return;
            ++FlankChecks; __result=actor.Skill==3?1.0f:1.85f;
        }
        static void Cooldown(ref float __result) {
            if(actor.Skill>=2)__result=actor.Skill==3?3.2f:4.8f;
        }
    }
}
