using System;
using System.IO;
using System.Collections.Generic;
using System.Xml;
using System.Xml.Linq;
using UnityEngine;

namespace RedMile {
    // The game persists the actual blocks, inventories and the normal loot timer.
    // This sidecar stores just the garrison, one record per post in this save.
    internal sealed class Guard {
        public int Index,Health,Tier,LastId;
        public int[] Practice=new int[6];
        public EntityAlive Live;
        public float MissingSince=-1;
        public bool Read(EntityAlive e){
            bool changed=Health!=e.Health || LastId!=e.entityId;
            Health=Math.Max(1,e.Health);LastId=e.entityId;
            int tier=Training.Tier(e);if(tier!=Tier){changed=true;Tier=tier;}
            for(int i=0;i<6;i++){
                int hits=Mathf.Clamp((int)e.GetCVar(Training.Tracks[i+1]),0,54);
                if(Practice[i]!=hits){Practice[i]=hits;changed=true;}
            }
            return changed;
        }
        public void Receive(EntityAlive e,int post,int stage){
            Live=e;LastId=e.entityId;MissingSince=-1;
            e.Buffs.SetCustomVar("rmGarrison",post,false);
            e.Buffs.SetCustomVar("rmWatch",Index+1,false);
            e.Buffs.SetCustomVar("rmStageTier",Tier,false);
            for(int j=0;j<6;j++) if(Practice[j]>0)e.Buffs.SetCustomVar(Training.Tracks[j+1],Practice[j],false);
            Training.LearnStage(e,stage);
            if(Health>0)e.Health=Math.Min(e.GetMaxHealth(),Health);
        }
    }
    internal sealed class Fort {
        public int Id,Style,Mask,Losses;
        public ulong Quiet;
        public Vector3i Point;
        public bool Active;
        public float Delay;
        public readonly List<Guard> Guards=new List<Guard>();
        public bool Cleared {get{return Mask!=0 && (Losses&Mask)==Mask;}}
        public void Start(FortPlan plan,int stage){
            int tier=Training.Stage(stage);Mask=0;Losses=0;Quiet=0;
            Guards.Clear();
            for(int j=0;j<plan.Guards.Count;j++){
                var g=plan.Guards[j];
                if(g.From>tier)continue;
                Mask|=1<<j;
                Guards.Add(new Guard{Index=j,Tier=tier});
            }
        }
    }
    internal static class FortSave {
        public static string Location(){return Path.Combine(GameIO.GetSaveGameDir(),"RedMile","outposts.xml");}
        static int Get(XElement element,string key,int low,int high) {
            int val=(int)element.Attribute(key);
            if(val<low||val>high)throw new InvalidDataException("Invalid post "+key);
            return val;
        }
        static List<Fort> Parse(string path,FortPlan[] plans,int seed){
            var all=new List<Fort>();
            if(new FileInfo(path).Length>1048576)throw new InvalidDataException("Garrison file too large");
            var settings=new XmlReaderSettings {DtdProcessing=DtdProcessing.Prohibit,XmlResolver=null};
            XElement root;
            using(var xml=XmlReader.Create(path,settings))root=XElement.Load(xml);
            if(root.Name!="posts" || (int)root.Attribute("format")!=1 || (int)root.Attribute("seed")!=seed)throw new InvalidDataException("Different world or format");
            var ids=new HashSet<int>();
            foreach(var tag in root.Elements("post")){
                var f=new Fort{Id=Get(tag,"id",1,100000),Style=Get(tag,"kind",0,2),
                    Point=new Vector3i(Get(tag,"x",-250000,250000),Get(tag,"y",1,239),Get(tag,"z",-250000,250000)),
                    Quiet=(ulong)tag.Attribute("rest"),Losses=Get(tag,"lost",0,127)};
                if(!ids.Add(f.Id)||ids.Count>500)throw new InvalidDataException("Post index");
                foreach(var npc in tag.Elements("guard")){
                    int index=Get(npc,"slot",0,plans[f.Style].Guards.Count-1);
                    var sentry=new Guard{Index=index,Health=Get(npc,"hp",0,100000),Tier=Get(npc,"tier",0,5),LastId=Get(npc,"last",0,int.MaxValue)};
                    if((f.Mask & (1<<index))!=0)throw new InvalidDataException("Duplicate sentry");
                    f.Mask|=1<<index;
                    for(int j=0;j<6;j++)sentry.Practice[j]=Get(npc,"w"+j,0,54);
                    f.Guards.Add(sentry);
                }
                if(f.Mask==0 || (f.Mask&f.Losses)!=f.Losses)throw new InvalidDataException("Invalid garrison");
                all.Add(f);
            }
            return all;
        }
        public static List<Fort> Load(string path,FortPlan[] plans,int seed){
            if(!File.Exists(path)&&!File.Exists(path+".bak"))return new List<Fort>();
            try{return Parse(path,plans,seed);}
            catch(Exception ex){Log.Warning("[RedMile] Checking backup of outposts: "+ex.Message);return Parse(path+".bak",plans,seed);}
        }
        public static void Store(string file,List<Fort> all,int seed){
            var root=new XElement("posts",new XAttribute("format",1),new XAttribute("seed",seed));
            foreach(var f in all){
                var node=new XElement("post",new XAttribute("id",f.Id),new XAttribute("kind",f.Style),
                    new XAttribute("x",f.Point.x),new XAttribute("y",f.Point.y),new XAttribute("z",f.Point.z),
                    new XAttribute("rest",f.Quiet),new XAttribute("lost",f.Losses));
                foreach(var g in f.Guards){
                    var member=new XElement("guard",new XAttribute("slot",g.Index),new XAttribute("hp",g.Health),
                        new XAttribute("tier",g.Tier),new XAttribute("last",g.LastId));
                    for(int j=0;j<6;j++)member.Add(new XAttribute("w"+j,g.Practice[j]));
                    node.Add(member);
                }
                root.Add(node);
            }
            Directory.CreateDirectory(Path.GetDirectoryName(file));
            using(var stream=new FileStream(file+".tmp",FileMode.Create,FileAccess.Write,FileShare.None)){
                root.Save(stream);stream.Flush(true);
            }
            if(File.Exists(file))File.Replace(file+".tmp",file,file+".bak");
            else File.Move(file+".tmp",file);
        }
    }
}
