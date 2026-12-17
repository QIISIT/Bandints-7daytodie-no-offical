using System;
using System.Collections.Generic;
using UnityEngine;

namespace RedMile {
    // Attacks use actual fighters. The raiders have to survive, clear the
    // garrison and reach the gate before a post can ever change hands.
    internal static class War {
        sealed class Attack {
            public Fort Post;
            public int Stage,Side;
            public float At,Ends,Occupy,Seen;
            public bool Started;
            public readonly List<EntityAlive> Units=new List<EntityAlive>();
        }
        static readonly Dictionary<int,Attack> attacks=new Dictionary<int,Attack>();
        static readonly List<int> expired=new List<int>();
        static float next;
        static bool enabled;
        static World scene;
        public static int Raids,Taken;
        public static void Clear(){scene=null;attacks.Clear();expired.Clear();next=0;}
        static void Prepare(World w){
            if(scene==w)return;
            Clear();scene=w;
            enabled=EntityClass.list[EntityClass.FromString("rmRunner")].Properties.GetInt("RMBaseWars")!=0;
        }
        static bool Standing(Fort f){
            if(f==null || !f.Active || f.Cleared)return false;
            foreach(var g in f.Guards)if(g.Live && !g.Live.IsDead() && !g.Live.IsMarkedForUnload())return true;
            return false;
        }
        static bool Warn(World w,Fort f,EntityPlayer p){
            if(!enabled || !Standing(f) || attacks.ContainsKey(f.Id) || attacks.Count>=3 || p==null || p.IsDead())return false;
            int stage=Math.Max(p.gameStage,p.PartyGameStage);
            var op=new Attack{Post=f,Side=1-f.Side,Stage=stage,At=Time.time+12f,Ends=Time.time+205f};
            attacks.Add(f.Id,op);f.NextAttack=w.GetWorldTime()+(ulong)(39000+Math.Abs((w.Seed%1571)*f.Id)%21000);
            BaseMoon.Nearby(w,f,"rmWar"," • "+Team.Title(op.Side));
            Outposts.Changed();return true;
        }
        static bool Spawn(World w,Attack op) {
            var f=op.Post;
            Vector3 edge=f.At(new Vector3i(0,0,-(f.Style+8))).ToVector3();
            Vector3 from;
            if(!w.GetRandomSpawnPositionMinMaxToPosition(edge,31,43,24,true,out from,-1,true,18,true))return false;
            string[] roles={"rmLookout","rmBreacher",f.Style==1?"rmRunner":"rmBruiser","rmRoadCaptain","rmMarksman","rmCashier"};
            int total=Mathf.Clamp(3+Training.Stage(op.Stage)/2+(f.Style==2?1:0),3,6);
            for(int i=0;i<total;i++){
                Vector3 pos=from;
                if(i>0 && !w.GetRandomSpawnPositionMinMaxToPosition(from,2,7,20,true,out pos,-1,true,12,true))continue;
                if(!w.IsPositionInBounds(pos) || w.IsPositionRadiated(pos) || w.IsWithinTraderArea(WorldGrid.At(pos)) ||
                    (f.Point.ToVector3()-pos).sqrMagnitude<21*21 || w.GetChunkFromWorldPos(Mathf.FloorToInt(pos.x),Mathf.FloorToInt(pos.z))==null)continue;
                var e=EntityFactory.CreateEntity(EntityClass.FromString(roles[i]),pos,Quaternion.LookRotation(edge-pos).eulerAngles) as EntityAlive;
                if(!e)continue;
                e.SetSpawnerSource(EnumSpawnerSource.StaticSpawner);
                w.SpawnEntityInWorld(e);Team.Assign(e,op.Side);
                Training.LearnStage(e,op.Stage);
                e.Buffs.SetCustomVar("rmRaidPost",f.Id,false);
                e.setHomeArea(WorldGrid.At(edge),26);
                e.SetInvestigatePosition(edge,260,true);
                op.Units.Add(e);
            }
            if(op.Units.Count==0)return false;
            ++Raids;op.Started=true;return true;
        }
        public static bool Destination(EntityAlive e,out Vector3 point){
            point=Vector3.zero;
            int id=(int)e.GetCVar("rmRaidPost");Attack op;
            if(id<1 || !attacks.TryGetValue(id,out op) || !op.Units.Contains(e))return false;
            if(!op.Post.Cleared && e.GetAttackTarget() && !e.GetAttackTarget().IsDead())return false;
            point=op.Post.At(new Vector3i(0,1,-(op.Post.Style+5))).ToVector3()+new Vector3(.5f,0,.5f);
            return (point-e.position).sqrMagnitude>3*3;
        }
        static bool Occupy(World w,Attack op,float now){
            var f=op.Post;
            if(!f.Cleared){op.Occupy=0;return false;}
            bool inside=false,perimeter=false;
            foreach(var u in op.Units){
                var delta=u.position-f.Point.ToVector3()-new Vector3(.5f,0,.5f);
                float offset=Math.Max(Math.Abs(delta.x),Math.Abs(delta.z));
                if(offset<f.Style+11 && delta.y> -4 && delta.y<11)perimeter=true;
                if(delta.y>.1f && delta.y<11 && offset<f.Style+7.8f)inside=true;
            }
            // They must get onto the deck, then hold the yard and its stairways.
            // A single step down the ramp does not reset a contested occupation.
            if(inside)op.Seen=now;
            if(!perimeter || now-op.Seen>10f){op.Occupy=0;return false;}
            if(op.Occupy==0){if(inside)op.Occupy=now+8;return false;}
            if(op.Occupy>now || !Outposts.Recognized(w,f) || !Outposts.Capture(w,f,op.Units,op.Stage,op.Side))return false;
            ++Taken;BaseMoon.Nearby(w,f,"rmCaptured");return true;
        }
        static void End(World w,Attack op){
            foreach(var e in op.Units){
                if(!e || e.IsDead() || e.IsMarkedForUnload() || e.GetCVar("rmGarrison")>0)continue;
                e.Buffs.RemoveCustomVar("rmRaidPost");
                if(!w.GetClosestPlayer(e.position,85,false))w.RemoveEntity(e.entityId,EnumRemoveEntityReason.Despawned);
                else e.setHomeArea(WorldGrid.At(e.position),15);
            }
        }
        public static string Command(World w,EntityPlayer p,string op){
            Prepare(w);
            if(op=="status")return "war="+enabled+"  raids="+Raids+"  active="+attacks.Count+"  captured="+Taken;
            if(op!="raid")return "redmile war [status|raid]";
            if(!p || p.IsDead() || p.Progression==null)return Localization.Get("rmNeedPlayer");
            if(!GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode) || !enabled)return "Base raids disabled";
            var f=Outposts.Nearest(p.position,97,true);
            if(!Warn(w,f,p))return "Approach an occupied base with no active raid (limit 3)";
            return "Post #"+f.Id+" • "+Team.Title(1-f.Side)+" • 12 s";
        }
        public static void Tick(World w,float now){
            if(next>now || !Outposts.CanRun || w.Players==null)return;
            Prepare(w);next=now+.78f;
            if(!enabled || !GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode))return;
            expired.Clear();
            foreach(var entry in attacks){
                var op=entry.Value;var f=op.Post;
                bool done=!f.Active || f.Side==op.Side || now>=op.Ends || !Outposts.Recognized(w,f);
                if(!done && !op.Started && op.At<=now)done=!Standing(f) || !Spawn(w,op);
                if(!done && op.Started){
                    op.Units.RemoveAll(e=>!e || e.IsDead() || e.IsMarkedForUnload());
                    if(op.Units.Count==0){done=true;if(!f.Cleared)BaseMoon.Nearby(w,f,"rmDefense");}
                    else if(Occupy(w,op,now))done=true;
                }
                if(done){End(w,op);expired.Add(entry.Key);}
            }
            foreach(int id in expired)attacks.Remove(id);
            // No additional automatic raiders while the blood moon is in progress.
            if(BaseMoon.Active(w) || w.Players.list.Count==0)return;
            ulong t=w.GetWorldTime();
            foreach(var f in Outposts.List()){
                if(!Standing(f) || f.NextAttack>t || attacks.ContainsKey(f.Id))continue;
                var p=w.GetClosestPlayer(f.Point.ToVector3(),85,false);
                if(!p || p.Progression==null || p.IsSafeZoneActive() || p.IsSpectator || p.IsIgnoredByAI())continue;
                if(f.NextAttack==0){
                    f.NextAttack=t+(ulong)(2600+Math.Abs((w.Seed%823)*f.Id)%4200);
                    Outposts.Changed();continue;
                }
                if(Math.Max(p.gameStage,p.PartyGameStage)>=12)Warn(w,f,p);
            }
        }
    }
}
