using System;
using System.Collections.Generic;
using UnityEngine;

namespace RedMile {
    // Only the invoking character can move, pledge, issue commands or request
    // an encounter. A headless console can inspect the world without a player.
    public sealed class ConsoleCmdRedMile : ConsoleCmdAbstract {
        public override bool IsExecuteOnClient {get{return false;}}
        public override int DefaultPermissionLevel {get{return 0;}}
        public override string[] getCommands(){return new[]{"redmile"};}
        public override string getDescription(){return "Red Mile 0.10 • redmile help";}
        public override string getHelp(){return string.Join("\n",new[]{
            "redmile [status|skills|posts|moon]   •   redmile help",
            "redmile tp [id|home|enemy|rada]   •   redmile found [0|1|2]",
            "redmile letter   •   redmile rescue [start]",
            "redmile faction   •   redmile join mile|breakers   •   redmile leave",
            "redmile wing [follow|hold|dismiss]   •   redmile war [status|raid]",
            "redmile patrol [status|truck|foot|stop]   •   redmile drop [status|intercept]" });}
        static void Say(string s){if(!string.IsNullOrEmpty(s))SdtdConsole.Instance.Output("[RedMile] "+s);}
        static EntityPlayer Caller(World w,CommandSenderInfo sender){
            if(sender.RemoteClientInfo!=null)return w.GetEntity(sender.RemoteClientInfo.entityId) as EntityPlayer;
            return !GameManager.IsDedicatedServer && sender.IsLocalGame?w.GetPrimaryPlayer():null;
        }
        static Vector3i Approach(Fort f){return f.At(new Vector3i(0,0,-39));}
        static string Vanilla(Fort f){var x=Approach(f);return "tp "+x.x+" -1 "+x.z;}
        static void Posts(World w){
            Outposts.Prepare(w);
            int n=0;
            foreach(var f in Outposts.List()){
                int left=0;
                foreach(var g in f.Guards)if((f.Losses&(1<<g.Index))==0)left++;
                ulong rest=f.Quiet>w.GetWorldTime()?f.Quiet-w.GetWorldTime():0;
                Say("#"+f.Id+"  "+Team.Title(f.Side)+" • "+Localization.Get("rmPost"+f.Style)+
                    "   X "+f.Point.x+"   Z "+f.Point.z+"   guards "+left+"/"+f.Guards.Count+
                    (f.Fresh?"*":"")+"   rest "+(rest/1000)+"h   "+(f.Native?"RWG":"field")+"   "+Vanilla(f));n++;
            }
            Say("posts "+n+(n==0?"   •   redmile found 0":"   •   redmile tp [id]"));
        }
        static void Teleport(World w,EntityPlayer p,string arg,CommandSenderInfo sender){
            if(p.AttachedToEntity || p.IsDead() || p.IsSpectator){Say("Leave your seat and return to a live character first.");return;}
            Outposts.Prepare(w);
            int id=0,side=Team.Member(p);
            Fort post=null;
            if(arg=="home" && side<0){Say("No allegiance • redmile faction");return;}
            if(arg=="rada"){
                id=(int)p.GetCVar("rmRadaPost");
                if(id<1){Say("No route • redmile rescue");return;}
            }else if(arg=="" || arg=="home" || arg=="enemy"){
                int wanted=arg=="home"?side:arg=="enemy" && side>=0?1-side:-1;
                post=Outposts.Nearest(p.position,60000,true,wanted);
            }else if(!int.TryParse(arg,out id) || id<1){Say("redmile tp [id|home|enemy|rada]");return;}
            if(id>0)foreach(var f in Outposts.List())if(f.Id==id){post=f;break;}
            if(post==null){Say("No matching post • redmile posts | redmile found 0");return;}
            var at=Approach(post);
            Say("#"+post.Id+"   "+Team.Title(post.Side)+"   "+Vanilla(post));
            // Stock teleport loads the destination and resolves ground height.
            new ConsoleCmdTeleport().Execute(new List<string>{at.x.ToString(),"-1",at.z.ToString()},sender);
        }
        static void Summary(World w,string op){
            int active=0;
            foreach(var entity in w.Entities.list){
                var e=entity as EntityAlive;
                if(!e || e.IsDead() || e.Buffs==null)continue;
                var who=Fighter.Of(e);
                if(who.Role==Role.None)continue;
                active++;
                if(op!="skills")continue;
                var msg="#"+e.entityId+" "+Team.Title(Team.Side(e))+" • "+e.EntityClass.entityClassName+"   HP "+e.Health+"/"+e.GetMaxHealth()+"   GS tier "+who.Tier+"   "+Training.Held(e);
                for(int j=1;j<Training.Tracks.Length;j++){
                    int count=(int)e.GetCVar(Training.Tracks[j]);
                    int rank=Training.Rank(e,(Training.Line)j);
                    if(count>0 || rank>0)msg+="   "+Training.Perks[j]+" "+rank+"/5 ("+count+")";
                }
                Say(msg);
            }
            if(op=="skills"){Say("alive "+active);return;}
            var opts=EntityClass.list[EntityClass.FromString("rmRunner")].Properties;
            Say("0.10.0 | alive "+active+" | AI "+opts.GetInt("RMSkill")+" | ambush "+opts.GetInt("RMAmbushChance")+"% | RWG "+Outposts.NativeCount);
            Say("contacts "+Squad.Contacts+"  relays "+Squad.Relays+"  flanks "+Squad.Hooks+"  retreats "+Squad.Retreats+"  reload pushes "+Squad.Pushes+"  aim "+Veterans.AimRolls);
            Say("practice "+Training.Practices+"  ranks "+Training.Ranks+"  ambushes "+Encounters.Ambushes+"  reinforcements "+Outposts.Returned+"  clashes "+Team.Clashes);
        }
        public override void Execute(List<string> args,CommandSenderInfo sender){
            string op=args.Count==0?"status":args[0].ToLowerInvariant();
            string arg=args.Count<2?"":args[1].ToLowerInvariant();
            if(op=="help" || args.Count>2){Say(getHelp());return;}
            var gm=GameManager.Instance;
            if(gm==null || gm.World==null || gm.World.IsRemote()){Say("Start the world first");return;}
            var w=gm.World;var p=Caller(w,sender);
            switch(op){
                case "posts": Posts(w);return;
                case "skills": case "status":Summary(w,op);return;
                case "moon":Say(BaseMoon.Status(w));return;
                case "patrol": case "drop":Say(Convoys.Command(w,p,args.ToArray()));return;
                case "rescue":case "letter":Say(Story.Command(w,p,args.ToArray()));return;
                case "war":Say(War.Command(w,p,arg==""?"status":arg));return;
            }
            if(!p || p.Buffs==null){Say(Localization.Get("rmNeedPlayer"));return;}
            switch(op){
                case "tp":Teleport(w,p,arg,sender);return;
                case "found":
                    int design=0;
                    if(arg!="" && !int.TryParse(arg,out design)){Say("redmile found [0|1|2]");return;}
                    Say(Outposts.Request(w,p,design));return;
                case "faction":Say(Team.Title(Team.Member(p))+" • "+Wing.Status(p));return;
                case "join":
                    if(arg!="mile" && arg!="breakers"){Say("redmile join mile|breakers");return;}
                    Say(Team.Change(w,p,arg=="mile"?0:1));return;
                case "leave":Say(Team.Change(w,p,-1));return;
                case "wing":
                    if(arg=="" || arg=="status"){Say(Wing.Status(p));return;}
                    int cmd=arg=="follow"?0:arg=="hold"?1:arg=="dismiss"?2:-1;
                    Say(cmd<0?"redmile wing [follow|hold|dismiss]":Wing.Order(w,p,cmd));return;
                default:Say(getHelp());return;
            }
        }
    }
}
