using System.Collections.Generic;
using UnityEngine;

namespace RedMile {
    internal static partial class Story {
        // The rescuer and the operator split up. Keep one operator per room in
        // co-op. A second listener can use her radio while she is already out.
        // Reaching safety never depends on the state of a player-built door.
        sealed class Exit {
            public Fort Site;
            public EntityRedMileOperator Actor;
            public Vector3 Door,Field;
            public float Next,Leave,End;
            public bool Outside;
        }
        static readonly List<Exit> departures=new List<Exit>();
        static void Withdraw(World w,Fort f,Room room,float now){
            var a=room.Actor as EntityRedMileOperator;
            if(!a)return;
            Pose(a,false);
            var gate=f.At(new Vector3i(0,1,7+f.Style));
            var beyond=f.At(new Vector3i(0,0,32));
            if(w.GetChunkFromWorldPos(beyond.x,beyond.z)==null)return;
            int y=w.GetHeight(beyond.x,beyond.z);
            if(y<1 || y>=238 || w.IsWater(beyond.x,y+1,beyond.z))return;
            beyond.y=y+1;
            a.hasAI=true;
            room.Actor=null;room.Retry=now+28f;
            departures.Add(new Exit{Actor=a,Site=f,Door=Centre(gate),Field=Centre(beyond),Next=now+.6f,Leave=now+7f,End=now+28f});
        }
        static void Departures(World w,float now){
            for(int i=departures.Count-1;i>=0;i--){
                var run=departures[i];var a=run.Actor;
                if(!a || a.IsDead() || a.IsMarkedForUnload() || w.GetEntity(a.entityId)!=a){departures.RemoveAt(i);continue;}
                if(now>=run.End || (now>run.Leave && !w.GetClosestPlayer(a.position,24f,false))){
                    w.RemoveEntity(a.entityId,EnumRemoveEntityReason.Despawned);
                    departures.RemoveAt(i);continue;
                }
                if(now<run.Next)continue;
                run.Next=now+1.1f;
                if((a.position-run.Door).sqrMagnitude<2.5f*2.5f || now>run.Leave)run.Outside=true;
                var goal=run.Outside?run.Field:run.Door;
                var nav=a.getNavigator();
                if(nav==null || nav.isPlanningPath() || (a.position-goal).sqrMagnitude<4)continue;
                a.SetLookPosition(goal+Vector3.up);
                a.FindPath(goal,3.6f,false,null);
            }
        }
    }
}
