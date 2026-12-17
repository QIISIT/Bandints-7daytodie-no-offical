using System;
using System.Collections.Generic;
using UnityEngine;
using static RedMile.PatrolRoutes;

namespace RedMile {
    internal static partial class Convoys {
        internal static Action<EntityAlive,int> AssignFaction=null;
        internal static Func<EntityPlayer,int,bool> IsAlly=null;
        const int Limit=3;
        static World current;
        static System.Random rng;
        static readonly List<Patrol> active=new List<Patrol>();
        static bool roaming,trucks;
        static int level,minutes,chance,footRuns,truckRuns,onFoot,arrivals,serial;
        static float next,scan,warning,roadMetres;
        static string last="-";
        public static void Install(){PatrolVehicles.Install();}
        public static void Clear(World w){
            // The engine can deliver shutdown after disposing the world.
            if(active.Count!=0 && w!=null && w==current && GameManager.Instance!=null &&
               GameManager.Instance.World==w && w.Entities!=null){
                try{Recall(w);}catch(Exception e){Warn(e);}
            }
            current=null;active.Clear();PatrolMember.Clear();
            scouts.Clear();ClearDrops();
            footRuns=truckRuns=onFoot=arrivals=serial=0;
            next=scan=warning=roadMetres=0;last="-";
        }
        static void Prepare(World w){
            if(w==current)return;
            Clear(current);
            var config=EntityClass.list[EntityClass.FromString("rmRunner")].Properties;
            roaming=config.GetInt("RMPatrols")!=0 && PatrolVehicles.TemporaryCrew;
            trucks=config.GetInt("RMTrucks")!=0 && PatrolVehicles.Ready;
            minutes=Mathf.Clamp(config.GetInt("RMPatrolMinutes"),3,90);
            level=Mathf.Clamp(config.GetInt("RMPatrolLevel"),1,120);
            chance=PatrolVehicles.TemporaryCrew?Mathf.Clamp(config.GetInt("RMDropChance"),0,100):0;
            rng=new System.Random(unchecked((int)w.GetWorldTime()+w.Seed*587+2377));
            current=w;
            Log.Out("[RedMile] patrols="+roaming+" trucks="+trucks+" interval="+minutes+"m drop="+chance+"%");
        }
        static bool Eligible(EntityPlayer p,bool manual){
            return p && !p.IsDead() && !p.IsSpectator && p.Buffs!=null && p.Progression!=null &&
                (manual || (!p.IsIgnoredByAI() && !p.IsSafeZoneActive() && p.Progression.GetLevel()>=level));
        }
        static int Side(){return AssignFaction==null?0:rng.Next(2);}
        static string Team(int side){return Localization.Get("rmTeam"+side);}
        static string Location(Vector3 point){
            return "X "+Mathf.RoundToInt(point.x)+" Z "+Mathf.RoundToInt(point.z);
        }
        static void Radio(World w,int side,Vector3 at,string key,float radius){
            foreach(var p in w.Players.list){
                if(!p || p.IsDead() || p.IsSpectator || !(p is EntityPlayerLocal || p.isEntityRemote))continue;
                Vector3 d=Flat(at-p.position);
                if(d.sqrMagnitude>radius*radius)continue;
                string bearing=Mathf.Abs(d.x)>Mathf.Abs(d.z)?(d.x<0?"W":"E"):(d.z<0?"S":"N");
                string text=Team(side)+" • "+Localization.Get(key);
                if(!key.StartsWith("rmDrop",StringComparison.Ordinal) || GamePrefs.GetBool(EnumGamePrefs.AirDropMarker))
                    text+=" • "+bearing+" "+Mathf.RoundToInt(d.magnitude)+" m";
                GameManager.ShowTooltipMP(p,text);
            }
        }
        static bool MotorFree(){
            if(!trucks)return false;
            foreach(var g in active)if(g.Driver!=null)return false;
            return true;
        }
        static bool Nearby(Vector3 at,float range){
            foreach(var g in active)if(Flat(g.Position-at).sqrMagnitude<range*range)return true;
            return false;
        }
        static string[] Roster(int stage,bool rush){
            string driver=stage>=35?"rmBreacher":rng.Next(2)==0?"rmBruiser":"rmRunner";
            if(stage<12)return new[]{driver,"rmLookout"};
            if(stage<35 && !rush)return new[]{"rmLookout",driver};
            return new[]{driver,"rmLookout",stage>=50?"rmMarksman":driver=="rmBreacher"?"rmRunner":"rmBreacher"};
        }
        static bool Spawn(World w,EntityPlayer p,int side,bool motor,bool requireMotor,EntitySupplyCrate crate,out string result){
            bool rush=crate!=null;
            var at=rush?crate.position:p.position;
            if(active.Count>=Limit){result="Patrol limit reached";return false;}
            if(requireMotor && !MotorFree()){result=trucks?"Another 4x4 is already moving":"RMTrucks disabled";return false;}
            List<Vector3> course=motor && MotorFree()?Road(w,at,rush,rng):null;
            bool drive=course!=null;
            if(course==null && !requireMotor)course=Walk(w,at,rush,rng,!motor && !rush && rng.Next(2)==0);
            if(course==null){
                result=requireMotor?"No clear road. Try near a longer stretch of asphalt or gravel.":"No safe approach in loaded terrain";
                return false;
            }
            Vector3 origin=course[0],f=Flat(course[1]-origin).normalized;
            Vector3 rot=new Vector3(0,Mathf.Atan2(f.x,f.z)*Mathf.Rad2Deg,0);
            int stage=Math.Max(p.gameStage,p.PartyGameStage);
            var roles=Roster(stage,rush);
            var positions=new Vector3[roles.Length];
            for(int i=0;i<roles.Length;i++){
                var place=origin+Right(f)*(i==0?-1.96f:1.96f)-f*(i==2?2.1f:0);
                if(!Stand(w,place,out positions[i])){
                    if(!Stand(w,origin-f*(1.8f+i*1.55f),out positions[i])){
                        result="No space for the whole patrol";return false;
                    }
                }
            }
            var g=new Patrol(++serial,side,course,crate);
            try{
                if(drive){
                    var rig=EntityFactory.CreateEntity(EntityClass.FromString("rmRoadTruck"),origin-Vector3.up*.45f,rot) as EntityRedMileTruck;
                    if(!rig)throw new InvalidOperationException("Vehicle class unavailable");
                    g.Truck=rig;
                    rig.SetSpawnerSource(EnumSpawnerSource.StaticSpawner);
                    w.SpawnEntityInWorld(rig);
                    rig.SetLocked(true);rig.AddMaxFuel();
                    if(rig.GetAttachMaxCount()<roles.Length)throw new InvalidOperationException("4x4 seat count");
                }
                for(int i=0;i<roles.Length;i++){
                    var actor=EntityFactory.CreateEntity(EntityClass.FromString(roles[i]),positions[i],rot) as EntityAlive;
                    if(!actor)throw new InvalidOperationException("Crew class unavailable");
                    PatrolVehicles.Temporary(actor);
                    actor.SetSpawnerSource(EnumSpawnerSource.StaticSpawner);
                    w.SpawnEntityInWorld(actor);
                    var m=new PatrolMember(actor,i);
                    g.Members.Add(m);
                    if(AssignFaction!=null)AssignFaction(actor,side);
                    Training.LearnStage(actor,stage);
                }
                if(drive){
                    g.Driver=new ConvoyDriver(g.Truck,course,g.Members,side);
                    g.Driver.Board();
                    truckRuns++;
                }else footRuns++;
                active.Add(g);
            }catch(Exception ex){
                g.Remove(w);Warn(ex);
                result="Patrol could not deploy. Check the server log.";return false;
            }
            string notice=rush?"rmDropRush":drive?"rmRoadMotor":"rmRoadWatch";
            Radio(w,side,rush?at:origin,notice,rush?165f:105f);
            result=g.Describe();
            Log.Out("[RedMile] "+result);
            return true;
        }
        static void Warn(Exception e){
            if(Time.time<warning)return;
            warning=Time.time+30f;
            Log.Warning("[RedMile] patrol "+e);
        }
        static void Recall(World w){
            for(int i=active.Count-1;i>=0;i--)active[i].Remove(w);
            active.Clear();CancelDrops();
        }
        sealed class Explorer {
            public float Next;
            public Vector3 Previous;
            public bool Deployed;
        }
        static readonly Dictionary<int,Explorer> scouts=new Dictionary<int,Explorer>();
        static void Roam(World w,float t){
            if(!roaming || active.Count>=Limit || waiting.Count>0)return;
            foreach(var p in w.Players.list){
                if(!Eligible(p,false))continue;
                Explorer entry;
                if(!scouts.TryGetValue(p.entityId,out entry)){
                    scouts[p.entityId]=new Explorer{Next=t+rng.Next(85,170)};
                    continue;
                }
                if(t<entry.Next || (entry.Deployed && Flat(entry.Previous-p.position).sqrMagnitude<110*110))continue;
                if(p.Buffs.HasBuff("rmBusy") || p.Buffs.HasBuff("rmRaidLive") || p.Buffs.HasBuff("rmCampLive") ||
                    w.IsWithinTraderArea(WorldGrid.At(p.position)) || Nearby(p.position,135f))continue;
                entry.Next=t+42;
                if(!Allowed(w,p.position,5) || Encounters.Roof(p))continue;
                var side=Side();
                string report;
                if(Spawn(w,p,side,MotorFree() && rng.Next(100)<64,false,null,out report)){
                    entry.Deployed=true;entry.Previous=p.position;entry.Next=t+minutes*60;
                }
                break;
            }
        }
        public static void Tick(World w,float now){
            if(w==null || w.IsRemote() || w.Players==null)return;
            if(w!=current){
                if(w.Players.list.Count==0)return;
                Prepare(w);
            }
            if(now<next)return;
            next=now+.25f;
            if(!GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode) || w.Players.list.Count==0){
                if(active.Count>0 || waiting.Count>0)Recall(w);
                return;
            }
            for(int i=active.Count-1;i>=0;i--){
                var g=active[i];
                bool keep=false;
                try{keep=g.Tick(w,now);}catch(Exception e){Warn(e);}
                if(!keep){g.Remove(w);active.RemoveAt(i);}
                else if(g.Driver!=null)next=now+.05f;
            }
            if(now<scan)return;
            scan=now+1.7f;
            if(w.isEventBloodMoon){CancelDrops();return;}
            if(chance>0)CheckDrops(w,now);
            Roam(w,now);
        }
        static string Status(){
            string s="patrols "+active.Count+"/"+Limit+" | foot "+(roaming?footRuns.ToString():"off")+" | 4x4 "+(trucks?truckRuns.ToString():"off")+
                " | dismounts "+onFoot+" | legs "+arrivals+" | driven "+Mathf.RoundToInt(roadMetres)+" m | last "+last;
            foreach(var g in active)s+="\n"+g.Describe();
            return s;
        }
        public static string Command(World w,EntityPlayer p,string[] args){
            if(w==null || w.IsRemote())return "Server world required";
            Prepare(w);
            bool drop=args.Length>0 && args[0].Equals("drop",StringComparison.OrdinalIgnoreCase);
            string op=args.Length>1?args[1].ToLowerInvariant():"status";
            if(op=="status")return drop?DropStatus(w):Status();
            if(!drop && op=="stop"){
                int count=active.Count;
                Recall(w);return "Patrols recalled "+count;
            }
            if(drop?op!="intercept":op!="foot" && op!="truck")
                return drop?"redmile drop [status|intercept]":"redmile patrol [status|truck|foot|stop]";
            if(!Eligible(p,true))return "Select a live player for the patrol";
            if(!GamePrefs.GetBool(EnumGamePrefs.EnemySpawnMode))return "Enemy spawning is disabled";
            if(drop)return Intercept(w,p);
            if(!roaming)return "RMPatrols disabled";
            string message;
            Spawn(w,p,Side(),op=="truck",op=="truck",null,out message);
            return message;
        }
    }
}
