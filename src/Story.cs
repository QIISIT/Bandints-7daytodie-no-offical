using System;
using System.Collections.Generic;
using UnityEngine;

namespace RedMile {
    // Only the host chooses a real post and checks the rescue. Persistent CVars
    // travel with the character. Entity ids are used only for short-lived timers.
    internal static partial class Story {
        const string Read="rmRadaRead", Stage="rmRadaStage", Post="rmRadaPost", Kind="rmRadaKind";
        const string X="rmRadaX", Y="rmRadaY", Z="rmRadaZ", Hold="rmRadaHold", Mode="rmRadaMode", Side="rmRadaSide";
        const string Letter="rmRadaLetter", Paid="rmRadaPaid";
        const int Search=1, Released=2, Safe=3;
        const float Reach=2, Seconds=5, Escape=45;
        // Ground floor, one step away from each existing ham radio.
        static readonly Vector3i[] radio={new Vector3i(-4,1,5),new Vector3i(-5,1,5),new Vector3i(-2,1,5)};
        static readonly Vector3i[] adjacent={new Vector3i(1,0,0),new Vector3i(-1,0,0),new Vector3i(0,0,-1)};
        sealed class Listener {
            public EntityPlayer Player;
            public Fort Target;
            public float Next,Last,Started=-1;
        }
        sealed class Room {
            public EntityAlive Actor;
            public Vector3i At;
            public float Retry,Until;
        }
        static readonly Dictionary<int,Listener> listeners=new Dictionary<int,Listener>();
        static readonly Dictionary<Fort,Room> rooms=new Dictionary<Fort,Room>();
        static readonly Dictionary<Fort,float> unavailable=new Dictionary<Fort,float>();
        static readonly List<int> offline=new List<int>();
        static readonly List<Fort> vacant=new List<Fort>();
        static float next;
        static int Get(EntityPlayer p,string name){return (int)p.GetCVar(name);}
        static void Set(EntityPlayer p,string key,int value){
            if(Get(p,key)!=value)p.Buffs.SetCustomVar(key,value,true,CVarOperation.set,true);
        }
        static Vector3 Centre(Vector3i pos){return pos.ToVector3()+new Vector3(.5f,.08f,.5f);}
        static Vector3 Destination(EntityPlayer p){return Centre(new Vector3i(Get(p,X),Get(p,Y),Get(p,Z)));}
        static float Range(Vector3 a,Vector3 b){float x=a.x-b.x,z=a.z-b.z;return x*x+z*z;}
        static bool Available(EntityPlayer p){
            return p && p.Buffs!=null && p.IsSpawned() && !p.IsDead() && !p.IsMarkedForUnload() && !p.IsSpectator;
        }
        public static void Tick(World w,float now){
            if(now<next || w.Players==null)return;
            next=now+.35f;
            if(!w.IsRemote())Host(w,now);
            if(!GameManager.IsDedicatedServer && w.Players.list.Count>0)Receive(w.GetPrimaryPlayer(),now);
        }
        public static void Clear(World w){
            // Actors are transient and excluded from world saves.
            next=0;listeners.Clear();rooms.Clear();departures.Clear();unavailable.Clear();offline.Clear();vacant.Clear();
            ResetReceiver();
        }
        static void Host(World w,float now){
            Departures(w,now);
            foreach(var p in w.Players.list){
                if(!Available(p) || Get(p,Read)==0 || Get(p,Stage)>=Safe)continue;
                Listener l;
                if(!listeners.TryGetValue(p.entityId,out l) || l.Player!=p)
                    listeners[p.entityId]=l=new Listener{Player=p};
                if(now-l.Last>1.25f)l.Started=-1;
                l.Last=now;
                Trace(w,p,l,now);
            }
            offline.Clear();
            foreach(var kv in listeners)if(kv.Value.Last!=now)offline.Add(kv.Key);
            foreach(int id in offline)listeners.Remove(id);
            vacant.Clear();
            foreach(var kv in rooms)if(now>=kv.Value.Until){
                var actor=kv.Value.Actor;
                if(actor && !actor.IsMarkedForUnload() && w.GetEntity(actor.entityId)==actor)
                    w.RemoveEntity(actor.entityId,EnumRemoveEntityReason.Despawned);
                vacant.Add(kv.Key);
            }
            foreach(var f in vacant)rooms.Remove(f);
        }
        static Fort Choose(EntityPlayer p,float now){
            int saved=Get(p,Post),rank=int.MaxValue;
            float nearest=float.MaxValue;
            Fort choice=null;
            foreach(var f in Outposts.List()){
                float retry;
                if(unavailable.TryGetValue(f,out retry)&&now<retry)continue;
                if(f.Id==saved)return f;
                int r=(f.Cleared?4:0)+(Team.IsAlly(p,f.Side)?2:0)+(f.Style==2?0:1);
                float distance=Range(p.position,f.Point.ToVector3());
                if(r>rank || (r==rank && distance>=nearest))continue;
                rank=r;nearest=distance;choice=f;
            }
            return choice;
        }
        static void Point(EntityPlayer p,Vector3i at){
            Set(p,X,at.x);Set(p,Y,at.y);Set(p,Z,at.z);
        }
        static void ResetHold(EntityPlayer p,Listener listener){
            listener.Started=-1;
            Set(p,Hold,0);
        }
        static void Trace(World w,EntityPlayer p,Listener l,float now){
            if(Get(p,Stage)==Released){
                if(Get(p,Y)>0 && Range(p.position,Destination(p))>=Escape*Escape)
                    Set(p,Stage,Safe);
                return;
            }
            if(l.Target==null){
                if(now<l.Next)return;
                l.Next=now+3f;
                ResetHold(p,l);Set(p,Mode,0);
                bool enabled=GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode) && Outposts.CanRun;
                l.Target=enabled?Choose(p,now):null;
                if(l.Target!=null){
                    Point(p,l.Target.At(radio[l.Target.Style]));
                    Set(p,Kind,l.Target.Style);Set(p,Side,l.Target.Side+1);Set(p,Post,l.Target.Id);
                }else Set(p,Post,enabled?0:-1);
                Set(p,Stage,Search);
                if(l.Target==null)return;
            }
            var f=l.Target;
            if(Range(p.position,f.Point.ToVector3())>65*65 ||
                !FortPlan.Loaded(w,f.Point.x,f.Point.z,10)){
                ResetHold(p,l);Set(p,Mode,0);return;
            }
            if(!Outposts.Recognized(w,f) || FortPlan.Protected(w,f.Point.x,f.Point.z,7+f.Style,f.Side)){
                // A demolished or claimed fort is not a spawn point. Let the
                // next scan select another real site without touching its blocks.
                unavailable[f]=now+120f;l.Target=null;l.Next=now;
                ResetHold(p,l);Set(p,Mode,0);Set(p,Post,0);return;
            }
            var room=Visit(w,f,now);
            Set(p,Side,f.Side+1);
            Point(p,room.At);
            Set(p,Mode,!room.Actor?3:f.Cleared?2:Team.IsAlly(p,f.Side)?4:1);
            var pos=Centre(room.At);
            if(p.AttachedToEntity || (p.position-pos).sqrMagnitude>Reach*Reach ||
                Math.Abs(p.position.y-pos.y)>1.1f || (room.Actor && !Sight(w,p.position,pos))){
                ResetHold(p,l);return;
            }
            if(room.Actor)room.Actor.SetLookPosition(p.position+Vector3.up);
            if(!f.Cleared || !room.Actor){
                if(!p.Crouching){ResetHold(p,l);return;}
                if(l.Started<0)l.Started=now;
                float left=Seconds-(now-l.Started);
                if(left>0){Set(p,Hold,Mathf.CeilToInt(left));return;}
            }
            ResetHold(p,l);
            Set(p,Stage,Released);
            if(room.Actor)Withdraw(w,f,room,now);
        }
        static void Pose(EntityAlive actor,bool captive){
            actor.CrouchingLocked=captive;
            actor.Crouching=captive;
            var controller=actor.emodel==null?null:actor.emodel.avatarController;
            if(controller!=null)controller.SetCrouching(captive);
        }
        static bool Sight(World w,Vector3 from,Vector3 to){
            // Server-side block check, independent of graphical colliders.
            for(int k=1;k<8;k++){
                var b=w.GetBlock(WorldGrid.At(Vector3.Lerp(from,to,k/8f)+Vector3.up*1.15f));
                if(!b.isair && b.Block.IsCollideSight)return false;
            }
            return true;
        }
        static bool Space(World w,Vector3i at){
            if(!w.IsAir(at.x,at.y,at.z)||!w.IsAir(at.x,at.y+1,at.z))return false;
            var floor=w.GetBlock(at.x,at.y-1,at.z);
            if(floor.isair)return false;
            string name=floor.Block.GetBlockName();
            return name=="rmBraced" || name=="rmWalk" || name=="rmDeck" || name=="rmBeam";
        }
        static Room Visit(World w,Fort f,float now){
            Room room;
            if(!rooms.TryGetValue(f,out room))rooms.Add(f,room=new Room{At=f.At(radio[f.Style])});
            room.Until=now+4;
            var old=room.Actor;
            if(old && !old.IsDead() && !old.IsMarkedForUnload() && w.GetEntity(old.entityId)==old){
                if((old.position-Centre(room.At)).sqrMagnitude<2.25f && Space(w,room.At))return room;
                w.RemoveEntity(old.entityId,EnumRemoveEntityReason.Despawned);
            }
            room.Actor=null;
            if(now<room.Retry)return room;
            foreach(var exit in departures)if(exit.Site==f)return room;
            room.Retry=now+6;
            room.At=f.At(radio[f.Style]);
            if(!Space(w,room.At))foreach(var offset in adjacent){
                var spot=f.At(radio[f.Style]+offset);
                if(Space(w,spot)){room.At=spot;break;}
            }
            if(!Space(w,room.At))return room;
            try{
                var pos=Centre(room.At);
                var e=EntityFactory.CreateEntity(EntityClass.FromString("rmRada"),pos,new Vector3(0,180-f.Yaw*90,0)) as EntityRedMileOperator;
                if(!e)return room;
                e.SetSpawnerSource(EnumSpawnerSource.StaticSpawner);
                w.SpawnEntityInWorld(e);
                room.Actor=e;Pose(e,true);
            }catch(Exception ex){
                room.Retry=now+60;
                Log.Warning("[RedMile] Radio fallback at post "+f.Id+" "+ex.Message);
            }
            return room;
        }
    }
}
