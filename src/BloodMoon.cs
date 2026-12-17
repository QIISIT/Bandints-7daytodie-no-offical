using System;
using System.Collections.Generic;
using UnityEngine;

namespace RedMile {
    // A separate engine spawner per post. No fake player, no edits to the
    // director's player parties, calendar, stage tables or zombie groups.
    internal static class BaseMoon {
        sealed class Front {
            public Fort Fort;
            public AIDirectorGameStagePartySpawner Wave;
            public readonly List<EntityEnemy> Attackers=new List<EntityEnemy>();
            public int Last=-1;
            public float Next,Order;
            public bool Fallen;
            public void Snapshot(){
                Fort.WaveGroup=Wave.groupIndex;
                Fort.WaveCount=Wave.spawnCount;
                Fort.WaveDone=Wave.IsDone || Fallen;
                Fort.WaveEnd=Wave.nextStageTime;
                Outposts.Changed();
            }
        }
        static readonly Dictionary<int,Front> fronts=new Dictionary<int,Front>();
        static readonly List<int> closed=new List<int>();
        static World scene;
        static float next,previous;
        static ulong night;
        static bool enabled;
        static int cap,limit;
        public static int Sent,Lost,Simulated;
        public static bool Active(World world) {
            var ai=world?.GetAIDirector();
            return ai!=null && ai.BloodMoonComponent!=null && ai.BloodMoonComponent.BloodMoonActive;
        }
        static EntityAlive Defender(Fort f,Vector3 pos){
            float best=float.MaxValue;
            EntityAlive target=null;
            foreach(var g in f.Guards){
                var u=g.Live;
                if(!u || u.IsDead() || u.IsMarkedForUnload() || (f.Losses&(1<<g.Index))!=0)continue;
                float d=(pos-u.position).sqrMagnitude;
                if(d<best){best=d;target=u;}
            }
            return target;
        }
        internal static void Nearby(World w,Fort f,string key,string extra=""){
            string text=Team.Title(f.Side)+" • "+Localization.Get(key)+extra;
            foreach(var p in w.Players.list)if(p && !p.IsDead() && (p.position-f.Point.ToVector3()).sqrMagnitude<128*128)
                Team.Tell(p,text);
        }
        static int Standing(Fort f){
            int n=0;foreach(var g in f.Guards)if((f.Losses & (1<<g.Index))==0)n++;return n;
        }
        static void Open(World w,Fort f,EntityPlayer p){
            int stage=Mathf.Clamp(Math.Max(p.gameStage,p.PartyGameStage),1,100000);
            if(f.Moon==night && f.WaveDone)return;
            bool resume=f.Moon==night && f.WaveStage>0;
            if(!resume){
                f.Moon=night;f.WaveStage=stage;f.WaveCount=f.WaveGroup=f.WaveTotal=0;
                f.WaveDone=f.Simulated=false;f.WaveEnd=0;
            }
            var wave=new AIDirectorGameStagePartySpawner(w,"BloodMoonHorde");
            wave.SetPartyLevel(f.WaveStage);
            if(wave.stage==null || f.WaveGroup>=wave.stage.Count){f.WaveDone=true;Outposts.Changed();return;}
            if(resume){
                wave.groupIndex=f.WaveGroup;wave.SetupGroup();
                wave.spawnCount=Math.Min(wave.numToSpawn,f.WaveCount);
                wave.nextStageTime=f.WaveEnd;
            }
            var front=new Front{Fort=f,Wave=wave,Next=Time.time+1.3f};
            fronts.Add(f.Id,front);front.Snapshot();
            Log.Out("[RedMile] horde post="+f.Id+" GS="+f.WaveStage+" group="+wave.spawnGroupName+
                " count="+wave.spawnCount+" max="+Math.Min(cap,wave.maxAlive)+" resume="+resume);
            Nearby(w,f,"rmMoonNight");
        }
        static void Focus(EntityEnemy z,EntityAlive guard){
            if(!z || !guard || guard.IsDead())return;
            z.SetRevengeTarget(guard);z.SetAttackTarget(guard,180);
            z.SetInvestigatePosition(guard.position,200,true);
        }
        static bool Send(World w,Front front){
            var f=front.Fort;
            var wave=front.Wave;
            if(string.IsNullOrEmpty(wave.spawnGroupName))return false;
            Vector3 pos;
            if(!w.GetRandomSpawnPositionMinMaxToPosition(f.Point.ToVector3(),30,48,18,true,out pos,-1,true,14,true)
                || !w.IsPositionInBounds(pos) || w.IsPositionRadiated(pos) || w.GetChunkFromWorldPos(Mathf.FloorToInt(pos.x),Mathf.FloorToInt(pos.z))==null ||
                w.IsWithinTraderArea(WorldGrid.At(pos)))return false;
            foreach(var player in w.Players.list)if(player && (player.position-pos).sqrMagnitude<18*18)return false;
            var guard=Defender(f,pos);
            if(!guard)return false;
            int kind=EntityGroups.GetRandomFromGroup(wave.spawnGroupName,ref front.Last);
            if(kind<=0)return false;
            var e=EntityFactory.CreateEntity(kind,pos,Vector3.zero);
            var z=e as EntityEnemy;
            if(!z){if(e)UnityEngine.Object.Destroy(e.gameObject);return false;}
            z.SetSpawnerSource(EnumSpawnerSource.Dynamic);
            z.IsBloodMoon=true;z.IsHordeZombie=true;
            w.SpawnEntityInWorld(z);
            z.Buffs.SetCustomVar("rmSiege",f.Id,false);
            Focus(z,guard);front.Attackers.Add(z);wave.IncSpawnCount();++Sent;++f.WaveTotal;
            front.Snapshot();return true;
        }
        // Once the last guard falls, stop spawning and let the survivors of the
        // breach hunt a nearby player. Never use a spectator or an invulnerable
        // newcomer to keep a front alive. Vanilla party membership stays intact.
        static void Breach(World w,Front front){
            foreach(var z in front.Attackers){
                if(!z || z.IsDead() || z.IsMarkedForUnload())continue;
                EntityPlayer closest=null;
                float range=72f*72f;
                foreach(var p in w.Players.list){
                    if(!p || p.IsDead() || p.IsSpectator || p.IsIgnoredByAI() || p.IsSafeZoneActive())continue;
                    float d=(z.position-p.position).sqrMagnitude;
                    if(d>=range)continue;
                    range=d;closest=p;
                }
                if(closest)Focus(z,closest);
                else{z.SetRevengeTarget(null);z.SetAttackTarget(null,0);}
            }
        }
        static void Retire(World w,Front front,bool dawn){
            foreach(var z in front.Attackers){
                if(!z || z.IsDead() || z.IsMarkedForUnload() || w.GetEntity(z.entityId)!=z)continue;
                // Leave visible survivors as ordinary enemies at dawn. Far-away
                // spawns have no reason to pin an unloaded chunk.
                if(dawn && w.GetClosestPlayer(z.position,75f,false)){
                    z.IsHordeZombie=false;z.IsBloodMoon=false;
                    z.Buffs.RemoveCustomVar("rmSiege");
                }else w.RemoveEntity(z.entityId,EnumRemoveEntityReason.Despawned);
            }
            front.Attackers.Clear();front.Snapshot();
        }
        static void ResolveDistant(World w,Fort f,ulong cycle,int stage){
            if(f.Moon==cycle || f.Cleared || f.Active || f.Guards.Count==0 || f.Fresh || f.Quiet>0)return;
            var table=GameStageDefinition.GetGameStage("BloodMoonHorde");
            if(table==null)return;
            var row=table.GetStage(stage);
            if(row==null || row.Count==0)return;
            // No world edits or invisible NPCs. After a previously visited post
            // spends the ENTIRE night unloaded, approximate attrition using the
            // first wave and its actual defenders. The last guard never dies offscreen.
            int pressure=Math.Min((int)row.GetSpawnGroup(0).maxAlive,cap);
            int alive=Standing(f);
            var rng=new System.Random(unchecked((int)cycle*1979+w.Seed+f.Id*2347));
            foreach(var g in f.Guards){
                if((f.Losses&(1<<g.Index))!=0 || g.Health<=0)continue;
                int hurt=Math.Max(0,pressure*3+Training.Stage(stage)*8-g.Tier*4-alive*2);
                int damage=hurt==0?0:rng.Next(hurt/2,hurt+1);
                if(damage>=g.Health && alive>1){f.Losses|=1<<g.Index;alive--;}
                else g.Health=Math.Max(1,g.Health-damage);
            }
            f.Moon=cycle;f.WaveStage=stage;f.WaveDone=f.Simulated=true;
            f.WaveCount=f.WaveGroup=f.WaveTotal=0;f.WaveEnd=0;
            ++Simulated;Outposts.Changed();
        }
        static void Finish(World w,bool dawn){
            foreach(var v in fronts.Values){
                Retire(w,v,dawn);
                if(dawn && !v.Fort.Cleared)Nearby(w,v.Fort,"rmMoonDawn"," "+Standing(v.Fort));
            }
            fronts.Clear();
            if(dawn && night>0 && w.Players!=null && w.Players.list.Count>0){
                foreach(var f in Outposts.List()){
                    var near=w.GetClosestPlayer(f.Point.ToVector3(),60000f,false);
                    if(near && near.Progression!=null)ResolveDistant(w,f,night,Math.Max(1,Math.Max(near.gameStage,near.PartyGameStage)));
                }
                Outposts.Save();
            }
            night=0;
        }
        // The vanilla director can add another zombie between our checks.
        // Yield capacity by recalling only our own most distant attackers.
        static int YieldPlaces(World w,int excess){
            int removed=0;
            while(removed<excess){
                Front owner=null;EntityEnemy unit=null;float far=-1;
                foreach(var front in fronts.Values)foreach(var candidate in front.Attackers){
                    if(!candidate || candidate.IsDead() || candidate.IsMarkedForUnload() || w.GetEntity(candidate.entityId)!=candidate)continue;
                    float nearest=(candidate.position-front.Fort.Point.ToVector3()).sqrMagnitude;
                    foreach(var p in w.Players.list)if(p && !p.IsDead())nearest=Math.Min(nearest,(p.position-candidate.position).sqrMagnitude);
                    if(nearest<=far)continue;
                    far=nearest;owner=front;unit=candidate;
                }
                if(!unit)break;
                owner.Attackers.Remove(unit);
                w.RemoveEntity(unit.entityId,EnumRemoveEntityReason.Despawned);
                removed++;
            }
            return removed;
        }
        static void Configure(World w){
            var opts=EntityClass.list[EntityClass.FromString("rmRunner")].Properties;
            var count=GamePrefs.GetInt(EnumGamePrefs.BloodMoonEnemyCount);
            int conf=opts.GetInt("RMMoonMax");
            cap=Mathf.Clamp(conf>0?Math.Min(count,conf):count,0,128);
            limit=Math.Max(0,GamePrefs.GetInt(EnumGamePrefs.MaxSpawnedZombies));
            enabled=cap>0 && limit>0 && opts.GetInt("RMBaseMoon")!=0 && GamePrefs.GetInt(EnumGamePrefs.BloodMoonFrequency)>0;
            scene=w;
        }
        public static void Clear(){fronts.Clear();closed.Clear();next=previous=0;scene=null;night=0;enabled=false;}
        public static string Status(World w){
            int active=0;foreach(var x in fronts.Values)active+=x.Attackers.Count;
            return "moon="+Active(w)+"  posts="+fronts.Count+"  active="+active+"  spawned="+Sent+
                "  fallen="+Lost+"  distant="+Simulated+"  cap/post="+cap+"  max-world="+limit;
        }
        public static void Tick(World w,float now){
            if(now<next)return;
            next=now+.45f;
            if(!Outposts.CanRun || w.Players==null)return;
            if(scene!=w)Configure(w);
            if(!enabled)return;
            bool live=GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode) && Active(w);
            ulong cycle=(w.GetWorldTime()+12000UL)/24000UL;
            if(night!=0 && (!live || cycle!=night))Finish(w,true);
            if(!live || w.Players.list.Count==0)return;
            night=cycle;
            int zombies=0,mine=0;
            foreach(var ent in w.Entities.list){
                var z=ent as EntityEnemy;
                if(!z || z.IsDead() || z.IsMarkedForUnload() || Team.Soldier(z))continue;
                if(z is EntityZombie || z.IsHordeZombie || z.IsBloodMoon)zombies++;
                if(z.Buffs!=null && z.GetCVar("rmSiege")>0)mine++;
            }
            // Keep room for at least one vanilla party even before its first spawn.
            int reserve=Math.Min(limit,GamePrefs.GetInt(EnumGamePrefs.BloodMoonEnemyCount)*w.Players.list.Count);
            int spill=Math.Max(zombies-limit,mine+reserve-limit);
            if(spill>0 && mine>0){
                int recall=YieldPlaces(w,Math.Min(mine,spill));
                zombies-=recall;mine-=recall;
            }
            int margin=Mathf.Clamp(limit-reserve-1,0,Math.Min(3,w.Players.list.Count+1));
            int free=Math.Min(limit-zombies-margin,limit-reserve-mine);
            foreach(var f in Outposts.List()){
                if(!f.Active || f.Cleared || fronts.ContainsKey(f.Id) || !Defender(f,f.Point.ToVector3()))continue;
                var p=w.GetClosestPlayer(f.Point.ToVector3(),116f,false);
                if(p && p.Progression!=null && !p.IsSpectator)Open(w,f,p);
            }
            double dt=previous>0?Mathf.Clamp(now-previous,.01f,1.5f):.5f;previous=now;
            closed.Clear();
            foreach(var entry in fronts){
                var front=entry.Value;var f=front.Fort;var wave=front.Wave;
                if(!f.Active){Retire(w,front,false);closed.Add(f.Id);continue;}
                front.Attackers.RemoveAll(z=>!z || z.IsDead() || z.IsMarkedForUnload());
                if(f.Cleared && !front.Fallen){
                    ++Lost;front.Fallen=true;front.Snapshot();Breach(w,front);Nearby(w,f,"rmAfterFall");
                }
                if(!front.Fallen && now>=front.Order){
                    front.Order=now+1.35f;
                    foreach(var z in front.Attackers){
                        var target=Defender(f,z.position);
                        if(!target)continue;
                        if(z.GetAttackTarget()!=target || z.GetRevengeTarget()!=target)Focus(z,target);
                    }
                }
                if(front.Fallen || wave.IsDone)continue;
                int group=wave.groupIndex;
                wave.Tick(dt);
                if(group!=wave.groupIndex || wave.IsDone)front.Snapshot();
                if(free<1 || now<front.Next || !wave.canSpawn || wave.IsDone || front.Attackers.Count>=Math.Min(cap,wave.maxAlive))continue;
                front.Next=now+.85f;
                if(Send(w,front))--free;
            }
            foreach(int id in closed)fronts.Remove(id);
        }
    }
}
