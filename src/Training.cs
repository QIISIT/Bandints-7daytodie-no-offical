using System;
using System.Collections.Generic;
using HarmonyLib;
using UnityEngine;

namespace RedMile {
    // Player level, the world's day and the engine's party game stage are different.
    // Only the latter is used here. Individual practice is stored on the actor.
    internal static class Training {
        internal enum Line : byte { None, Blades, Clubs, Smg, Pump, Rifle, Automatic }
        internal static readonly string[] Tracks={"","rmKnives","rmClubs","rmSmg","rmPump","rmRifle","rmAuto"};
        internal static readonly string[] Perks={"","perkDeepCuts","perkPummelPete","perkGunslinger","perkBoomstick","perkDeadEye","perkMachineGunner"};
        static readonly string[] Attributes={"","attAgility","attStrength","attAgility","attStrength","attPerception","attFortitude"};
        static readonly int[] Targets={0,3,9,19,34,54},AttributesFor={1,1,3,5,7,10};
        const string TierKey="rmStageTier";
        public static int Practices,Ranks,Steps;
        static bool warned;
        internal static Line TypeOf(string id) {
            switch(id){
                case "meleeWpnBladeT3Machete":case "meleeWpnBladeT1HuntingKnife":return Line.Blades;
                case "meleeWpnClubT3SteelClub":case "meleeWpnClubT1BaseballBat":return Line.Clubs;
                case "gunHandgunT3SMG5":return Line.Smg;
                case "gunShotgunT2PumpShotgun":return Line.Pump;
                case "gunRifleT2LeverActionRifle":return Line.Rifle;
                case "gunMGT2TacticalAR":return Line.Automatic;
                default:return Line.None;
            }
        }
        public static Line Held(EntityAlive e){
            var c=e.inventory==null?null:e.inventory.holdingItem;
            return c==null?Line.None:TypeOf(c.GetItemName());
        }
        internal static Line Speciality(Role r){
            switch(r){
                case Role.Runner:return Line.Blades;
                case Role.Bruiser:return Line.Clubs;
                case Role.Lookout:return Line.Smg;
                case Role.Breacher:case Role.RoadCaptain:return Line.Pump;
                case Role.Marksman:case Role.Sentry:return Line.Rifle;
                case Role.Cashier:return Line.Automatic;
                default:return Line.None;
            }
        }
        public static int Stage(int stage) {return stage>=250?5:stage>=150?4:stage>=80?3:stage>=35?2:stage>=12?1:0;}
        public static int Tier(EntityAlive e){return e.Buffs==null?0:Mathf.Clamp((int)e.GetCVar(TierKey),0,5);}
        public static int Rank(EntityAlive e,Line line) {
            if(line==Line.None||!e||e.Buffs==null)return 0;
            int hits=(int)e.GetCVar(Tracks[(int)line]);
            int practice=0;while(practice<5 && hits>=Targets[practice+1])practice++;
            Role role=Fighter.Classify(e.EntityClass.entityClassName);
            int baseRank=Speciality(role)==line?(Tier(e)+1)/2:0;
            return Math.Min(5,practice+baseRank);
        }
        static void Raise(Progression p,string name,int level){
            var value=p.GetProgressionValue(name);
            if(value!=null && value.Level<level)value.Level=level;
        }
        static void Apply(EntityAlive e,Line line){
            int rank=Rank(e,line);if(rank<=0)return;
            // Wild SDCS characters can be spawned without a perk table.
            if(e.Progression==null)e.Progression=new Progression(e);
            // The six existing weapon perks have the same 1/3/5/7/10 attribute gates in 3.5.
            Raise(e.Progression,Attributes[(int)line],AttributesFor[rank]);
            Raise(e.Progression,Perks[(int)line],rank);
        }
        public static void LearnStage(EntityAlive e,int stage) {
            int tier=Stage(stage);
            if(tier>Tier(e)){e.Buffs.SetCustomVar(TierKey,tier,false);Steps++;}
            for(int i=1;i<Tracks.Length;i++)Apply(e,(Line)i);
        }
        public static void Assess(Squad.State s,float now){
            if(s.NextRead>now)return;
            var e=s.Unit;s.NextRead=now+3.25f+(e.entityId%5)*.17f;
            if(e.world==null||e.Buffs==null)return;
            try {
                // Match to the closest active party. A remote, higher-level player
                // crossing another biome cannot raise every camp on the map.
                float best=112*112;
                EntityPlayer closest=null;
                foreach(var p in e.world.Players.list){
                    if(!p||p.IsDead()||p.IsSpectator||p.IsIgnoredByAI())continue;
                    float d=(p.position-e.position).sqrMagnitude;
                    if(d>=best)continue;
                    best=d;closest=p;
                }
                if(closest!=null && (!s.Assessed || !e.GetAttackTarget())) {
                    int stage=Math.Max(closest.gameStage,closest.PartyGameStage);
                    LearnStage(e,stage);s.Assessed=true;
                } else if(!s.Restored)LearnStage(e,0);
                s.Restored=true;
                s.Kit=Fighter.Of(e);
            } catch(Exception ex) {Warn(ex);}
        }
        static void Warn(Exception e){if(!warned){warned=true;Log.Warning("[RedMile] Weapon practice: "+e.Message);}}
        struct Attempt {public EntityAlive Who;public Line Track;public int Hp;}
        // DamageEntity is also called for environmental damage, buffs and traps.
        // Credit a live direct combatant only after a successful damage response.
        static void Begin(EntityAlive target,DamageSource src,ref int power,out Attempt attempt) {
            attempt=default(Attempt);
            if(!target || src==null || power<=0 || target.world==null || target.world.IsRemote() || target.IsDead())return;
            if(!(src is DamageSourceEntity))return;
            var from=target.world.GetEntity(src.getEntityId()) as EntityAlive;
            if(!from || from==target || from.EntityClass==null || from.IsDead())return;
            if(target.EntityClass!=null && Fighter.Classify(target.EntityClass.entityClassName)!=Role.None){
                int grade=Tier(target);
                if(grade>0 && power<2000)power=Math.Max(1,Mathf.RoundToInt(power*(1f-.028f*grade)));
            }
            if(!(target is EntityZombie) && !(target is EntityPlayer) && !Team.Soldier(target))return;
            if(Fighter.Classify(from.EntityClass.entityClassName)==Role.None || from.Buffs==null)return;
            var item=src.AttackingItem;
            Line line=item==null || item.IsEmpty() || item.ItemClass==null?Line.None:TypeOf(item.ItemClass.GetItemName());
            if(line==Line.None)line=Held(from);
            if(line==Line.None)return;
            attempt=new Attempt {Who=from,Track=line,Hp=target.Health};
        }
        static bool BodyBefore(EntityAlive __instance,DamageSource __0,ref int __1,out Attempt __state){
            __state=default(Attempt);if(__instance is EntityPlayer)return true;
            try {if(Team.Shield(__instance,__0))return false;Begin(__instance,__0,ref __1,out __state);} catch(Exception ex){Warn(ex);}
            return true;
        }
        static bool PlayerBefore(EntityPlayer __instance,DamageSource __0,ref int __1,out Attempt __state) {
            __state=default(Attempt);
            try{if(Team.Shield(__instance,__0))return false;Begin(__instance,__0,ref __1,out __state);}catch(Exception ex){Warn(ex);}
            return true;
        }
        static void After(EntityAlive __instance,int __result,Attempt __state) {
            var e=__state.Who;
            if(!e || !__instance || (__result<=0 && __instance.Health>=__state.Hp) || e.Buffs==null)return;
            try {
                var line=__state.Track;
                if(line==Line.Pump && Squad.SameVolley(e,Time.time))return;
                string track=Tracks[(int)line];int count=(int)e.GetCVar(track);
                if(count>=54)return;
                int old=Rank(e,line);e.Buffs.SetCustomVar(track,count+1,false);Practices++;
                int level=Rank(e,line);
                if(level>old) {
                    Apply(e,line);Ranks++;
                    Log.Out("[RedMile] practice #"+e.entityId+" "+Perks[(int)line]+" "+old+" -> "+level);
                }
            } catch(Exception ex){Warn(ex);}
        }
        static void Melee(EntityAlive __instance,ref int __result) {
            if(__result<=1||!__instance || __instance.EntityClass==null || Fighter.Classify(__instance.EntityClass.entityClassName)==Role.None)return;
            Line line=Held(__instance);
            if(line==Line.Blades || line==Line.Clubs)__result=Math.Max(2,Mathf.RoundToInt(__result*(1f-Rank(__instance,line)*(line==Line.Blades?.038f:.024f))));
        }
        public static void Install(Harmony h){
            try {
                var t=typeof(Training);
                h.Patch(AccessTools.DeclaredMethod(typeof(EntityAlive),"DamageEntity"),new HarmonyMethod(t,nameof(BodyBefore)),new HarmonyMethod(t,nameof(After)));
                h.Patch(AccessTools.DeclaredMethod(typeof(EntityPlayer),"DamageEntity"),new HarmonyMethod(t,nameof(PlayerBefore)),new HarmonyMethod(t,nameof(After)));
                h.Patch(AccessTools.DeclaredMethod(typeof(EntityAlive),"GetAttackTimeoutTicks"),null,new HarmonyMethod(t,nameof(Melee)));
                Log.Out("[RedMile] game stage and six weapon tracks ready");
            } catch(Exception e){Warn(e);}
        }
    }
}
