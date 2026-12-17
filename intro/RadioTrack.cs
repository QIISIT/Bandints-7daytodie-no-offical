using System;
using System.IO;
using System.Text;
using UnityEngine;

namespace RedMile.Film {
    // The shipped WAV is 48 kHz PCM16 stereo. No web requests, codecs or
    // native plug-ins. Extra RIFF chunks (e.g. a writer's LIST) are skipped.
    internal static class RadioTrack {
        const int Rate=48000;
        internal static AudioClip Load(string filename) {
            if(!File.Exists(filename))return null;
            using(var file=File.OpenRead(filename))
            using(var br=new BinaryReader(file,Encoding.ASCII)){
                if(file.Length<44 || file.Length>8000000 || br.ReadUInt32()!=0x46464952)return null;
                long limit=br.ReadUInt32()+8L;
                if(limit>file.Length || br.ReadUInt32()!=0x45564157)return null;
                int channels=0,length=0;long start=0;
                while(file.Position<=limit-8){
                    uint name=br.ReadUInt32(),size=br.ReadUInt32();
                    long next=file.Position+size+(size&1);
                    if(next>limit)return null;
                    if(name==0x20746d66){
                        if(size<16 || br.ReadUInt16()!=1)return null;
                        channels=br.ReadUInt16();
                        if(channels!=2 || br.ReadUInt32()!=Rate || br.ReadUInt32()!=Rate*4 ||
                          br.ReadUInt16()!=4 || br.ReadUInt16()!=16)return null;
                    }else if(name==0x61746164){
                        length=(int)size;start=file.Position;
                    }
                    file.Position=next;
                }
                if(channels!=2 || length!=Rate*4*30 || start==0)return null;
                file.Position=start;
                var bytes=br.ReadBytes(length);
                if(bytes.Length!=length)return null;
                var samples=new float[length/2];
                for(int i=0,j=0;i<length;i+=2,j++)samples[j]=unchecked((short)(bytes[i]+256*bytes[i+1]))/32768f;
                var clip=AudioClip.Create("Red Mile 88.7",samples.Length/channels,channels,Rate,false);
                if(!clip)return null;
                if(clip.SetData(samples,0))return clip;
                UnityEngine.Object.Destroy(clip);return null;
            }
        }
    }
}
