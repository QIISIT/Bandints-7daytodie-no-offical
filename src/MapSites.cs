using System;
using System.IO;
using System.Xml;
using System.Xml.Linq;
using System.Collections.Generic;
using HarmonyLib;
using WorldGenerationEngineFinal;
using UnityEngine;

namespace RedMile {
    // Reserve from the wilderness planner's remaining tiles once towns and
    // traders have first pick. No terrain or save files are edited by this hook.
    internal static class MapSites {
        static readonly BiomeType[] biomes={BiomeType.forest,BiomeType.burntForest,BiomeType.desert,BiomeType.snow,BiomeType.wasteland};
        internal static string Name(int kind){return "rm_station_0"+(kind+1);}
        public static void Install(){
            try{
                new Harmony("redmile.map").Patch(AccessTools.Method(typeof(WildernessPlanner),"Plan",new Type[]{typeof(DynamicProperties),typeof(int)}),
                    postfix:new HarmonyMethod(typeof(MapSites),"Place"));
            }catch(Exception e){Log.Warning("[RedMile] RWG hook unavailable: "+e.Message);}
        }
        static void Place(WildernessPlanner __instance){
            try{Create(__instance);}catch(Exception ex){Log.Warning("[RedMile] RWG placement failed: "+ex);}
        }
        // Random world generation runs before the XML entity classes are
        // available. Read the guide's small optional preset separately.
        static int Quota(int size){
            int standard=Mathf.Clamp((size*size+1500000)/3000000,3,36);
            try{
                var rules=ModManager.GetMod("3-RedMileRules");
                if(rules==null)return standard;
                string file=System.IO.Path.Combine(rules.Path,"WorldGeneration.xml");
                if(!File.Exists(file))return standard;
                var safe=new XmlReaderSettings{XmlResolver=null,DtdProcessing=DtdProcessing.Prohibit,MaxCharactersInDocument=4096};
                using(var stream=XmlReader.Create(file,safe)){
                    var root=XElement.Load(stream);
                    int value=(int)root.Attribute("sites");
                    if(root.Name=="RedMileWorld" && value>=-1 && value<=36)return value<0?standard:value;
                    throw new InvalidDataException("Expected sites from -1 to 36");
                }
            }catch(Exception ex){
                Log.Warning("[RedMile] Invalid WorldGeneration.xml. Using map defaults. "+ex.Message);
                return standard;
            }
        }
        static void Create(WildernessPlanner planner){
            var wb=planner.worldBuilder;
            int quota=Quota(wb.WorldSize);
            if(quota==0){Log.Out("[RedMile] RWG stations disabled by preset");return;}
            var rnd=new GameRandom();rnd.SetSeed(unchecked(wb.Seed^0x35a0bb7));
            var data=new PrefabData[3];
            for(int i=0;i<3;i++){
                data[i]=wb.PrefabManager.GetPrefabByName(Name(i));
                if(data[i]==null){Log.Warning("[RedMile] Missing POI "+Name(i));return;}
            }
            var byBiome=new List<StreetTile>[biomes.Length];
            for(int i=0;i<biomes.Length;i++){
                var list=new List<StreetTile>(planner.GetUnusedWildernessTiles(biomes[i]));
                list.RemoveAll(t=>t==null || t.Used || t.HasPrefabs || t.Township!=null || t.AllIsWater || t.OverlapsRadiation || t.ContainsHighway);
                byBiome[i]=list;
                Log.Out("[RedMile] RWG pool "+biomes[i]+" "+list.Count);
            }
            var selected=new List<Vector2i>();
            for(int i=0;i<quota;i++){
                bool ok=false;
                for(int k=0;k<biomes.Length*2 && !ok;k++){
                    int ix=(k+i)%biomes.Length;
                    var pool=byBiome[ix];int count=pool.Count;
                    int start=count==0?0:rnd.Next(count);
                    for(int n=0;n<count;n++){
                        var tile=pool[(n+start)%count];
                        if(tile.Used || tile.HasPrefabs)continue;
                        var pos=tile.WorldPositionCenter;
                        int spacing=k<biomes.Length?800:420;
                        if(selected.Exists(p=>(p.x-pos.x)*(p.x-pos.x)+(p.y-pos.y)*(p.y-pos.y)<spacing*spacing))continue;
                        if(!tile.spawnWildernessPrefab(data[i%3],rnd))continue;
                        selected.Add(pos);tile.Used=true;ok=true;
                        Log.Out("[RedMile] RWG placed "+Name(i%3)+" "+biomes[ix]+" "+pos+" actual="+tile.WildernessPOIPos);
                        break;
                    }
                }
                if(!ok)break;
            }
            Log.Out("[RedMile] RWG stations "+selected.Count+"/"+quota);
        }
    }
}
