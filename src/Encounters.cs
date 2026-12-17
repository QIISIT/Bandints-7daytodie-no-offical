using System;
using UnityEngine;

namespace RedMile {
    internal static class Encounters {
        // Server-side kill events include the credited killer for remote players even if
        // their client is the only side running the inventory's onSelfKilledOther chain.
        static readonly System.Random rng=new System.Random();
        static readonly string[] mute={"rmBusy","rmQuiet","rmAmbushWarn","rmCallWarn","rmBlackWarn","rmRaidWarn","rmRaidLive","rmCampWarn","rmCampLive"};
        static readonly FastTags<TagGroup.Global> zombie=FastTags<TagGroup.Global>.Parse("zombie");
        public static int Rolls,Ambushes,Bounties;
        static int lastVictim=-1,lastTick=-1;
        public static bool Roof(EntityPlayer p) {
            var local=p as EntityPlayerLocal;
            if(local && new IsSheltered().IsValid(new MinEventParams{Self=local,IsLocal=true}))return true;
            var w=p.world;
            int x=Mathf.FloorToInt(p.position.x),y=Mathf.FloorToInt(p.position.y+1.88f),z=Mathf.FloorToInt(p.position.z);
            // Dedicated servers have no weather camera. Sample the central column and
            // require two neighbours as well, so a single bar overhead is not a room.
            int yes=0;
            for(int i=0;i<5;i++){
                int col=x+(i==1?1:i==2?-1:0),row=z+(i==3?1:i==4?-1:0);
                for(int n=y;n<Math.Min(254,y+19);n++) {
                    var b=w.GetBlock(col,n,row);
                    if(b.isair || !b.Block.IsCollideSight || !b.Block.IsMovementBlocked(w,new Vector3i(col,n,row),b,BlockFace.Bottom))continue;
                    if(++yes>=3)return true;
                    break;
                }
                if(i==0 && yes==0)return false;
            }
            return false;
        }
        public static bool Roll(int chance){
            if(chance<=0)return false;
            lock(rng)return rng.Next(100)<chance;
        }
        public static void Killed(ref ModEvents.SEntityKilledData data) {
            try {
                var p=data.KillingEntity as EntityPlayer;
                var victim=data.KilledEntitiy as EntityAlive;
                if(victim && victim.EntityClass!=null && Fighter.Classify(victim.EntityClass.entityClassName)!=Role.None){Outposts.Killed(victim);Wing.Killed(victim);}
                if(!p||!victim||p==victim||p.world==null||p.world.IsRemote()||p.Buffs==null||p.IsDead()||p.IsSpectator)return;
                if(victim.entityId==lastVictim && lastTick==Time.frameCount)return;
                lastVictim=victim.entityId;lastTick=Time.frameCount;
                if(Fighter.Classify(victim.EntityClass.entityClassName)!=Role.None){
                    if(Team.IsAlly(p,Team.Side(victim)))return;
                    if(!p.Buffs.HasBuff("rmRaidLock")&&!p.Buffs.HasBuff("rmWanted")){
                        p.Buffs.AddBuff("rmWanted");++Bounties;
                    }
                    return;
                }
                if(!victim.HasAnyTags(zombie)||p.Progression==null || p.AttachedToEntity || !GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode))return;
                var opts=EntityClass.list[EntityClass.FromString("rmRunner")].Properties;
                if(p.Progression.GetLevel()<opts.GetInt("RMAmbushLevel") || p.IsSafeZoneActive())return;
                foreach(string flag in mute)if(p.Buffs.HasBuff(flag))return;
                if(p.world.IsWithinTraderArea(WorldGrid.At(p.position)))return;
                ++Rolls;
                if(!Roll(opts.GetInt("RMAmbushChance")) || Roof(p))return;
                ++Ambushes;
                p.Buffs.AddBuff("rmAmbushWarn");
            } catch(Exception ex) {Log.Warning("[RedMile] Could not evaluate kill event: "+ex.Message);}
        }
    }
}
