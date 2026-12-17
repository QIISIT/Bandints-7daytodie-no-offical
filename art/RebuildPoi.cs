// Authoring helper. Compile separately in a local editor mod, call once for each kind (0..2).
// Inputs are our Forts/Post*.rmf plans. The game's editor writes to LocalPrefabs/POIs.
// The shipped mod never invokes this exporter.
using System;
using System.IO;

namespace RedMile.Artist {
    public static class RebuildPoi {
        static BlockValue BlockOf(string name,int yaw=0) {
            var block=Block.GetBlockValue(name);
            if(block.isair)throw new InvalidDataException("Missing "+name);
            block.rotation=(byte)yaw;
            return block;
        }
        public static bool Export(string root,int kind) {
            if(kind<0 || kind>2)throw new ArgumentOutOfRangeException("kind");
            const int size=25,half=size/2;
            int radius=7+kind;
            var p=new Prefab(new Vector3i(size,18,size));
            p.bCopyAirBlocks=true;
            p.bAllowDecorations=false;
            p.yOffset=-1;
            p.rotationToFaceNorth=0;
            for(int x=0;x<size;x++)for(int z=0;z<size;z++) {
                int dx=Math.Abs(x-half),dz=Math.Abs(z-half);
                p.SetBlock(x,0,z,BlockOf("terrGravel"));
                p.SetDensity(x,0,z,-127);
                if(dx<=radius && dz<=radius) {
                    for(int j=1;j<=2;j++)p.SetBlock(x,j,z,BlockOf("rmBeam"));
                }else if(dz>radius && dz<=radius+3 && dx<=1) {
                    int top=4-(dz-radius);
                    for(int j=1;j<top;j++)p.SetBlock(x,j,z,BlockOf("rmBraced"));
                    p.SetBlock(x,top,z,BlockOf("rmFlight",z<half?2:0));
                }
            }
            foreach(string line in File.ReadAllLines(Path.Combine(root,"Forts","Post"+kind+".rmf"))) {
                var col=line.Split(' ');
                if(col[0]!="B")continue;
                int x=half+int.Parse(col[1]),y=3+int.Parse(col[2]),z=half+int.Parse(col[3]);
                if(x<0 || x>=size || y<3 || y>=18 || z<0 || z>=size)throw new InvalidDataException("Outside envelope");
                p.SetBlock(x,y,z,BlockOf(col[4],int.Parse(col[5])));
            }
            var dest=Prefab.LocationForNewPrefab("rm_station_0"+(kind+1),"POIs");
            return Prefab.CanSaveIn(dest) && p.Save(dest,true);
        }
    }
}
