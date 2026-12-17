using System;
using System.Collections.Generic;
using System.Xml.Linq;
using UnityEngine;
using System.Reflection;

[assembly: AssemblyTitle("Red Mile Bandits")]
[assembly: AssemblyVersion("0.10.0.0")]
[assembly: AssemblyDescription("Red Mile • 7 Days to Die 3.5 • tactical encounters and field equipment")]

namespace RedMile {
    public sealed class Entry : IModApi {
        public static string Root {get; private set;}
        World world;
        readonly Wardrobe wardrobe=new Wardrobe();
        float nextFire, nextSquad, nextLog;
        public void InitMod(Mod mod) {
            Root=mod.Path;
            Veterans.Install();
            MapSites.Install();
            Team.Install();
            Convoys.AssignFaction=Team.Assign;
            Convoys.IsAlly=Team.IsAlly;
            Convoys.Install();
            ModEvents.GameStartDone.RegisterHandler(Outposts.Ready);
            ModEvents.EntityKilled.RegisterHandler(Encounters.Killed);
            ModEvents.GameUpdate.RegisterHandler(Tick);
            ModEvents.GameShutdown.RegisterHandler(Quit);
            Log.Out("[RedMile] 0.10.0 | tactical encounters loaded");
        }
        void Tick(ref ModEvents.SGameUpdateData data) {
            World w=GameManager.Instance==null ? null : GameManager.Instance.World;
            if(w==null) { if(world!=null)Clear(); return; }
            if(world!=w) {
                if(world!=null) Clear();
                world=w; nextFire=nextSquad=nextLog=0;
            }
            float now=Time.time;
            try {
                if(!w.IsRemote() && now>=nextFire) {
                    nextFire=now+1.3f;
                    Signals.Tick(w);
                }
            } catch(Exception e) { Report("beacon",now,e); }
            try {if(!w.IsRemote())Team.Tick(w,now);}catch(Exception ex){Report("factions",now,ex);}
            try {if(!w.IsRemote())Outposts.Tick(w,now);}catch(Exception ex){Report("outposts",now,ex);}
            try {if(!w.IsRemote())BaseMoon.Tick(w,now);}catch(Exception ex){Report("blood moon",now,ex);}
            try {if(!w.IsRemote())War.Tick(w,now);}catch(Exception ex){Report("war",now,ex);}
            try {if(!w.IsRemote())Convoys.Tick(w,now);}catch(Exception ex){Report("patrol",now,ex);}
            try {Story.Tick(w,now);}catch(Exception ex){Report("88.7",now,ex);}
            if(!GameManager.IsDedicatedServer) {
                try{wardrobe.Update(w,now);} catch(Exception e){wardrobe.Disable(e);}
            }
            if(!w.IsRemote() && now>=nextSquad) {
                nextSquad=now+.22f;
                try {Squad.Tick(w,now);} catch(Exception e){Report("squad",now,e);}
            }
        }
        void Report(string source,float now,Exception e) {
            if(now<nextLog)return;
            nextLog=now+30f; Log.Warning("[RedMile] "+source+" "+e);
        }
        void Clear() {
            if(world!=null)Signals.Forget(world);
            Story.Clear(world);Convoys.Clear(world);War.Clear();BaseMoon.Clear();Team.Clear(world);Outposts.Clear();Pennants.Clear(world);Squad.Reset();wardrobe.Clear();
            world=null;
        }
        void Quit(ref ModEvents.SGameShutdownData data){ Clear(); Signals.Reset(); }
    }
    // Block callbacks can be delivered while a chunk is still being read.
    // Only look at the live world on the game thread and never mutate a set while iterating it.
    static class Signals {
        static readonly Dictionary<WorldBase,HashSet<Vector3i>> fires=new Dictionary<WorldBase,HashSet<Vector3i>>();
        static readonly List<Vector3i> working=new List<Vector3i>();
        public static void Set(WorldBase world,Vector3i pos,bool active) {
            if(world==null||world.IsRemote())return;
            lock(fires){
                HashSet<Vector3i> points;
                if(!fires.TryGetValue(world,out points)){
                    if(!active)return;
                    fires[world]=points=new HashSet<Vector3i>();
                }
                if(active)points.Add(pos);else points.Remove(pos);
            }
        }
        public static void Forget(WorldBase world) { lock(fires)fires.Remove(world); }
        public static void Reset(){ lock(fires)fires.Clear(); working.Clear(); }
        public static void Tick(World w) {
            if(w.Players==null || w.Players.list.Count==0)return;
            working.Clear();
            lock(fires) {
                HashSet<Vector3i> found;
                if(!fires.TryGetValue(w,out found)||found.Count==0)return;
                working.AddRange(found);
            }
            foreach(var player in w.Players.list) {
                if(!player || player.IsDead() || player.Buffs==null || player.Buffs.HasBuff("rmSignalPulse"))continue;
                foreach(var p in working) {
                    Vector3 d=player.position-new Vector3(p.x+.5f,p.y+.5f,p.z+.5f);
                    if(d.sqrMagnitude>64f)continue;
                    if(w.GetBlock(p).Block is BlockRedMileBeacon) {
                        player.Buffs.AddBuff("rmSignalPulse");
                        break;
                    }
                }
            }
        }
    }
}
// Class names for XML lookup are global. This remains a normal heat-generating wall torch.
public sealed class BlockRedMileBeacon : BlockTorchHeatMap {
    public override void OnBlockAdded(WorldBase w,Chunk c,Vector3i p,BlockValue v,PlatformUserIdentifierAbs by) {
        base.OnBlockAdded(w,c,p,v,by); RedMile.Signals.Set(w,p,true);
    }
    public override void OnBlockLoaded(WorldBase w,Vector3i p,BlockValue v) {
        base.OnBlockLoaded(w,p,v); RedMile.Signals.Set(w,p,true);
    }
    public override void OnBlockRemoved(WorldBase w,Chunk c,Vector3i p,BlockValue v) {
        RedMile.Signals.Set(w,p,false); base.OnBlockRemoved(w,c,p,v);
    }
    public override void OnBlockUnloaded(WorldBase w,Vector3i p,BlockValue v) {
        RedMile.Signals.Set(w,p,false); base.OnBlockUnloaded(w,p,v);
    }
}
public sealed class MinEventActionRedMileEvent : MinEventActionBase {
    string id;
    public override bool ParseXmlAttribute(XAttribute a) {
        if (a.Name.LocalName=="event") { id=a.Value; return true; }
        return base.ParseXmlAttribute(a);
    }
    public override void Execute(MinEventParams p) {
        var actor=p.Self as EntityPlayer;
        if(!actor || actor.world==null || actor.world.IsRemote() || actor.IsDead())return;
        if(id=="rmAmbushSpawn" && RedMile.Encounters.Roof(actor)) {
            actor.Buffs.AddBuff("rmUnderCover");return;
        }
        switch(id) {
            case "rmCallSpawn": case "rmAmbushSpawn": case "rmBlackSpawn":
            case "rmCampSpawn": case "rmRaidSpawn": case "rmPayCamp": case "rmPayRaid":
                if(GameEventManager.Current.HandleAction(id,actor,actor,false,new ActionTarget(actor.position)) && id=="rmRaidSpawn")
                    RedMile.Squad.Signal(actor.position);
                break;
        }
    }
}
