using System;
using System.Collections.Generic;
using UnityEngine;

namespace RedMile {
    // Read-only server command. Restricted to an administrator by the default level 0.
    public sealed class ConsoleCmdRedMile : ConsoleCmdAbstract {
        public override bool IsExecuteOnClient {get{return false;}}
        public override int DefaultPermissionLevel {get{return 0;}}
        public override string[] getCommands(){return new[]{"redmile"};}
        public override string getDescription(){return "Red Mile 0.9 • status | posts | skills";}
        static void Say(string s){SdtdConsole.Instance.Output("[RedMile] "+s);}
        public override void Execute(List<string> args,CommandSenderInfo sender){
            var gm=GameManager.Instance;
            if(gm==null || gm.World==null || gm.World.IsRemote()){Say("Start the world first");return;}
            var w=gm.World;
            string op=args.Count==0?"status":args[0].ToLowerInvariant();
            if(op=="posts"){
                int n=0;
                foreach(var f in Outposts.List()){
                    int left=0;
                    foreach(var g in f.Guards)if((f.Losses&(1<<g.Index))==0)left++;
                    ulong rest=f.Quiet>w.GetWorldTime()?f.Quiet-w.GetWorldTime():0;
                    Say("#"+f.Id+"  "+Localization.Get("rmPost"+f.Style)+"   X "+f.Point.x+"   Z "+f.Point.z+"   guards "+left+"/"+f.Guards.Count+"   rest "+(rest/1000)+"h");n++;
                }
                Say("posts "+n);return;
            }
            int active=0;
            if(op!="status" && op!="skills"){Say(getDescription());return;}
            foreach(var entity in w.Entities.list){
                var e=entity as EntityAlive;
                if(!e||e.IsDead()||e.Buffs==null)continue;
                var who=Fighter.Of(e);
                if(who.Role==Role.None)continue;
                active++;
                if(op!="skills")continue;
                var msg="#"+e.entityId+" "+e.EntityClass.entityClassName+"   HP "+e.Health+"/"+e.GetMaxHealth()+"   GS tier "+who.Tier+"   "+Training.Held(e);
                for(int j=1;j<Training.Tracks.Length;j++){
                    int count=(int)e.GetCVar(Training.Tracks[j]);
                    int rank=Training.Rank(e,(Training.Line)j);
                    if(count>0 || rank>0)msg+="   "+Training.Perks[j]+" "+rank+"/5 ("+count+")";
                }
                Say(msg);
            }
            if(op=="skills"){Say("alive "+active);return;}
            var opts=EntityClass.list[EntityClass.FromString("rmRunner")].Properties;
            Say("0.9.0 | alive "+active+" | AI "+opts.GetInt("RMSkill")+" | ambush "+opts.GetInt("RMAmbushChance")+"% | outposts "+opts.GetInt("RMForts"));
            Say("contacts "+Squad.Contacts+"  relays "+Squad.Relays+"  flanks "+Squad.Hooks+"  retreats "+Squad.Retreats+"  reload pushes "+Squad.Pushes+"  aim "+Veterans.AimRolls);
            Say("practice "+Training.Practices+"  ranks "+Training.Ranks+"  ambushes "+Encounters.Ambushes+"  reinforcements "+Outposts.Returned);
        }
    }
}
