using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace RedMile {
    internal static class Outposts {
        sealed class Surveyor {
            public Vector3 Origin;
            public float Next;
            public int Remaining,Model;
            public bool Request;
        }
        static readonly Dictionary<int,Surveyor> travel=new Dictionary<int,Surveyor>();
        static readonly List<Fort> posts=new List<Fort>();
        static readonly FortPlan[] plans=new FortPlan[3];
        static World current;
        static string file;
        static System.Random rng;
        static int radius,delay,level,seed,serial,mode;
        static float check,saveAt,ready;
        static bool dirty,disabled,enabled;
        public static int Built,Joined,Lost,Returned,Signals;
        public static IEnumerable<Fort> List(){return posts;}
        public static void Clear(){
            if(dirty && !disabled && file!=null) {
                try{Save();}catch(Exception e){Log.Warning("[RedMile] Could not save outposts: "+e.Message);}
            }
            current=null;file=null;dirty=disabled=enabled=false;
            posts.Clear();travel.Clear();serial=0;
            Array.Clear(plans,0,plans.Length);
        }
        public static void Save(){
            if(file==null || disabled)return;
            FortSave.Store(file,posts,seed);dirty=false;saveAt=Time.time+15;
        }
        internal static void Prepare(World w){
            if(w==current)return;
            Clear();current=w;disabled=true;
            var options=EntityClass.list[EntityClass.FromString("rmRunner")].Properties;
            radius=Mathf.Clamp(options.GetInt("RMFortSpacing"),240,2200);
            delay=Mathf.Clamp(options.GetInt("RMFortDays"),1,60);
            level=Mathf.Clamp(options.GetInt("RMFortLevel"),1,90);
            mode=options.GetInt("RMForts");
            enabled=mode!=0;
            if(!enabled)return;
            for(int i=0;i<3;i++)plans[i]=new FortPlan(i);
            file=FortSave.Location();seed=w.Seed;
            posts.AddRange(FortSave.Load(file,plans,seed));
            foreach(var f in posts)serial=Math.Max(serial,f.Id);
            rng=new System.Random(unchecked(seed*37+serial*221+173));
            check=0;saveAt=Time.time+15;ready=Time.time+3.5f;disabled=false;
            Log.Out("[RedMile] posts restored="+posts.Count+" spacing="+radius+" restDays="+delay);
        }
        static int Stage(EntityPlayer p){return Math.Max(p.gameStage,p.PartyGameStage);}
        static float Range(Vector3 a,Vector3i b){float x=a.x-b.x,z=a.z-b.z;return x*x+z*z;}
        static bool Valid(EntityPlayer p){return p && !p.IsDead() && !p.IsSpectator && !p.IsIgnoredByAI() && p.Buffs!=null && p.Progression!=null;}
        static Fort Nearest(Vector3 pos,int max,bool live){
            float best=max*max;Fort near=null;
            foreach(var f in posts){
                if(live && f.Cleared)continue;
                float d=Range(pos,f.Point);if(d>=best)continue;
                near=f;best=d;
            }
            return near;
        }
        static string Caption(Fort f){return Localization.Get("rmPost"+f.Style);}
        static void Send(EntityPlayer p,string message){
            if(p is EntityPlayerLocal || p.isEntityRemote)GameManager.ShowTooltipMP(p,message);
        }
        static void Report(EntityPlayer p,Fort f){
            if(f==null){Send(p,Localization.Get("rmScanEmpty"));return;}
            ++Signals;
            string dir=Math.Abs(f.Point.x)+(f.Point.x<0?" W":" E")+"   "+Math.Abs(f.Point.z)+(f.Point.z<0?" S":" N");
            Send(p,Caption(f)+"   •   "+dir+"   •   "+Mathf.RoundToInt(Mathf.Sqrt(Range(p.position,f.Point)))+" m");
            Log.Out("[RedMile] radio post "+f.Id+" at "+f.Point);
        }
        static bool Recognized(World w,Fort f){
            // The original pennant must still stand. Destroying it rules out new guards.
            int z=f.Point.z-plans[f.Style].Radius;
            var v=w.GetBlock(f.Point.x,f.Point.y+4,z);
            return !v.isair && (v.Block.GetBlockName()=="rmGate"+f.Style || v.Block.GetBlockName()=="rmAnchor");
        }
        internal static bool Found(World w,EntityPlayer player,int model,int tries) {
            if(disabled || !enabled || model<0 || model>2 || posts.Count>=196 || player==null || w!=current || w.IsRemote() || !GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode))return false;
            var plan=plans[model];Vector3 origin=player.position;
            int stage=Stage(player);
            for(int i=0;i<tries;i++){
                double a=rng.NextDouble()*2*Math.PI;
                int dist=rng.Next(50,82);
                int x=Mathf.RoundToInt(origin.x+dist*(float)Math.Cos(a)),z=Mathf.RoundToInt(origin.z+dist*(float)Math.Sin(a)),deck;
                if(Nearest(new Vector3(x,0,z),radius,false)!=null)continue;
                if(plan.Survey(w,x,z,out deck)!=0)continue;
                var pos=new Vector3i(x,deck,z);
                if(!plan.Place(w,pos))continue;
                var f=new Fort{Id=++serial,Style=model,Point=pos,Delay=Time.time+2.1f};
                f.Start(plan,stage);
                posts.Add(f);dirty=true;Built++;Save();
                return true;
            }
            return false;
        }
        static void Explore(World w,EntityPlayer p,float t){
            bool signal=p.Buffs.HasBuff("rmScan");
            if(signal)p.Buffs.RemoveBuff("rmScan");
            if(!enabled || disabled){if(signal)Send(p,Localization.Get("rmScanOff"));return;}
            Surveyor s;
            if(!travel.TryGetValue(p.entityId,out s))travel[p.entityId]=s=new Surveyor();
            if(signal){
                var near=Nearest(p.position,1450,true);
                if(near!=null){Report(p,near);return;}
                s.Request=true;s.Remaining=18;s.Origin=p.position;s.Model=Model(p);
            }
            if(p.IsSafeZoneActive() || p.AttachedToEntity || w.IsWithinTraderArea(new Vector3i(p.position))){
                if(s.Request){s.Request=false;s.Remaining=0;Report(p,null);}return;
            }
            if(s.Remaining==0){
                if(mode!=1 || p.Progression.GetLevel()<level || t<s.Next || (s.Next>0 && (p.position-s.Origin).sqrMagnitude<90*90))return;
                s.Next=t+14;s.Origin=p.position;
                if(Nearest(p.position,radius-82,false)!=null)return;
                s.Remaining=9;s.Model=Model(p);
            }
            if((p.position-s.Origin).sqrMagnitude>108*108){
                s.Remaining=0;if(s.Request)Report(p,null);s.Request=false;return;
            }
            --s.Remaining;
            if(s.Remaining==4 && s.Model!=0)s.Model=0;
            if(Found(w,p,s.Model,s.Request?33:13) || s.Remaining==0){
                s.Remaining=0;s.Next=t+16;
                if(s.Request)Report(p,Nearest(p.position,1450,true));
                s.Request=false;
            }
        }
        static int Model(EntityPlayer player){
            int stage=Stage(player);int draw=rng.Next(100);
            return stage<12?0:stage<35?(draw<53?0:1):stage<80?(draw<25?0:draw<75?1:2):(draw<19?0:draw<49?1:2);
        }
        static bool Member(EntityAlive e,Fort f,Guard g){
            return e && !e.IsDead() && !e.IsMarkedForUnload() && e.Buffs!=null && e.EntityClass!=null &&
                e.EntityClass.entityClassName==plans[f.Style].Guards[g.Index].Role && (int)e.GetCVar("rmGarrison")==f.Id && (int)e.GetCVar("rmWatch")==g.Index+1;
        }
        static EntityAlive FindMember(World w,Fort f,Guard g){
            if(Member(g.Live,f,g))return g.Live;
            var last=g.LastId>0?w.GetEntity(g.LastId) as EntityAlive:null;
            if(Member(last,f,g))return last;
            if(g.LastId>0)foreach(var e in w.Entities.list){
                var guard=e as EntityAlive;if(Member(guard,f,g))return guard;
            }
            return null;
        }
        static EntityPlayer Local(World w,Fort f,int range){
            float best=range*range;EntityPlayer nearest=null;
            foreach(var p in w.Players.list){
                if(!Valid(p)||p.IsSafeZoneActive())continue;
                float d=Range(p.position,f.Point);
                if(d<best){nearest=p;best=d;}
            }
            return nearest;
        }
        static void Release(World w,Fort f) {
            foreach(var g in f.Guards){
                var living=FindMember(w,f,g);
                if(!living)continue;
                if(g.Read(living))dirty=true;
                w.RemoveEntity(living.entityId,EnumRemoveEntityReason.Despawned);
                g.Live=null;g.MissingSince=-1;
            }
            f.Active=false;
        }
        static void Spawn(World w,Fort f,Guard g,EntityPlayer nearest){
            var watch=plans[f.Style].Guards[g.Index];
            var at=watch.P+f.Point;
            if(!w.GetBlock(at).isair || !w.IsAir(at.x,at.y+1,at.z) || w.IsAir(at.x,at.y-1,at.z))return;
            Vector3 pos=at.ToVector3()+new Vector3(.5f,.083f,.5f);
            foreach(var p in w.Players.list)if(p && (p.position-pos).sqrMagnitude<19*19)return;
            var e=EntityFactory.CreateEntity(EntityClass.FromString(watch.Role),pos,new Vector3(0,180,0)) as EntityAlive;
            if(!e)return;
            e.SetSpawnerSource(EnumSpawnerSource.StaticSpawner);
            w.SpawnEntityInWorld(e);
            g.Receive(e,f.Id,Stage(nearest));
            e.setHomeArea(at,watch.Role=="rmSentry"?4:21);
            Joined++;dirty=true;
        }
        internal static void Visit(World w,Fort f,float now) {
            if(f.Delay>now)return;
            EntityPlayer p=Local(w,f,f.Active?118:91);
            if(!p || !FortPlan.Loaded(w,f.Point.x,f.Point.z,plans[f.Style].Radius+1)){
                if(f.Active && Local(w,f,119)==null)Release(w,f);
                return;
            }
            if(FortPlan.Protected(w,f.Point.x,f.Point.z,plans[f.Style].Radius)){
                if(f.Active)Release(w,f);
                f.Delay=now+7;return;
            }
            if(!Recognized(w,f))return;
            if(f.Cleared) {
                if(w.GetWorldTime()<f.Quiet || Range(p.position,f.Point)<35*35)return;
                f.Start(plans[f.Style],Stage(p));Returned++;dirty=true;
            }
            f.Active=true;
            foreach(var g in f.Guards){
                if((f.Losses&(1<<g.Index))!=0)continue;
                var e=FindMember(w,f,g);
                if(e){
                    g.Live=e;g.MissingSince=-1;
                    if(g.Read(e))dirty=true;
                    continue;
                }
                if(g.MissingSince<0)g.MissingSince=now;
                if(g.LastId!=0 && now-g.MissingSince<6f)continue;
                if(g.LastId!=0 && Range(p.position,f.Point)<32*32)continue;
                Spawn(w,f,g,p);
            }
        }
        public static void Killed(EntityAlive e) {
            if(!e || e.world!=current || e.Buffs==null || disabled || !enabled || e.world.IsRemote())return;
            int id=(int)e.GetCVar("rmGarrison"),slot=(int)e.GetCVar("rmWatch")-1;
            if(id<=0 || slot<0 || slot>6)return;
            foreach(var f in posts)if(f.Id==id) {
                int bit=1<<slot;
                if((f.Losses&bit)!=0 || (f.Mask&bit)==0 || plans[f.Style].Guards[slot].Role!=e.EntityClass.entityClassName)return;
                f.Losses|=bit;Lost++;dirty=true;
                if(f.Cleared){
                    f.Quiet=current.GetWorldTime()+(ulong)delay*24000UL;
                    Log.Out("[RedMile] post "+f.Id+" cleared until "+f.Quiet);
                    foreach(var player in current.Players.list)if(Valid(player)&&Range(player.position,f.Point)<86*86)Send(player,Localization.Get("rmPostDown"));
                }
                Save();return;
            }
        }
        public static void Tick(World w,float now) {
            if(!GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode)||w.Players==null||w.Players.list.Count==0)return;
            if(current!=w)Prepare(w);
            if(now<check || now<ready)return;
            check=now+.72f;
            foreach(var p in w.Players.list)if(Valid(p))Explore(w,p,now);
            if(disabled||!enabled)return;
            foreach(var f in posts)Visit(w,f,now);
            if(dirty&&now>=saveAt)Save();
        }
    }
}
