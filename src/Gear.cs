using System;
using System.IO;
using System.Text;
using System.Security.Cryptography;
using System.Collections.Generic;
using System.Collections;
using UnityEngine;
using Obj=UnityEngine.Object;

namespace RedMile {
    // RoadKit.rmg is pure little-endian mesh data. No scripts, object serialization,
    // asset bundles, reflection, downloaded resources or native libraries.
    internal sealed class KitBank {
        internal sealed class Skin {
            public Mesh Mesh;
            public string[] Names;
            public bool Complete;
            Material[] materials,alternate;
            public Material[] Coats(KitBank bank,int side){
                if(side==1){
                    if(alternate==null){
                        alternate=new Material[Names.Length];
                        for(int i=0;i<Names.Length;i++){
                            string key=Names[i];
                            alternate[i]=bank.Paint(key=="Mile"?"Patina":key=="Kerchief"?"Icewrap":key=="Badge"?"Breaker":key);
                        }
                    }
                    return alternate;
                }
                if(materials==null){
                    materials=new Material[Names.Length];
                    for(int i=0;i<Names.Length;i++)materials[i]=bank.Paint(Names[i]);
                }
                return materials;
            }
        }
        // Each surface gets just one draw per actor, even if dozens of garment
        // pieces and bones share that surface. Vertex data is joint-local.
        sealed class Draft {
            public List<Vector3> positions=new List<Vector3>();
            public List<Vector2> coords=new List<Vector2>();
            public List<BoneWeight> weights=new List<BoneWeight>();
            public List<string> keys=new List<string>();
            public Dictionary<string,List<int>> sections=new Dictionary<string,List<int>>();
            public int mask;
            public void Read(BinaryReader br, bool body,bool radio=false) {
                int k=br.ReadByte();Check(k>=1 && k<=(body?110:30));
                int slots=body?14:3;
                for(int i=0;i<k;i++) {
                    byte slot=br.ReadByte();string key=ReadKey(br);
                    Check(slot<slots && (Array.IndexOf(Surfaces,key)>=0 || (radio && (key=="Turquoise" || key=="Broadcast"))));
                    mask|=1<<slot;
                    int v=br.ReadUInt16(),f=br.ReadUInt16(),offset=positions.Count;
                    Check(v>2 && v<65535 && f>0 && f<50000 && offset+v<170000);
                    for(int j=0;j<v;j++){
                        Vector3 p=new Vector3(ReadFloat(br),ReadFloat(br),ReadFloat(br));
                        positions.Add(p);
                        coords.Add(new Vector2(ReadFloat(br),ReadFloat(br)));
                        // Ease just the lower part of the jacket into the waist.
                        float belt=slot==2 && body?Mathf.SmoothStep(0,1,(-p.y-.112f)/.205f):0;
                        weights.Add(new BoneWeight {boneIndex0=slot,weight0=1-belt,boneIndex1=14,weight1=belt});
                    }
                    List<int> triangles;
                    if(!sections.TryGetValue(key,out triangles)){
                        sections.Add(key,triangles=new List<int>());keys.Add(key);
                    }
                    for(int j=0;j<f*3;j++) {int idx=br.ReadUInt16();Check(idx<v);triangles.Add(idx+offset);}
                }
            }
            public Skin Upload(string name,List<Obj> owned,bool full) {
                Mesh m=new Mesh();owned.Add(m);m.name="Red Mile / "+name;
                if(positions.Count>=65530)m.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
                m.SetVertices(positions);m.SetUVs(0,coords);
                m.subMeshCount=keys.Count;
                for(int i=0;i<keys.Count;i++)m.SetTriangles(sections[keys[i]],i,false);
                Matrix4x4[] binds=new Matrix4x4[15];
                for(int j=0;j<binds.Length;j++)binds[j]=Matrix4x4.identity;
                binds[14]=Matrix4x4.Translate(new Vector3(0,.359f,0));
                m.bindposes=binds;m.boneWeights=weights.ToArray();
                m.RecalculateNormals();m.RecalculateTangents();m.RecalculateBounds();
                m.UploadMeshData(true);
                return new Skin {Mesh=m,Names=keys.ToArray(),Complete=full};
            }
        }
        internal static readonly string[] Surfaces={"Pine","Cinder","Dune","Badge","Kerchief","Mile","Brass","Leather","Steel","Soot","Iron","Duck","Amber","Rubber","Smoke"};
        readonly Dictionary<string,Skin> gear=new Dictionary<string,Skin>();
        readonly Dictionary<string,Skin> reduced=new Dictionary<string,Skin>();
        readonly Dictionary<string,Texture2D> textures=new Dictionary<string,Texture2D>();
        readonly Dictionary<string,Material> paints=new Dictionary<string,Material>();
        readonly List<Obj> owned=new List<Obj>();
        static string Root { get {return Path.Combine(Entry.Root,"Gear");} }
        Skin radio;
        public bool CanDress(string role){
            return role=="rmRada"?radio!=null:gear.ContainsKey(role);
        }
        public Skin Parts(string role){return role=="rmRada"?radio:gear[role];}
        public Skin Distance(string role){
            Skin far;
            return reduced.TryGetValue(role,out far)?far:null;
        }
        public Material Paint(string name){return name=="Signs"&&!paints.ContainsKey(name)?paints["Mile"]:paints[name];}
        static void Check(bool ok) {if(!ok)throw new InvalidDataException("Unsupported or damaged Red Mile mesh data");}
        static string ReadKey(BinaryReader br) {
            int size=br.ReadByte();Check(size>0 && size<=32);
            var buf=br.ReadBytes(size);Check(buf.Length==size);
            return Encoding.ASCII.GetString(buf);
        }
        static float ReadFloat(BinaryReader br){
            float f=br.ReadSingle();Check(f>=-1.001f && f<=1.001f);return f;
        }
        static string Source(bool body,bool far){
            string name=(body?"RoadCrew":"RoadKit")+(far?"Far":"")+(body?".rmc":".rmg");
            return Path.Combine(Root,name);
        }
        IEnumerator ReadFile(Dictionary<string,Draft> all,bool body,bool far){
            using(var stream=File.OpenRead(Source(body,far)))
            using(var br=new BinaryReader(stream)) {
                Check(stream.Length<32*1024*1024);
                Check(Encoding.ASCII.GetString(br.ReadBytes(4))==(body?"RMC1":"RMG3"));
                int n=br.ReadByte();Check(n==8);
                HashSet<string> done=new HashSet<string>();
                for(int r=0;r<n;r++){
                    string role=ReadKey(br);
                    Check(Fighter.Classify(role)!=Role.None && done.Add(role));
                    if(!body)all.Add(role,new Draft());
                    all[role].Read(br,body);
                    Check(all[role].mask==(body?16383:7));
                    yield return null;
                }
                Check(stream.Position==stream.Length);
            }
        }
        IEnumerator ReadLevel(bool full,bool far){
            var all=new Dictionary<string,Draft>();
            if(far){
                // Edited exports are allowed. Only use this optional LOD when it
                // was authored for the exact same pair of close-up meshes.
                string stamp=Path.Combine(Root,"Distance.sha256");
                if(!File.Exists(stamp)||new FileInfo(stamp).Length>144)yield break;
                var expected=File.ReadAllLines(stamp);
                if(expected.Length!=2)yield break;
                using(var hash=SHA256.Create()){
                    var part=new byte[1024*1024];
                    for(int i=0;i<2;i++){
                        hash.Initialize();
                        using(var stream=File.OpenRead(Source(i==1,false))){
                            int got;
                            while((got=stream.Read(part,0,part.Length))!=0){
                                hash.TransformBlock(part,0,got,part,0);
                                yield return null;
                            }
                            hash.TransformFinalBlock(part,0,0);
                        }
                        if(!string.Equals(BitConverter.ToString(hash.Hash).Replace("-",""),expected[i],StringComparison.OrdinalIgnoreCase))yield break;
                    }
                }
            }
            for(int n=0;n<(full?2:1);n++){
                var step=ReadFile(all,n==1,far);
                try {while(step.MoveNext())yield return null;} finally { (step as IDisposable)?.Dispose(); }
            }
            foreach(var x in all) {
                var dest=far?reduced:gear;
                dest.Add(x.Key,x.Value.Upload(x.Key+(far?" / Distance":""),owned,full));
                yield return null;
            }
        }
        // Rada has her own unarmed costume. The combat roster, weapon tracks
        // and faction hooks must never adopt the operator as a soldier.
        void ReadOperator(){
            string file=Path.Combine(Root,"Radio.rmc");
            if(!File.Exists(file))return;
            try{
                using(var stream=File.OpenRead(file))
                using(var br=new BinaryReader(stream)){
                    Check(stream.Length<8*1024*1024 && Encoding.ASCII.GetString(br.ReadBytes(4))=="RMC1");
                    Check(br.ReadByte()==1 && ReadKey(br)=="rmRada");
                    var model=new Draft();
                    model.Read(br,true,true);
                    Check(model.mask==16383 && stream.Position==stream.Length);
                    radio=model.Upload("Radio operator",owned,true);
                }
            }catch(Exception ex){
                Log.Warning("[RedMile] Radio outfit skipped. "+ex.GetType().Name);
            }
        }
        IEnumerator Prepare(){
            bool full=File.Exists(Source(true,false));
            var main=ReadLevel(full,false);
            try {while(main.MoveNext())yield return null;} finally {(main as IDisposable)?.Dispose();}
            ReadOperator();
            yield return null;
            if(!full || !File.Exists(Source(false,true)) || !File.Exists(Source(true,true)))yield break;
            var detail=ReadLevel(true,true);
            try {
                while(true){
                    bool more;
                    try {more=detail.MoveNext();}
                    catch(Exception ex){
                        reduced.Clear();more=false;
                        Log.Warning("[RedMile] Optional distance model skipped. "+ex.GetType().Name);
                    }
                    if(!more)break;
                    yield return null;
                }
            }finally{(detail as IDisposable)?.Dispose();}
        }
        public void ReadRig(){var step=Prepare();while(step.MoveNext()){}}
        // Optional packs live under our own folder. Never replace the bundled maps.
        // A malformed or missing optional file falls back to the next smaller one.
        Texture2D ReadMap(string path,bool linear){
            long size=new FileInfo(path).Length;
            if(size<33 || size>64*1024*1024)throw new InvalidDataException("PNG size");
            byte[] buf=File.ReadAllBytes(path);
            Check(buf.Length>=33 && buf[0]==137 && buf[1]==80 && buf[2]==78 && buf[3]==71 &&
                  buf[12]==73 && buf[13]==72 && buf[14]==68 && buf[15]==82 && buf[24]==8 &&
                  (buf[25]==2 || buf[25]==6));
            for(int a=16;a<=20;a+=4){
                int d=(buf[a+2]<<8)|buf[a+3];
                if(buf[a]!=0 || buf[a+1]!=0 || d<64 || d>4096)throw new InvalidDataException("PNG bounds");
            }
            var tex=new Texture2D(2,2,TextureFormat.RGBA32,true,linear);
            try {
                if(!ImageConversion.LoadImage(tex,buf,true))throw new InvalidDataException("PNG decoding");
                tex.wrapMode=TextureWrapMode.Clamp;tex.anisoLevel=4;tex.filterMode=FilterMode.Trilinear;
                owned.Add(tex);return tex;
            } catch {Obj.Destroy(tex);throw;}
        }
        static readonly string[] priorities={"UHD","HD"};
        int ultra,hd;
        Texture2D Map(string name,bool linear){
            Texture2D tex;
            if(textures.TryGetValue(name,out tex))return tex;
            foreach(string level in priorities){
                string optional=Path.Combine(Entry.Root,level,name+".png");
                if(!File.Exists(optional))continue;
                try {
                    tex=ReadMap(optional,linear);
                    if(level=="UHD")ultra++;else hd++;
                    break;
                } catch(Exception ex) when(ex is IOException || ex is InvalidDataException || ex is UnauthorizedAccessException) {
                    Log.Warning("[RedMile] Skipping unreadable "+level+" texture "+name);
                }
            }
            if(!tex)tex=ReadMap(Path.Combine(name.StartsWith("Signs_")?Path.Combine(Entry.Root,"Forts"):Root,name+".png"),linear);
            tex.name="RedMile / "+name;
            textures[name]=tex;return tex;
        }
        void Dye(string name,string original,Color tint){
            var m=new Material(paints[original]);m.name="RedMile / "+name;
            m.SetColor(m.HasProperty("_BaseColor")?"_BaseColor":"_Color",tint);
            owned.Add(m);paints.Add(name,m);
        }
        public IEnumerator Load(){
            var shader=Shader.Find("Standard");
            if(!shader || !shader.isSupported)shader=Shader.Find("Universal Render Pipeline/Lit");
            if(!shader || !shader.isSupported)shader=Shader.Find("Legacy Shaders/Bumped Diffuse");
            if(!shader || !shader.isSupported)shader=Shader.Find("Legacy Shaders/Diffuse");
            if(!shader || !shader.isSupported)throw new NotSupportedException("No supported lit shader");
            var prep=Prepare();
            try {while(prep.MoveNext())yield return null;} finally {(prep as IDisposable)?.Dispose();}
            var materials=new List<string>(Surfaces);
            materials.AddRange(new[]{"Patina","Icewrap","Breaker"});
            if(File.Exists(Path.Combine(Entry.Root,"Forts","Signs_C.png")))materials.Add("Signs");
            foreach(string key in materials) {
                string albedo=key=="Steel"?"Brass":key=="Soot"?"Leather":key=="Rubber"?"Duck":key=="Smoke"?"Amber":key;
                string family=albedo=="Dune"||albedo=="Cinder"?"Pine":albedo=="Patina"?"Mile":albedo=="Icewrap"?"Kerchief":albedo;
                var color=Map(albedo+"_C",false);yield return null;
                var normal=Map(family+"_N",true);yield return null;
                var props=Map(family+"_M",true);yield return null;
                var m=new Material(shader);owned.Add(m);paints.Add(key,m);
                m.name="RedMile / "+key;
                m.SetTexture(m.HasProperty("_BaseMap")?"_BaseMap":"_MainTex",color);
                var tint=key=="Steel"?new Color(.61f,.84f,1.2f,1f):key=="Soot"?new Color(.44f,.42f,.42f,1f):key=="Rubber"?new Color(.31f,.32f,.34f,1f):key=="Smoke"?new Color(.198f,.455f,1.06f,1f):Color.white;
                m.SetColor(m.HasProperty("_BaseColor")?"_BaseColor":"_Color",tint);
                if(m.HasProperty("_BumpMap")){
                    m.SetTexture("_BumpMap",normal);
                    if(m.HasProperty("_BumpScale"))m.SetFloat("_BumpScale",.82f);
                    m.EnableKeyword("_NORMALMAP");
                }
                if(m.HasProperty("_MetallicGlossMap")){
                    m.SetTexture("_MetallicGlossMap",props);
                    if(m.HasProperty("_GlossMapScale"))m.SetFloat("_GlossMapScale",1f);
                    if(m.HasProperty("_Smoothness"))m.SetFloat("_Smoothness",1f);
                    m.EnableKeyword("_METALLICGLOSSMAP");m.EnableKeyword("_METALLICSPECGLOSSMAP");
                }
            }
            if(radio!=null){
                Dye("Turquoise","Dune",new Color(.076f,.46f,.652f,1));
                Dye("Broadcast","Icewrap",new Color(.20f,.52f,.455f,1));
            }
            Log.Out("[RedMile] wardrobe ready: "+gear.Count+" roles / "+textures.Count+" maps / "+shader.name+" / UHD="+ultra+" HD="+hd+" / far models="+reduced.Count);
        }
        public void Dispose() {
            foreach(var o in owned)if(o)Obj.Destroy(o);
            owned.Clear();paints.Clear();textures.Clear();gear.Clear();reduced.Clear();radio=null;
        }
    }
    // One controller on each nearby Red Mile actor. All meshes and materials are shared.
    // A local cosmetic rig only: no colliders, hit boxes, triggers, buff events or network objects.
    public sealed class RoadWear : MonoBehaviour {
        EntityAlive unit;
        int id;
        string role;
        static readonly string[] joints={"LeftArm","RightArm","Spine3","Head","Neck","Hips","LeftForeArm","RightForeArm","LeftUpLeg","RightUpLeg","LeftLeg","RightLeg","LeftFoot","RightFoot","Hips","LeftHand","RightHand","Spine1"};
        readonly Transform[] src=new Transform[18],anchor=new Transform[15];
        readonly List<SkinnedMeshRenderer> originals=new List<SkinnedMeshRenderer>();
        SkinnedMeshRenderer fitted;
        KitBank.Skin near,far;
        Material[] nearColors,farColors;
        bool reduced;
        int colors=-1;
        internal void Colors(KitBank bank){
            int side=Team.Side(unit);
            if(side==colors)return;
            colors=side;nearColors=near.Coats(bank,side);
            if(far!=null)farColors=far.Coats(bank,side);
            fitted.sharedMaterials=reduced?farColors:nearColors;
        }
        Transform chest,spine;
        bool initialized,shown,full;
        float nextRefresh;
        public bool Matches(EntityAlive e) {
            if(!initialized || !unit || !e || e!=unit || id!=unit.entityId || unit.EntityClass.entityClassName!=role || !fitted)return false;
            for(int i=0;i<src.Length;i++)if(!src[i])return false;
            for(int i=0;i<anchor.Length;i++)if(!anchor[i])return false;
            return true;
        }
        internal bool Equip(EntityAlive e,KitBank bank){
            unit=e;id=e.entityId;role=e.EntityClass.entityClassName;
            foreach(Transform t in e.GetComponentsInChildren<Transform>(true)){
                string name=t.name;
                for(int j=0;j<joints.Length;j++)if(!src[j] && joints[j]==name)src[j]=t;
            }
            foreach(var bone in src)if(!bone)return false;
            chest=src[2];spine=src[17];
            int layer=e.GetModelLayer();
            if(layer<0 || layer>31)layer=e.gameObject.layer;
            var data=bank.Parts(role);full=data.Complete;
            if(full && !FindLayers())return false;
            for(int i=0;i<anchor.Length;i++){
                if(i==0 || i==1 || i==2 || i==6 || i==7){
                    var point=new GameObject("Red Mile • "+i);
                    point.transform.SetParent(src[i],false);anchor[i]=point.transform;
                } else anchor[i]=src[i];
            }
            GameObject obj=new GameObject("Red Mile • Crew");
            obj.layer=layer;obj.SetActive(false);
            obj.transform.SetParent(src[5],false);
            fitted=obj.AddComponent<SkinnedMeshRenderer>();
            fitted.sharedMesh=data.Mesh;fitted.bones=anchor;
            fitted.rootBone=src[5];
            fitted.localBounds=new Bounds(Vector3.zero,new Vector3(2.95f,3.10f,2.95f));
            near=data;far=bank.Distance(role);
            Colors(bank);
            fitted.quality=SkinQuality.Bone2;
            fitted.receiveShadows=true;
            fitted.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.On;
            fitted.lightProbeUsage=UnityEngine.Rendering.LightProbeUsage.BlendProbes;
            fitted.probeAnchor=chest;
            initialized=true;Pose();return true;
        }
        // Hide only model layers that our skin replaces. Never touch native gloves,
        // weapons, animators, collider geometry or persistent equipment data.
        bool FindLayers(){
            nextRefresh=Time.time+2.5f;
            originals.RemoveAll(x=>!x);
            foreach(var r in unit.GetComponentsInChildren<SkinnedMeshRenderer>(true)){
                if(!r||!r.sharedMesh||r==fitted||originals.Contains(r)||r.forceRenderingOff)continue;
                string l=r.name.ToLowerInvariant();
                if(l=="body" || l=="bodyskin" || l=="feet" || l=="feet_a" || l=="head" || l=="head_a" ||
                   l=="eyes" || l=="lashes" || l=="cloth" || l=="gearbikerhead" || l.StartsWith("hair_") || l.StartsWith("beard_")){
                    if(!r.rootBone || (r.rootBone!=src[5] && !r.rootBone.IsChildOf(src[5]) && r.rootBone!=src[5].parent))continue;
                    originals.Add(r);
                    if(shown)r.forceRenderingOff=true;
                }
            }
            return originals.Count>0;
        }
        internal void Detail(float distanceSq,float switchAt) {
            // Hysteresis keeps one model active when a player hovers at the boundary.
            if(!fitted || far==null)return;
            float at=switchAt*(reduced?.89f:1.11f);
            bool useFar=distanceSq>at*at;
            if(useFar==reduced)return;
            reduced=useFar;
            fitted.sharedMesh=(useFar?far:near).Mesh;
            fitted.sharedMaterials=useFar?farColors:nearColors;
            fitted.localBounds=new Bounds(Vector3.zero,new Vector3(2.95f,3.10f,2.95f));
        }
        public void Show(bool value) {
            if(value && full && Time.time>=nextRefresh && !FindLayers())value=false;
            if(value==shown)return;
            shown=value;
            if(fitted)fitted.gameObject.SetActive(value);
            foreach(var r in originals)if(r)r.forceRenderingOff=value;
        }
        public bool Visible(){
            if(!unit || unit.emodel==null)return false;
            if(unit.AttachedToEntity is EntityRedMileTruck || unit.emodel.visible)return true;
            foreach(var r in originals)if(r && r.enabled && r.gameObject.activeInHierarchy)return true;
            return false;
        }
        void Arm(int i,int b,Vector3 outward,float basis) {
            Vector3 down=src[b].position-src[i].position;
            float len=down.magnitude;
            if(len<.08f || len>.52f)return;
            down/=len;
            Vector3 face=Vector3.ProjectOnPlane(outward,down);
            if(face.sqrMagnitude<.00001f)face=Vector3.ProjectOnPlane(src[i].forward,down);
            if(face.sqrMagnitude<.00001f)return;
            anchor[i].rotation=Quaternion.LookRotation(face,-down);
            float size=Mathf.Clamp(len/basis,.75f,1.24f)/Mathf.Max(.01f,Mathf.Abs(src[i].lossyScale.x));
            anchor[i].localScale=Vector3.one*size;
        }
        internal void Pose(){
            Vector3 right=src[1].position-src[0].position,axis=chest.position-spine.position;
            if(axis.sqrMagnitude<.001f || right.sqrMagnitude<.003f)return;
            Vector3 up=axis.normalized,forward=Vector3.Cross(right,up).normalized;
            Arm(0,6,-right+up*.1f+forward*.134f,.28f);
            Arm(1,7,right+up*.1f+forward*.134f,.28f);
            Arm(6,15,src[6].forward,.27f);Arm(7,16,src[7].forward,.27f);
            if(forward.sqrMagnitude>.0001f)anchor[2].rotation=Quaternion.LookRotation(forward,up);
            anchor[2].localScale=Vector3.one*(Mathf.Clamp(axis.magnitude/.231f,.81f,1.19f)/Mathf.Max(.01f,Mathf.Abs(chest.lossyScale.x)));
        }
        void LateUpdate(){
            if(!shown || !initialized)return;
            if(!Matches(unit) || unit.IsDead() || unit.IsMarkedForUnload()){Show(false);return;}
            Pose();
        }
        void OnDisable(){Show(false);}
        public void Retire(){Show(false);enabled=false;Obj.Destroy(this);}
        void OnDestroy(){
            Show(false);
            if(fitted)Obj.Destroy(fitted.gameObject);
            for(int i=0;i<anchor.Length;i++)if(anchor[i] && anchor[i]!=src[i])Obj.Destroy(anchor[i].gameObject);
        }
    }
    internal sealed class Wardrobe {
        readonly Dictionary<int,RoadWear> dressed=new Dictionary<int,RoadWear>();
        readonly HashSet<int> within=new HashSet<int>();
        readonly List<int> gone=new List<int>();
        KitBank bank;
        IEnumerator loading;
        float next;
        bool unavailable,logged;
        public void Clear() {
            foreach(var c in dressed.Values)if(c)c.Retire();
            dressed.Clear();within.Clear();gone.Clear();
            (loading as IDisposable)?.Dispose();
            if(bank!=null)bank.Dispose();
            loading=null;bank=null;next=0;unavailable=false;logged=false;
        }
        internal static float SwitchAt(int viewportHeight,float fov,bool scoped) {
            // About 120 pixels from boots to helmet. Zoom uses the close-up
            // model all the way up to the visibility limit.
            if(scoped)return 130f;
            float height=Mathf.Clamp(viewportHeight,480,8640);
            float half=Mathf.Clamp(fov,10,130)*.5f*Mathf.Deg2Rad;
            return Mathf.Clamp(height*.92f/(120*Mathf.Tan(half)),12,118);
        }
        public void Update(World w,float t){
            Pennants.Follow();if(unavailable || t<next)return;
            var user=w.GetPrimaryPlayer();
            if(!user)return;
            if(bank==null){bank=new KitBank();loading=bank.Load();}
            if(loading!=null) {
                if(loading.MoveNext())return;
                loading=null;
            }
            // Resolution and aim affect rendering only. Always use world space for distance.
            var local=user as EntityPlayerLocal;
            var view=local?local.playerCamera:null;
            float threshold=SwitchAt(view?view.pixelHeight:Screen.height,view?view.fieldOfView:70f,local && local.isAimingScoped);
            next=t+.33f;within.Clear();Pennants.Refresh(w,user,bank);
            foreach(var ent in w.Entities.list){
                var e=ent as EntityAlive;
                if(!e || e.EntityClass==null || !bank.CanDress(e.EntityClass.entityClassName))continue;
                float sq=(e.position-user.position).sqrMagnitude;
                if(sq>126*126 || e.IsDead() || e.IsMarkedForUnload())continue;
                RoadWear c;
                if(!dressed.TryGetValue(e.entityId,out c) || !c || !c.Matches(e)) {
                    if(c)c.Retire();
                    dressed.Remove(e.entityId);
                    c=e.gameObject.AddComponent<RoadWear>();
                    if(!c.Equip(e,bank)){c.Retire();continue;}
                    dressed.Add(e.entityId,c);
                    if(!logged){Log.Out("[RedMile] character rig attached: "+e.EntityClass.entityClassName);logged=true;}
                }
                within.Add(e.entityId);
                c.Colors(bank);c.Detail(sq,threshold);
                c.Show(sq<120*120 && c.Visible());
            }
            gone.Clear();
            foreach(var pair in dressed)if(!within.Contains(pair.Key))gone.Add(pair.Key);
            foreach(int id in gone){
                var item=dressed[id];if(item)item.Retire();dressed.Remove(id);
            }
        }
        public void Disable(Exception e){
            Clear();unavailable=true;
            Log.Warning("[RedMile] custom wardrobe disabled for this world. Base outfits remain. "+e);
        }
    }
}
