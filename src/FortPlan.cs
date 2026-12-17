using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace RedMile {
    // The surveyed rectangle includes both staircases. Every eventual change is
    // air -> block. Existing terrain, crops, trees and structures are never dug up.
    internal sealed class FortPlan {
        public struct Cell { public Vector3i P; public BlockValue Kind; public string Id; }
        public struct Watch { public Vector3i P; public string Role; public int From; }
        public readonly List<Cell> Blocks=new List<Cell>();
        public readonly List<Watch> Guards=new List<Watch>();
        public int Radius,Height;
        public readonly int Design;
        static void Require(bool valid){if(!valid)throw new InvalidDataException("Invalid Red Mile fort plan");}
        public static BlockValue Value(string id,int yaw=0){
            var b=Block.GetBlockByName(id);
            if(b==null || b.isMultiBlock)throw new InvalidDataException("Unsupported fort block "+id);
            var k=Block.GetBlockValue(id);k.rotation=(byte)yaw;
            Require(!k.isair && !k.ischild);return k;
        }
        public FortPlan(int which){
            Design=which;Require(which>=0 && which<3);
            int seen=0;var index=new HashSet<Vector3i>();
            string src=Path.Combine(Entry.Root,"Forts","Post"+which+".rmf");
            Require(new FileInfo(src).Length<131072);
            foreach(string row in File.ReadAllLines(src)){
                var col=row.Split(' ');
                if(seen++==0) {
                    Require(col.Length==2 && col[0]=="RMF1");
                    Radius=int.Parse(col[1]);Require(Radius==7+which);continue;
                }
                Require(col.Length==6 && seen<=1200);
                var p=new Vector3i(int.Parse(col[1]),int.Parse(col[2]),int.Parse(col[3]));
                int k=int.Parse(col[5]);
                Require(Math.Abs(p.x)<=Radius && Math.Abs(p.z)<=Radius && p.y>=0 && p.y<=14);
                if(col[0]=="B"){
                    Require(k>=0 && k<=3 && index.Add(p));
                    Blocks.Add(new Cell{P=p,Kind=Value(col[4],k),Id=col[4]});
                    Height=Math.Max(Height,p.y);
                } else {
                    Require(col[0]=="G" && k>=0 && k<=5 && Fighter.Classify(col[4])!=Role.None);
                    Guards.Add(new Watch{P=p,Role=col[4],From=k});
                }
            }
            Require(Blocks.Count>225 && Guards.Count==which+5);
            foreach(var g in Guards)Require(!index.Contains(g.P) && index.Contains(g.P+new Vector3i(0,-1,0)));
        }
        static readonly HashSet<string> natural=new HashSet<string>{
            "terrForestGround","terrBurntForestGround","terrDesertGround","terrSand","terrSnow","terrSandStone","terrStone",
            "terrDirt","terrTopSoil","terrDestroyedStone","terrGravel","terrOreIron","terrOrePotassiumNitrate","terrOreCoal","terrOreLead","terrOreOilDeposit"
        };
        static bool Shrub(BlockValue b) {
            if(b.ischild || b.Block.isMultiBlock)return false;
            var n=b.Block.GetBlockName();
            return n=="treeShortGrass" || n=="treeTallGrassDiagonal"|| n=="treeForestGrassDiagonal" || n=="treeGreenBrownGrassDiagonal"
                || n=="treeSnowyGrassDiagonal" || n=="treeBrownGrassDiagonal" || n=="plantShrub" || n=="plantShrubDead"
                || n=="treeDesertShrub" || n=="treeDeadPineLeaf" || n=="treeAzalea" || n=="decoCowSkull"
                || n.StartsWith("resourceRock0") || n.StartsWith("rock0") || n.StartsWith("mushroomBiome") || n.StartsWith("emberPileDeco")
                || n=="plantedYucca3Harvest" || n=="plantedAloe3Harvest" || n=="plantedGoldenrod3Harvest" || n=="plantedCotton3Harvest"
                || n=="plantedChrysanthemum3Harvest" || n=="plantedSnowberry3Harvest";
        }
        static bool In(Vector3i pos,int x,int z,int dist){
            return Math.Abs(pos.x-x)<=dist && Math.Abs(pos.z-z)<=dist;
        }
        public static bool Protected(World w,int x,int z,int R,int allySide=-1){
            var list=GameManager.Instance.GetPersistentPlayerList();
            if(list==null)return true;
            int buffer=R+7;
            int claim=buffer+Math.Max(4,GamePrefs.GetInt(EnumGamePrefs.LandClaimSize)/2);
            int bed=buffer+Math.Max(12,GamePrefs.GetInt(EnumGamePrefs.BedrollDeadZoneSize));
            foreach(var pp in list.Players.Values){
                if(pp==null)continue;
                // An online member can sleep at their own existing post.
                // A survey for NEW construction never passes a side.
                if(allySide>=0 && pp.EntityId>0 && Team.IsAlly(w.GetEntity(pp.EntityId) as EntityPlayer,allySide))continue;
                if(pp.HasBedrollPos && In(pp.BedrollPos,x,z,bed))return true;
                var claims=pp.GetLandProtectionBlocks();
                if(claims!=null) foreach(var pos in claims)if(In(pos,x,z,claim))return true;
            }
            return false;
        }
        public static bool Loaded(World w,int x,int z,int R){
            for(int cx=(x-R)>>4;cx<=(x+R)>>4;cx++)
                for(int cz=(z-R)>>4;cz<=(z+R)>>4;cz++)
                    if(w.GetChunkFromWorldPos(cx*16,cz*16)==null)return false;
            return true;
        }
        public int Survey(World w,int x,int z,out int deck) {
            deck=0;int R=Radius,outer=R+5;
            if(!Loaded(w,x,z,outer))return 1;
            var center=new Vector3(x,w.GetTerrainHeight(x,z)+1,z);
            if(!w.IsPositionInBounds(center) || w.IsPositionRadiated(center) || center.y<8 || center.y>228)return 2;
            if(w.IsWithinTraderPlacingProtection(new Bounds(center,new Vector3(2*outer+10,44,2*outer+10)))||
                w.IsPositionWithinPOI(center,outer+4) || w.isPositionInRangeOfBedrolls(center) || Protected(w,x,z,outer))return 3;
            foreach(var p in w.Players.list)if(p && In(WorldGrid.At(p.position),x,z,outer+16))return 4;
            int lo=256,hi=0;
            for(int dx=-R;dx<=R;dx+=R)for(int dz=-R;dz<=R;dz+=R){
                int y=w.GetTerrainHeight(x+dx,z+dz);
                lo=Math.Min(lo,y);hi=Math.Max(hi,y);
                if(hi-lo>3||w.IsWater(x+dx,y+1,z+dz))return 5;
            }
            // Reject the entire site even if a non-natural block would merely
            // border an otherwise buildable deck. Scan below the surface too.
            for(int dx=-R-2;dx<=R+2;dx++)for(int dz=-outer;dz<=outer;dz++){
                if(Math.Abs(dx)>2 && Math.Abs(dz)>R+2)continue;
                int X=x+dx,Z=z+dz,y=w.GetTerrainHeight(X,Z);
                if(y<8 || y>228 || w.IsWater(X,y+1,Z))return 5;
                if(Math.Abs(dx)<=R && Math.Abs(dz)<=R){
                    lo=Math.Min(lo,y);hi=Math.Max(hi,y);if(hi-lo>3)return 5;
                }
                if(!natural.Contains(w.GetBlock(X,y,Z).Block.GetBlockName()))return 6;
                if(w.GetHeight(X,Z)>y+1)return 7;
                for(int q=1;q<=4;q++){
                    var b=w.GetBlock(X,y-q,Z);
                    if(!b.isTerrain || b.isair)return 8;
                }
                for(int q=1;q<=Height+7;q++){
                    var b=w.GetBlock(X,y+q,Z);
                    if(!b.isair && (q!=1 || !Shrub(b) || w.GetTileEntity(new Vector3i(X,y+q,Z))!=null))return 9;
                }
            }
            deck=hi+2;
            for(int flank=-1;flank<=1;flank+=2){
                int reach=100;
                for(int off=1;off<=5;off++){
                    int Z=z+flank*(R+off);
                    int ground=w.GetTerrainHeight(x,Z);
                    if(ground>deck-off+1)return 10;
                    if(ground>=deck-off-1){reach=off;break;}
                }
                if(reach>5)return 10;
            }
            return 0;
        }
        public bool Place(World w,Vector3i centre) {
            int y;
            if(Survey(w,centre.x,centre.z,out y)!=0 || centre.y!=y)return false;
            var edits=new List<BlockChangeInfo>(1600);
            int r=Radius;
            var foot=Value("rmBeam");var stair=Value("rmBraced");
            var north=Value("rmFlight",2);var south=Value("rmFlight",0);
            var bases=new HashSet<Vector3i>();
            // Pier posts go only in empty columns. Vegetation remains untouched
            // below the continuous deck. No air or block deletion is ever sent.
            for(int dx=-r;dx<=r;dx++)for(int dz=-r;dz<=r;dz++){
                int X=centre.x+dx,Z=centre.z+dz;
                int y0=w.GetTerrainHeight(X,Z)+1;
                if(!w.IsAir(X,y0,Z))continue;
                bases.Add(new Vector3i(dx,0,dz));
                for(int k=y0;k<y;k++)edits.Add(new BlockChangeInfo(new BlockValueRef(X,k,Z),foot,true));
            }
            // No broad unsupported overhangs even on patches of dense grass.
            for(int dx=-r;dx<=r;dx++)for(int dz=-r;dz<=r;dz++){
                bool ok=false;
                for(int a=-2;a<=2&&!ok;a++)for(int b=-2;b<=2&&!ok;b++)
                    if(Math.Abs(a)+Math.Abs(b)<=2&&bases.Contains(new Vector3i(dx+a,0,dz+b)))ok=true;
                if(!ok)return false;
            }
            for(int off=5;off>=1;off--)for(int side=-1;side<=1;side+=2)for(int dx=-1;dx<=1;dx++){
                int X=centre.x+dx,Z=centre.z+side*(r+off);
                int y0=w.GetTerrainHeight(X,Z)+1;
                int top=y+1-off;
                for(int k=y0;k<=top;k++)if(w.IsAir(X,k,Z)){
                    if(w.IsWater(X,k,Z) || w.GetTileEntity(new Vector3i(X,k,Z))!=null)return false;
                    var kind=k==top?(side<0?north:south):stair;
                    edits.Add(new BlockChangeInfo(new BlockValueRef(X,k,Z),kind,true));
                }
            }
            // Support columns, then all floor cells resting on them, before bridges and walls.
            for(int pass=0;pass<3;pass++)foreach(var c in Blocks){
                if((c.P.y==0?(bases.Contains(c.P)?0:1):2)!=pass)continue;
                var pos=centre+c.P;
                if(!w.GetBlock(pos).isair||w.GetTileEntity(pos)!=null||w.IsWater(pos))return false;
                edits.Add(new BlockChangeInfo(new BlockValueRef(pos),c.Kind,true));
            }
            var packet=new List<BlockChangeInfo>(112);
            foreach(var e in edits) {
                packet.Add(e);
                if(packet.Count==112){w.SetBlocksRPC(packet);packet=new List<BlockChangeInfo>(112);}
            }
            if(packet.Count>0)w.SetBlocksRPC(packet);
            // Seed the support graph in build order, before guards enter the site.
            var si=new StabilityInitializer(w);
            foreach(var e in edits){
                var at=e.blockValueRef.BlockPosition;
                if(w.GetStability(at)==0)si.BlockPlacedAt(at.x,at.y,at.z,e.blockValue);
            }
            Log.Out("[RedMile] built post "+Design+" at "+centre+" changes="+edits.Count+" piers="+bases.Count);
            return true;
        }
    }
}
