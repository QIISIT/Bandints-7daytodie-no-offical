using System;
using System.Collections.Generic;
using UnityEngine;

namespace RedMile {
    // A player can second one volunteer from a friendly garrison. Only the
    // position and stats persist. Reloading cannot heal or recall them.
    internal static class Wing {
        sealed class Post {
            public EntityPlayer Owner;
            public EntityAlive Unit;
            public bool Hold;
            public Vector3 Point;
            public float Sync,Home,SettleUntil;
        }
        const string State="rmPartner",Leader="rmWingLeader",Life="rmWingLife",Grade="rmWingTier";
        static readonly string[] where={"rmWingX","rmWingY","rmWingZ"};
        static readonly Dictionary<int,Post> roster=new Dictionary<int,Post>();
        static readonly List<int> expired=new List<int>();
        static void Put(EntityPlayer p,string key,float value){
            if(p.GetCVar(key)!=value)p.Buffs.SetCustomVar(key,value,true,CVarOperation.set,true);
        }
        static Vector3 Position(EntityPlayer p){return new Vector3(p.GetCVar(where[0]),p.GetCVar(where[1]),p.GetCVar(where[2]));}
        static void Record(Post slot){
            var p=slot.Owner;var e=slot.Unit;
            if(!p || p.Buffs==null || !e || e.Buffs==null || e.IsDead())return;
            Vector3 pos=e.position;
            for(int i=0;i<3;i++)Put(p,where[i],pos[i]);
            Put(p,Life,Math.Max(1,e.Health));Put(p,Grade,Training.Tier(e));
            for(int i=1;i<=6;i++)Put(p,"rmWingPractice"+i,e.GetCVar(Training.Tracks[i]));
        }
        static string RoleFor(int side){return side==0?"rmLookout":"rmBreacher";}
        static bool Vacant(World w,Vector3i pos){
            return pos.y>1 && pos.y<244 && w.GetChunkFromWorldPos(pos.x,pos.z)!=null &&
                w.GetBlock(pos).isair && w.GetBlock(pos+Vector3i.up).isair && !w.GetBlock(pos-Vector3i.up).isair &&
                !w.IsWater(pos.x,pos.y,pos.z) && !w.IsWithinTraderArea(pos);
        }
        // An actor can be saved halfway through a step, jump or short drop.
        // Resolve the same column only. Never move through a floor or roof,
        // across a wall, or into an unloaded chunk to restore a fighter.
        static bool Footing(World w,ref Vector3i cell){
            if(cell.y<2 || cell.y>244 || w.GetChunkFromWorldPos(cell.x,cell.z)==null)return false;
            if(!w.GetBlock(cell).isair){
                var above=cell+Vector3i.up;
                if(!Vacant(w,above))return false;
                cell=above;return true;
            }
            for(int i=0;i<3;i++){
                var below=cell-Vector3i.up;
                if(!w.GetBlock(below).isair)break;
                cell=below;
                if(Vacant(w,cell))return true;
            }
            return false;
        }
        static bool Place(World w,EntityPlayer p,Vector3 pos,bool fresh,bool recall=false){
            int side=Team.Member(p);
            if(side<0 || roster.ContainsKey(p.entityId))return false;
            var cell=WorldGrid.At(pos);
            if(!Vacant(w,cell) && (fresh || recall || !Footing(w,ref cell)))return false;
            var role=RoleFor(side);
            var e=EntityFactory.CreateEntity(EntityClass.FromString(role),cell.ToVector3()+new Vector3(.5f,.08f,.5f),Vector3.zero) as EntityAlive;
            if(!e)return false;
            e.SetSpawnerSource(EnumSpawnerSource.StaticSpawner);
            w.SpawnEntityInWorld(e);Team.Assign(e,side);
            e.Buffs.SetCustomVar(Leader,p.entityId,false);
            if(!fresh){
                for(int j=1;j<=6;j++)e.Buffs.SetCustomVar(Training.Tracks[j],Mathf.Clamp(p.GetCVar("rmWingPractice"+j),0,54),false);
                e.Buffs.SetCustomVar("rmStageTier",Mathf.Clamp(p.GetCVar(Grade),0,5),false);
            }
            Training.LearnStage(e,Math.Max(p.gameStage,p.PartyGameStage));
            if(!fresh)e.Health=Mathf.Clamp((int)p.GetCVar(Life),1,e.GetMaxHealth());
            if(fresh || recall)Put(p,State,1);
            var slot=new Post{Owner=p,Unit=e,SettleUntil=fresh?0:Time.time+3f,Hold=p.GetCVar(State)==2,Point=e.position};
            roster.Add(p.entityId,slot);Record(slot);
            return true;
        }
        static void ClearStatus(EntityPlayer p,bool killed){
            if(!p || p.Buffs==null)return;
            Put(p,State,0);Put(p,Life,0);
            if(killed && !p.Buffs.HasBuff("rmWingRest")){
                p.Buffs.AddBuff("rmWingRest");Team.Tell(p,Localization.Get("rmWingLost"));
            }
        }
        static void Release(World w,Post slot){
            var e=slot.Unit;
            if(e && !e.IsDead() && !e.IsMarkedForUnload() && w!=null && w.GetEntity(e.entityId)==e)
                w.RemoveEntity(e.entityId,EnumRemoveEntityReason.Despawned);
        }
        public static void Dismiss(World w,EntityPlayer p){
            Post slot;
            if(roster.TryGetValue(p.entityId,out slot)){
                roster.Remove(p.entityId);Release(w,slot);
            }
            ClearStatus(p,false);
        }
        public static string Status(EntityPlayer p){
            Post slot;
            if(roster.TryGetValue(p.entityId,out slot) && slot.Unit)
                return Localization.Get(slot.Hold?"rmWingStays":"rmWingFollows")+" • "+slot.Unit.Health+" HP";
            if(p.GetCVar(State)>0)return Localization.Get("rmWingStation")+" "+WorldGrid.At(Position(p));
            return Localization.Get("rmWingNone");
        }
        public static string Order(World w,EntityPlayer p,int action){
            if(!p || p.IsDead() || p.Buffs==null)return Localization.Get("rmNeedPlayer");
            if(action==2){
                if(p.GetCVar(State)!=0 && !p.Buffs.HasBuff("rmWingRest"))p.Buffs.AddBuff("rmWingRest");
                Dismiss(w,p);return Localization.Get("rmWingEnded");
            }
            int side=Team.Member(p);
            if(side<0)return Localization.Get("rmWingPact");
            if(p.Buffs.HasBuff("rmWingRest"))return Localization.Get("rmWingBusy");
            Post slot;
            if(roster.TryGetValue(p.entityId,out slot) && slot.Unit){
                slot.Hold=action==1;slot.Point=slot.Unit.position;slot.Home=0;
                Put(p,State,slot.Hold?2:1);Record(slot);
                return Status(p);
            }
            if(action==1)return Status(p);
            // A member left behind by a long drive may be waiting in an
            // unloaded or rebuilt cell. A new order at a friendly gate
            // brings back the same wounded volunteer. Never duplicate a live
            // actor, recruit in the field or bypass a death cooldown.
            bool recall=p.GetCVar(State)>0;
            if(recall && p.GetCVar(Life)<=0)return Status(p);
            var f=Outposts.Nearest(p.position,46,true,side);
            if(f==null || !f.Active || !Outposts.Recognized(w,f))
                return recall?Status(p)+" • "+Localization.Get("rmWingRegroup"):Localization.Get("rmWingBase");
            foreach(int x in new[]{0,1,-1,2,-2})foreach(int z in new[]{-1,1}){
                var at=f.At(new Vector3i(x,1,z*(f.Style+6)));
                if((p.position-at.ToVector3()).sqrMagnitude<4)continue;
                if(Place(w,p,at.ToVector3(),!recall,recall))return Status(p);
            }
            return Localization.Get("rmWingBase");
        }
        public static bool Destination(EntityAlive e,out Vector3 dest){
            dest=Vector3.zero;
            int leader=(int)e.GetCVar(Leader);Post slot;
            if(leader==0 || !roster.TryGetValue(leader,out slot) || slot.Unit!=e || !slot.Owner)return false;
            var current=e.GetAttackTarget();
            if(current && !current.IsDead() && (current.position-e.position).sqrMagnitude<20*20)return false;
            dest=slot.Hold?slot.Point:slot.Owner.position;
            return (dest-e.position).sqrMagnitude>(slot.Hold?3*3:6*6);
        }
        public static void Killed(EntityAlive e){
            if(!e || e.Buffs==null)return;
            int leader=(int)e.GetCVar(Leader);Post slot;
            if(leader>0 && roster.TryGetValue(leader,out slot) && slot.Unit==e){
                roster.Remove(leader);ClearStatus(slot.Owner,true);
            }
        }
        public static void Tick(World w,float now){
            expired.Clear();
            foreach(var pair in roster){
                var s=pair.Value;var p=s.Owner;var e=s.Unit;
                if(e && e.IsDead()){ClearStatus(p,true);expired.Add(pair.Key);continue;}
                if(!e || e.IsMarkedForUnload() || !p || p.Buffs==null || p.IsDead() || w.GetEntity(pair.Key)!=p ||
                   !Team.IsAlly(p,Team.Side(e)) || (e.position-p.position).sqrMagnitude>110*110){
                    Record(s);Release(w,s);expired.Add(pair.Key);continue;
                }
                Guard.KeepWound(e,(int)p.GetCVar(Life),s.SettleUntil);
                if(now>=s.Sync || now<s.SettleUntil){s.Sync=now+4;Record(s);}
                if(now>=s.Home){
                    s.Home=now+2;
                    e.setHomeArea(WorldGrid.At(s.Hold?s.Point:p.position),s.Hold?5:16);
                }
            }
            foreach(int id in expired)roster.Remove(id);
            foreach(var p in w.Players.list){
                if(!p || p.IsDead() || p.Buffs==null || p.Progression==null || p.GetCVar(State)<=0 ||
                    p.GetCVar(Life)<=0 || roster.ContainsKey(p.entityId) || Team.Member(p)<0)continue;
                Vector3 last=Position(p);
                if((p.position-last).sqrMagnitude>72*72)continue;
                Place(w,p,last,false);
            }
        }
        public static void Clear(World w){
            foreach(var slot in roster.Values)Record(slot);
            roster.Clear();expired.Clear();
        }
    }
}
