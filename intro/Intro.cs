using System;
using System.IO;
using System.Reflection;
using UnityEngine;
using UnityEngine.Video;

[assembly: AssemblyTitle("Red Mile Intro")]
[assembly: AssemblyVersion("0.10.0.0")]
[assembly: AssemblyDescription("Optional fan-made menu film")]

namespace RedMile.Film {
    // Independent of the gameplay DLL. Never edits the game's menu assets or the save.
    public sealed class Intro : IModApi {
        bool attempted;
        string movie;
        Screening active;
        public void InitMod(Mod mod){
            if(GameManager.IsDedicatedServer || Application.isBatchMode) return;
            movie=Path.Combine(mod.Path,"RedMile.webm");
            ModEvents.MainMenuOpened.RegisterHandler(AtMenu);
            ModEvents.GameStarting.RegisterHandler(Begin);
            ModEvents.GameShutdown.RegisterHandler(Exit);
        }
        void Begin(ref ModEvents.SGameStartingData data){if(active) active.Close();}
        void Exit(ref ModEvents.SGameShutdownData data){if(active) active.Close();}
        void AtMenu(ref ModEvents.SMainMenuOpenedData data){
            if(attempted || !data.FirstTimeOpen) return;
            attempted=true;
            if(!File.Exists(movie)){
                Log.Warning("[RedMileIntro] Missing RedMile.webm. Skipping film.");
                return;
            }
            var go=new GameObject("Red Mile • Screening");
            try{
                active=go.AddComponent<Screening>();
                active.StartMovie(Path.GetFullPath(movie));
            }catch(Exception e){
                UnityEngine.Object.Destroy(go);
                Log.Warning("[RedMileIntro] Skipping film. "+e.GetType().Name);
            }
        }
    }

    public sealed class Screening : MonoBehaviour {
        VideoPlayer player;
        AudioSource source;
        AudioClip clip;
        bool closed,playing,started,muted;
        float syncAt;
        int corrections;
        // Menu and music volume are independent of this dialogue. The lower of
        // the listener level and the user's master level wins, applied only once.
        void Gain(){
            float master=Mathf.Clamp01(GamePrefs.GetFloat(EnumGamePrefs.OptionsOverallAudioVolumeLevel));
            float listener=Mathf.Clamp01(AudioListener.volume);
            source.volume=listener>.0001f?Mathf.Clamp01(master/listener):0f;
            source.mute=muted || master<=0 || listener<=0;
        }
        float deadline;
        GUIStyle hint;
        int lastHeight=-1;
        public void StartMovie(string localFile){
            source=gameObject.AddComponent<AudioSource>();
            source.playOnAwake=false;
            source.spatialBlend=0f;
            source.loop=false;
            source.ignoreListenerPause=true;
            source.bypassReverbZones=true;
            source.priority=1;
            Gain();
            try{clip=RadioTrack.Load(Path.Combine(Path.GetDirectoryName(localFile),"88.7.wav"));}
            catch(Exception ex){Log.Warning("[RedMileIntro] Soundtrack fallback: "+ex.GetType().Name);}
            player=gameObject.AddComponent<VideoPlayer>();
            player.playOnAwake=false;
            player.isLooping=false;
            player.waitForFirstFrame=true;
            player.skipOnDrop=true;
            player.renderMode=VideoRenderMode.APIOnly;
            player.source=VideoSource.Url;
            player.url=new Uri(localFile).AbsoluteUri;
            if(clip){
                source.clip=clip;
                player.audioOutputMode=VideoAudioOutputMode.None;
            }else{
                player.audioOutputMode=VideoAudioOutputMode.AudioSource;
                player.controlledAudioTrackCount=1;
                player.SetTargetAudioSource(0,source);
            }
            Log.Out("[RedMileIntro] 88.7 • audio "+(clip?"PCM stereo":"embedded fallback"));
            player.prepareCompleted+=Play;
            player.loopPointReached+=End;
            player.errorReceived+=Error;
            deadline=Time.realtimeSinceStartup+8f;
            player.Prepare();
        }
        void Play(VideoPlayer sender){
            if(closed) return;
            deadline=Time.realtimeSinceStartup+35f;
            playing=true;
            sender.Play();
        }
        void End(VideoPlayer sender){Close();}
        void Error(VideoPlayer sender,string reason){
            Log.Warning("[RedMileIntro] Local playback unavailable. Returning to the menu.");
            Close();
        }
        void Update(){
            if(closed)return;
            float now=Time.realtimeSinceStartup;
            if(!player || GameManager.Instance==null || (!GameManager.IsDedicatedServer && GameManager.Instance.World!=null) ||
               now>deadline){Close();return;}
            if(!playing || !source)return;
            Gain();
            if(!clip || player.frame<0 || !player.texture || now<syncAt)return;
            syncAt=now+.4f;
            double time=player.time;
            if(double.IsNaN(time) || time<0 || time>=clip.length-.08f)return;
            int desired=(int)(time*clip.frequency);
            if(!started){
                started=true;
                source.timeSamples=desired;
                source.Play();
                return;
            }
            // A single seek after a stall is less audible than resampling every frame.
            if(source.isPlaying && Math.Abs(source.timeSamples-desired)>clip.frequency*.16f){
                source.timeSamples=desired;corrections++;
            }
        }
        public void Close(){
            if(closed)return;
            closed=true;
            if(source)source.Stop();
            if(player)player.Stop();
            if(playing)Log.Out("[RedMileIntro] End • PCM started="+started+" resync="+corrections);
            enabled=false;
            Destroy(gameObject);
        }
        void OnDestroy(){
            closed=true;
            if(player){
                player.prepareCompleted-=Play;
                player.loopPointReached-=End;
                player.errorReceived-=Error;
                player.Stop();
            }
            if(source){source.Stop();source.clip=null;}
            if(clip)Destroy(clip);
        }
        void OnGUI(){
            if(closed || !player)return;
            Event ev=Event.current;
            if(ev.type==EventType.KeyDown && ev.keyCode==KeyCode.M){
                muted=!muted;if(source)Gain();ev.Use();return;
            }
            if(ev.type==EventType.MouseDown || (ev.type==EventType.KeyDown &&
               (ev.keyCode==KeyCode.Escape || ev.keyCode==KeyCode.Space || ev.keyCode==KeyCode.Return))){
                ev.Use();
                Close();
                return;
            }
            if(ev.type!=EventType.Repaint)return;
            // Fit a 16:9 image without stretching, including high-DPI and ultrawide displays.
            int w=Screen.width,h=Screen.height;
            int previousDepth=GUI.depth;
            var previousColor=GUI.color;
            var previousMatrix=GUI.matrix;
            try{
                GUI.matrix=Matrix4x4.identity;
                GUI.depth=-9000;
                var rect=new Rect(0,0,w,h);
                GUI.color=Color.black;
                GUI.DrawTexture(rect,Texture2D.whiteTexture);
                GUI.color=Color.white;
                if(playing && player.texture)
                    GUI.DrawTexture(rect,player.texture,ScaleMode.ScaleToFit,false,16f/9f);
                if(hint==null || lastHeight!=h){
                    lastHeight=h;
                    hint=new GUIStyle(GUI.skin.label);
                    hint.alignment=TextAnchor.MiddleCenter;
                    hint.fontSize=Mathf.Clamp(Mathf.RoundToInt(h/58f),14,56);
                    hint.normal.textColor=Color.white;
                }
                var area=new Rect(w-hint.fontSize*18.6f,h-hint.fontSize*3.6f,
                                  hint.fontSize*17f,hint.fontSize*2.1f);
                GUI.color=new Color(0,0,0,.56f);
                GUI.DrawTexture(area,Texture2D.whiteTexture);
                GUI.color=Color.white;
                GUI.Label(area,muted?"M  /  OFF       ESC   /   SPACE    ›":"M  /  ON       ESC   /   SPACE    ›",hint);
            }finally{
                GUI.color=previousColor;
                GUI.depth=previousDepth;
                GUI.matrix=previousMatrix;
            }
        }
    }
}
