using System;
using System.Collections.Generic;
using UnityEngine;
using Obj=UnityEngine.Object;

namespace RedMile {
    // Chunk notifications may arrive before the client finishes loading its lights.
    // Keep positions only. Unity objects are created exclusively by the main thread.
    internal static class Pennants {
        static readonly Dictionary<WorldBase,HashSet<Vector3i>> locations=new Dictionary<WorldBase,HashSet<Vector3i>>();
        static readonly Dictionary<Vector3i,GameObject> visible=new Dictionary<Vector3i,GameObject>();
        static readonly List<Vector3i> drop=new List<Vector3i>();
        static Mesh sheet;
        static readonly Mesh[] boards=new Mesh[3];
        static GameObject stage;
        public static void Mark(WorldBase w,Vector3i p,bool add){
            if(GameManager.IsDedicatedServer || w==null)return;
            lock(locations){
                HashSet<Vector3i> candidates;
                if(!locations.TryGetValue(w,out candidates))locations.Add(w,candidates=new HashSet<Vector3i>());
                if(add)candidates.Add(p);else candidates.Remove(p);
            }
        }
        static Mesh Cloth(){
            const int a=14,b=15;
            var mesh=new Mesh();mesh.name="Red Mile pennant";
            var vs=new List<Vector3>();var uv=new List<Vector2>();var fs=new List<int>();
            for(int s=0;s<2;s++)for(int y=0;y<=b;y++)for(int x=0;x<=a;x++){
                int i=vs.Count;
                float u=x/(float)a,v=y/(float)b;
                float sag=.045f*Mathf.Sin(u*Mathf.PI);
                float offset=.055f*Mathf.Sin(u*18f+1.9f*v)+.016f*Mathf.Cos(u*37-v*4f);
                vs.Add(new Vector3(1.03f*(u-.5f),.932f-1.655f*v-sag-.028f*v*v*Mathf.Sin(13*u),-.094f-v*v*.14f+offset*(.42f+.58f*v)));
                uv.Add(new Vector2(u,1-v));
                if(x==0 || y==0)continue;
                int w=i-a-2;
                if(s==0){fs.Add(w);fs.Add(w+1);fs.Add(i);fs.Add(w);fs.Add(i);fs.Add(i-1);}
                else{fs.Add(w);fs.Add(i);fs.Add(w+1);fs.Add(w);fs.Add(i-1);fs.Add(i);}
            }
            mesh.SetVertices(vs);mesh.SetUVs(0,uv);mesh.SetTriangles(fs,0);mesh.RecalculateNormals();mesh.RecalculateTangents();mesh.RecalculateBounds();
            mesh.UploadMeshData(true);return mesh;
        }
        // Vertices of a roll-formed road sign. A shallow folded lip catches grazing light.
        static Mesh Panel(int kind) {
            var m=new Mesh();m.name="Red Mile / enamel "+kind;
            var vs=new List<Vector3>();var uv=new List<Vector2>();var fs=new List<int>();
            float[] rows={0,.021f,.044f,.055f,.096f,.91f,.945f,.956f,.979f,1};
            float[] lip={.048f,.019f,.019f,.026f,.038f,.038f,.026f,.019f,.019f,.048f};
            const int div=30;
            for(int i=0;i<rows.Length;i++)for(int j=0;j<=div;j++){
                int current=vs.Count;float v=rows[i],u=j/(float)div;
                float warp=.01f*Mathf.Cos(8*u+v*.18f)+.0075f*Mathf.Cos(14*u);
                float bevel=j==0 || j==div ? Mathf.Max(0,.081f-Mathf.Min(v,1-v)):0;
                vs.Add(new Vector3((u-.5f)*(3.24f-2*bevel),.929f-.858f*v,-.155f+lip[i]+warp));
                uv.Add(new Vector2(.002f+.996f*u,1-(kind+.005f+.99f*v)*.25f));
                if(i*j==0)continue;
                int a=current-div-2;
                fs.Add(a);fs.Add(a+1);fs.Add(current);fs.Add(a);fs.Add(current);fs.Add(current-1);
            }
            m.SetVertices(vs);m.SetUVs(0,uv);m.SetTriangles(fs,0);m.RecalculateNormals();m.RecalculateTangents();m.RecalculateBounds();
            m.UploadMeshData(true);return m;
        }
        static void Dress(GameObject parent,string title,Mesh mesh,Material mat,float x,float size){
            var obj=new GameObject(title);obj.transform.SetParent(parent.transform,false);
            obj.transform.localPosition=new Vector3(x,.934f*(1-size),0);
            obj.transform.localScale=new Vector3(size,size,1);
            obj.AddComponent<MeshFilter>().sharedMesh=mesh;
            var r=obj.AddComponent<MeshRenderer>();r.sharedMaterial=mat;r.receiveShadows=true;
        }
        // Remote clients have no access to the host's garrison file. Only take
        // colours from a nearby sentry with a garrison ID, never from passing raiders.
        static int Owner(World w,Vector3i p){
            var origin=p.ToVector3();
            if(!w.IsRemote()){
                var post=Outposts.Nearest(origin,18,false);
                return post==null?-1:post.Side;
            }
            int side=-1;
            float best=30*30;
            foreach(var ent in w.Entities.list){
                var guard=ent as EntityAlive;
                if(!guard || guard.Buffs==null || guard.IsDead() || (guard.position-origin).sqrMagnitude>=best ||
                   guard.GetCVar("rmGarrison")<1 || !Team.Soldier(guard))continue;
                best=(guard.position-origin).sqrMagnitude;
                side=Team.Side(guard);
            }
            return side;
        }
        static void Colours(GameObject obj,Material flag){
            for(int i=0;i<obj.transform.childCount;i++){
                var child=obj.transform.GetChild(i);
                if(child.name!="Flag")continue;
                var renderer=child.GetComponent<MeshRenderer>();
                if(renderer && renderer.sharedMaterial!=flag)renderer.sharedMaterial=flag;
            }
        }
        public static void Follow(){if(stage)stage.transform.position=-Origin.position;}
        public static void Refresh(World w,EntityPlayer user,KitBank bank) {
            lock(locations) {
                HashSet<Vector3i> list;
                if(!locations.TryGetValue(w,out list))return;
                drop.Clear();
                foreach(var p in visible.Keys)if(!list.Contains(p) || (p.ToVector3()-user.position).sqrMagnitude>120*120)drop.Add(p);
                foreach(var p in drop){Obj.Destroy(visible[p]);visible.Remove(p);}
                foreach(var p in list){
                    if((p.ToVector3()-user.position).sqrMagnitude>115*115)continue;
                    int owner=Owner(w,p);
                    var flag=bank.Paint(owner==1?"Breaker":"Badge");
                    GameObject old;
                    if(visible.TryGetValue(p,out old) && old){
                        if(owner>=0)Colours(old,flag);
                        continue;
                    }
                    var actual=w.GetBlock(p).Block;
                    if(!(actual is BlockRedMileSign))continue;
                    if(!sheet)sheet=Cloth();
                    if(!stage)stage=new GameObject("Red Mile flags");
                    Follow();
                    var obj=new GameObject("Red Mile pennant "+p);
                    obj.transform.SetParent(stage.transform,false);
                    int turn=w.GetBlock(p).rotation&3;
                    var pi=GameManager.Instance.GetDynamicPrefabDecorator()?.GetPrefabAtPosition(p.ToVector3());
                    if(pi!=null && pi.prefab!=null && pi.prefab.PrefabName.StartsWith("rm_station_",StringComparison.Ordinal))turn=pi.rotation&3;
                    obj.transform.localRotation=Quaternion.Euler(0,-90*turn,0);
                    obj.transform.localPosition=p.ToVector3()+new Vector3(.5f,0,.5f)+obj.transform.localRotation*new Vector3(0,0,-.5f);
                    string id=actual.GetBlockName();
                    int style=id=="rmGate0"?0:id=="rmGate1"?1:id=="rmGate2"?2:-1;
                    if(style>=0){
                        if(!boards[style])boards[style]=Panel(style);
                        Dress(obj,"Route",boards[style],bank.Paint("Signs"),0,1);
                        foreach(int side in new[]{-1,1})Dress(obj,"Flag",sheet,flag,side*2.04f,.77f);
                    }else Dress(obj,"Flag",sheet,flag,0,1);
                    visible[p]=obj;
                }
            }
        }
        public static void Clear(World w){
            lock(locations){if(w!=null)locations.Remove(w);else locations.Clear();}
            if(stage)Obj.Destroy(stage);
            if(sheet)Obj.Destroy(sheet);
            for(int i=0;i<boards.Length;i++){if(boards[i])Obj.Destroy(boards[i]);boards[i]=null;}
            visible.Clear();stage=null;sheet=null;
        }
    }
}
public sealed class BlockRedMileSign : Block {
    public override void OnBlockAdded(WorldBase w,Chunk c,Vector3i p,BlockValue v,PlatformUserIdentifierAbs by){
        base.OnBlockAdded(w,c,p,v,by);RedMile.Pennants.Mark(w,p,true);
    }
    public override void OnBlockLoaded(WorldBase w,Vector3i p,BlockValue v){
        base.OnBlockLoaded(w,p,v);RedMile.Pennants.Mark(w,p,true);
    }
    public override void OnBlockRemoved(WorldBase w,Chunk c,Vector3i p,BlockValue v){
        RedMile.Pennants.Mark(w,p,false);base.OnBlockRemoved(w,c,p,v);
    }
    public override void OnBlockUnloaded(WorldBase w,Vector3i p,BlockValue v){
        RedMile.Pennants.Mark(w,p,false);base.OnBlockUnloaded(w,p,v);
    }
}
