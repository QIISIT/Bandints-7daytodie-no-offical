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
            public bool Request,Fixed;
        }
        static readonly Dictionary<int,Surveyor> travel=new Dictionary<int,Surveyor>();
        static readonly List<Fort> posts=new List<Fort>();
        static readonly FortPlan[] plans=new FortPlan[3];
        static World current;
        static string file;
        static System.Random rng;
        static int radius,delay,level,seed,serial,mode;
        static float check,saveAt,ready;
        static bool dirty,disabled,enabled,registered;
        internal static int NativeCount {get; private set;}
        internal static bool CanRun {get{return enabled && !disabled;}}
        internal static void Changed(){dirty=true;}
        public static int Built,Joined,Lost,Returned,Signals;
        public static IEnumerable<Fort> List(){return posts;}
        public static void Clear(){
            if(dirty && !disabled && file!=null) {
                try{Save();}catch(Exception e){Log.Warning("[RedMile] Could not save outposts: "+e.Message);}
            }
            current=null;file=null;dirty=disabled=enabled=registered=false;NativeCount=0;
            posts.Clear();travel.Clear();serial=0;
            Array.Clear(plans,0,plans.Length);
        }
        public static void Save(){
            if(file==null || disabled)return;
            FortSave.Store(file,posts,seed);dirty=false;saveAt=Time.time+15;
        }
        internal static void Prepare(World w){
            if(w==current){if(CanRun && !registered)RegisterMap();return;}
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
            RegisterMap();
            Log.Out("[RedMile] posts restored="+posts.Count+" spacing="+radius+" restDays="+delay);
        }
        internal static void Ready(ref ModEvents.SGameStartDoneData data){
            try{
                var w=GameManager.Instance.World;
                if(w!=null && !w.IsRemote() && GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode))Prepare(w);
            }catch(Exception e){Log.Warning("[RedMile] Outpost register: "+e);}
        }
        // The decorator knows every RWG placement, including unloaded chunks. Read the
        // positions even if no one has approached yet. Do not request chunk loads here.
        static void RegisterMap(){
            var decorator=GameManager.Instance.GetDynamicPrefabDecorator();
            if(decorator==null)return;
            var all=new List<PrefabInstance>();
            decorator.GetAllPrefabs(all);
            if(all.Count==0)return;
            registered=true;
            var seen=new HashSet<Vector3i>();
            foreach(var f in posts)seen.Add(f.Point);
            int index=0;
            foreach(var pi in all){
                if(pi==null || pi.prefab==null || posts.Count>=196)continue;
                string name=pi.prefab.PrefabName;
                int kind=name==MapSites.Name(0)?0:name==MapSites.Name(1)?1:name==MapSites.Name(2)?2:-1;
                if(kind<0)continue;
                var center=pi.GetWorldPositionOfPoiOffset(new Vector3i(12,3,12));
                if(center.y<1 || center.y>239)continue;
                int side=index++%2;
                if(!seen.Add(center))continue;
                var f=new Fort{Id=++serial,Point=center,Native=true,Yaw=pi.rotation&3,Style=kind,Side=side};
                f.Start(plans[kind],0);
                f.Fresh=true;
                posts.Add(f);dirty=true;
            }
            NativeCount=posts.FindAll(f=>f.Native).Count;
            if(dirty)Save();
            Log.Out("[RedMile] registered "+NativeCount+" native posts");
        }
        static int Stage(EntityPlayer p){return Math.Max(p.gameStage,p.PartyGameStage);}
        static float Range(Vector3 a,Vector3i b){float x=a.x-b.x,z=a.z-b.z;return x*x+z*z;}
        static bool Valid(EntityPlayer p){return p && !p.IsDead() && !p.IsSpectator && !p.IsIgnoredByAI() && p.Buffs!=null && p.Progression!=null;}
        internal static Fort Nearest(Vector3 pos,int max,bool live,int side=-1){
            float best=(float)max*max;Fort near=null;
            foreach(var f in posts){
                if((live && f.Cleared) || (side>=0 && f.Side!=side))continue;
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
            Send(p,Team.Title(f.Side)+" / "+Caption(f)+"   •   "+dir+"   •   "+Mathf.RoundToInt(Mathf.Sqrt(Range(p.position,f.Point)))+" m");
            Log.Out("[RedMile] radio post "+f.Id+" at "+f.Point);
        }
        internal static bool Recognized(World w,Fort f){
            // The original pennant must still stand. Destroying it rules out new guards.
            var v=w.GetBlock(f.At(new Vector3i(0,4,-plans[f.Style].Radius)));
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
                var f=new Fort{Side=serial%2,Id=++serial,Style=model,Point=pos,Delay=Time.time+2.1f};
                f.Start(plan,stage);
                posts.Add(f);dirty=true;Built++;Save();
                return true;
            }
            return false;
        }
        internal static string Request(World w,EntityPlayer p,int model){
            Prepare(w);
            if(!CanRun || !GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode))return Localization.Get("rmScanOff");
            if(!p || p.IsDead() || p.Buffs==null || p.Progression==null || p.IsSpectator || p.AttachedToEntity)
                return Localization.Get("rmNeedPlayer");
            if(p.IsSafeZoneActive())return Localization.Get("rmScanSafe");
            if(w.IsWithinTraderArea(WorldGrid.At(p.position)))return Localization.Get("rmScanShelter");
            if(Nearest(p.position,radius-82,false)!=null)return "Post already nearby • redmile posts";
            if(model<0 || model>2)return "redmile found [0|1|2]";
            travel[p.entityId]=new Surveyor {Origin=p.position,Remaining=18,Request=true,Fixed=true,Model=model};
            return Localization.Get("rmScanStart")+"  "+CaptionFor(model)+"  •  redmile posts";
        }
        static string CaptionFor(int kind){return Localization.Get("rmPost"+kind);}
        static void Explore(World w,EntityPlayer p,float t){
            bool signal=p.Buffs.HasBuff("rmScan");
            if(signal)p.Buffs.RemoveBuff("rmScan");
            if(!enabled || disabled){if(signal)Send(p,Localization.Get("rmScanOff"));return;}
            Surveyor s;
            if(!travel.TryGetValue(p.entityId,out s))travel[p.entityId]=s=new Surveyor();
            if(signal && !s.Request){
                var near=Nearest(p.position,60000,true);
                if(near!=null){Report(p,near);return;}
                if(NativeCount>0){Report(p,null);return;}
                s.Request=true;s.Fixed=false;s.Remaining=18;s.Origin=p.position;s.Model=Model(p);
            }
            if(p.IsSafeZoneActive() || p.AttachedToEntity || w.IsWithinTraderArea(WorldGrid.At(p.position))){
                if(s.Request){s.Request=false;s.Remaining=0;Send(p,Localization.Get(p.IsSafeZoneActive()?"rmScanSafe":"rmScanShelter"));}return;
            }
            if(s.Remaining==0){
                bool distress=p.GetCVar("rmRadaRead")>0 && p.GetCVar("rmRadaStage")<2 && posts.Count==0;
                if(NativeCount>0 || (!distress && (!Valid(p) || mode!=1 || p.Progression.GetLevel()<level)) || t<s.Next || (s.Next>0 && (p.position-s.Origin).sqrMagnitude<90*90))return;
                s.Next=t+14;s.Origin=p.position;
                if(Nearest(p.position,radius-82,false)!=null)return;
                s.Remaining=distress?18:9;s.Fixed=false;s.Model=distress?2:Model(p);
            }
            if((p.position-s.Origin).sqrMagnitude>108*108){
                s.Remaining=0;if(s.Request)Report(p,null);s.Request=false;return;
            }
            --s.Remaining;
            if(s.Remaining==4 && !s.Fixed && s.Model!=0)s.Model=0;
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
                e.EntityClass.entityClassName==g.RoleName(plans[f.Style]) && (int)e.GetCVar("rmGarrison")==f.Id && (int)e.GetCVar("rmWatch")==g.Index+1;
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
                if(!p || p.IsDead() || p.IsSpectator || p.Buffs==null || p.Progression==null || p.IsSafeZoneActive())continue;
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
        internal static bool Capture(World w,Fort f,List<EntityAlive> squad,int stage,int side){
            var plan=plans[f.Style];
            // Use the actual survivors as the relief crew. Record empty slots as
            // delayed reinforcements. NPCs cannot materialize during the takeover.
            if(squad.Count==0 || !f.Cleared)return false;
            f.Start(plan,stage);f.Side=side;f.Quiet=w.GetWorldTime()+5000;
            // First fill exact role matches. A survivor with another kit keeps
            // their actual class and skills, including after unloading.
            for(int pass=0;pass<2;pass++)foreach(var unit in squad){
                if(!unit || unit.IsDead() || unit.GetCVar("rmGarrison")>0)continue;
                foreach(var g in f.Guards){
                    var watch=plan.Guards[g.Index];
                    if(g.Live || (pass==0 && watch.Role!=unit.EntityClass.entityClassName))continue;
                    unit.Buffs.RemoveCustomVar("rmRaidPost");
                    if(watch.Role!=unit.EntityClass.entityClassName)g.Relief=unit.EntityClass.entityClassName;
                    g.Read(unit);g.Receive(unit,f.Id,stage);
                    unit.setHomeArea(f.At(watch.P),19);break;
                }
            }
            dirty=true;Save();Log.Out("[RedMile] captured post="+f.Id+" side="+side);return true;
        }
        static void Spawn(World w,Fort f,Guard g,EntityPlayer nearest){
            var watch=plans[f.Style].Guards[g.Index];
            var at=f.At(watch.P);string role=g.RoleName(plans[f.Style]);
            if(!w.GetBlock(at).isair || !w.IsAir(at.x,at.y+1,at.z) || w.IsAir(at.x,at.y-1,at.z))return;
            Vector3 pos=at.ToVector3()+new Vector3(.5f,.083f,.5f);
            foreach(var p in w.Players.list)if(p && (p.position-pos).sqrMagnitude<(Team.IsAlly(p,f.Side)?2*2:19*19))return;
            var e=EntityFactory.CreateEntity(EntityClass.FromString(role),pos,new Vector3(0,180-90*f.Yaw,0)) as EntityAlive;
            if(!e)return;
            e.SetSpawnerSource(EnumSpawnerSource.StaticSpawner);
            w.SpawnEntityInWorld(e);
            Team.Assign(e,f.Side);
            g.Receive(e,f.Id,Stage(nearest));
            e.setHomeArea(at,role=="rmSentry"?4:21);
            Joined++;dirty=true;
        }
        // A freshly generated POI can initially contain only the engine's
        // vertical support pass. Ask the normal placement solver to propagate
        // loads along our beams, without inserting or replacing any blocks.
        internal static void Support(World w,Fort f){
            if(!f.Native || !f.Fresh)return;
            var si=new StabilityInitializer(w);
            foreach(var cell in plans[f.Style].Blocks){
                var at=f.At(cell.P);
                if(w.GetStability(at)>0)continue;
                var currentBlock=w.GetBlock(at);
                if(currentBlock.isair || currentBlock.Block.GetBlockName()!=cell.Id)continue;
                si.BlockPlacedAt(at.x,at.y,at.z,currentBlock);
            }
        }
        internal static void Visit(World w,Fort f,float now) {
            if(f.Delay>now)return;
            EntityPlayer p=Local(w,f,f.Active?118:91);
            if(!p || !FortPlan.Loaded(w,f.Point.x,f.Point.z,plans[f.Style].Radius+1)){
                if(f.Active && Local(w,f,119)==null)Release(w,f);
                return;
            }
            if(FortPlan.Protected(w,f.Point.x,f.Point.z,plans[f.Style].Radius,f.Side)){
                if(f.Active)Release(w,f);
                f.Delay=now+7;return;
            }
            if(!Recognized(w,f)){if(f.Active)Release(w,f);return;}
            if(f.Fresh){Support(w,f);f.Start(plans[f.Style],Stage(p));dirty=true;}
            if(f.Cleared) {
                if(w.GetWorldTime()<f.Quiet || Range(p.position,f.Point)<35*35)return;
                f.Start(plans[f.Style],Stage(p));Returned++;dirty=true;
            }
            if(!f.Cleared && f.Quiet>0 && w.GetWorldTime()>=f.Quiet){f.Quiet=0;dirty=true;}
            f.Active=true;
            foreach(var g in f.Guards){
                if((f.Losses&(1<<g.Index))!=0)continue;
                var e=FindMember(w,f,g);
                if(e){
                    if(g.Live!=e)g.Reconnect(e);
                    // Restore the ownership of NPCs imported from pre-faction saves.
                    if(e.GetCVar(Team.Crew)!=f.Side+1)Team.Assign(e,f.Side);
                    if(g.Read(e))dirty=true;
                    continue;
                }
                if(f.Quiet>w.GetWorldTime() && g.LastId==0)continue;
                if(g.MissingSince<0)g.MissingSince=now;
                if(g.LastId!=0 && now-g.MissingSince<6f)continue;
                if(g.LastId!=0 && !Team.IsAlly(p,f.Side) && Range(p.position,f.Point)<32*32)continue;
                Spawn(w,f,g,p);
            }
        }
        public static void Killed(EntityAlive e) {
            if(!e || e.world!=current || e.Buffs==null || disabled || !enabled || e.world.IsRemote())return;
            int id=(int)e.GetCVar("rmGarrison"),slot=(int)e.GetCVar("rmWatch")-1;
            if(id<=0 || slot<0 || slot>6)return;
            foreach(var f in posts)if(f.Id==id) {
                int bit=1<<slot;
                if((f.Losses&bit)!=0 || (f.Mask&bit)==0 || !f.Guards.Exists(g=>g.Index==slot && g.RoleName(plans[f.Style])==e.EntityClass.entityClassName))return;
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
            if(current!=w || !registered && CanRun && now>=check)Prepare(w);
            if(now<check || now<ready)return;
            check=now+.72f;
            foreach(var p in w.Players.list){
                if(!p || p.IsDead() || p.Buffs==null || p.Progression==null || p.IsSpectator)continue;
                Surveyor req;
                if(Valid(p) || p.Buffs.HasBuff("rmScan") || p.GetCVar("rmRadaRead")>0 ||
                    (travel.TryGetValue(p.entityId,out req) && req.Request))Explore(w,p,now);
            }
            if(disabled||!enabled)return;
            foreach(var f in posts)Visit(w,f,now);
            if(dirty&&now>=saveAt)Save();
        }
    }
}
