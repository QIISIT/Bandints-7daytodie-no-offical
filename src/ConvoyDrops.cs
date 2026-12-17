using System;
using System.Collections.Generic;
using UnityEngine;
using static RedMile.PatrolRoutes;

namespace RedMile {
    internal static partial class Convoys {
        // Only the vanilla director can nominate a crate. No writes to its
        // cache, observer, entity, bag or map marker are needed.
        sealed class Call {
            public EntitySupplyCrate Crate;
            public Patrol Existing;
            public Vector3 At;
            public int Side;
            public float Ready;
            public bool Manual;
        }
        static readonly List<Call> waiting=new List<Call>();
        static readonly HashSet<int> decided=new HashSet<int>();
        static int sent,perimeters,secured,rescued,cursor;
        static void CancelDrops(){waiting.Clear();}
        static void ClearDrops(){
            CancelDrops();decided.Clear();
            sent=perimeters=secured=rescued=cursor=0;
        }
        static bool Intact(World w,EntitySupplyCrate c){
            return c && !c.IsDead() && !c.IsMarkedForUnload() && w.GetEntity(c.entityId)==c &&
                c.bag!=null && !c.bag.Touched;
        }
        static bool Landed(EntitySupplyCrate c){
            return c.onGround || c.wasOnGround;
        }
        static AIDirectorAirDropComponent Director(World w){
            var a=w.GetAIDirector();
            return a==null?null:a.GetComponent<AIDirectorAirDropComponent>();
        }
        static EntityPlayer Observer(World w,Vector3 at,bool manual){
            float best=125*125;
            EntityPlayer closest=null;
            foreach(var p in w.Players.list){
                if(!Eligible(p,manual) || w.IsWithinTraderArea(WorldGrid.At(p.position)))continue;
                float sq=Flat(p.position-at).sqrMagnitude;
                if(sq>=best)continue;
                best=sq;closest=p;
            }
            return closest;
        }
        static Patrol Detour(Vector3 at,int side){
            Patrol nearest=null;
            float best=94*94;
            foreach(var g in active){
                if((side>=0 && g.Side!=side) || !g.Available(at))continue;
                float d=Flat(at-g.Position).sqrMagnitude;
                if(d<best){best=d;nearest=g;}
            }
            return nearest;
        }
        static Call Reserve(World w,EntitySupplyCrate c,bool manual){
            var existing=Detour(c.position,-1);
            int side=existing!=null?existing.Side:Side();
            var call=new Call{Crate=c,Existing=existing,At=c.position,Ready=Time.time+(manual?0:12),Side=side,Manual=manual};
            if(!manual || !Landed(c))Radio(w,side,c.position,"rmDropWatching",150);
            return call;
        }
        static bool Dispatch(World w,Call request,EntityPlayer p,out string result){
            var crate=request.Crate;
            if(!Intact(w,crate) || !Landed(crate) || !Allowed(w,crate.position,5) || w.IsWater(crate.position)){
                result="Crate unavailable or protected";return false;
            }
            var g=request.Existing??Detour(crate.position,request.Side);
            if(g!=null){
                if(!active.Contains(g) || !g.Available(crate.position)){
                    result="Patrol already engaged";return false;
                }
                g.Divert(crate,Time.time);
                Radio(w,g.Side,crate.position,"rmDropRush",150f);
                result=g.Describe();
            }else{
                foreach(var other in active)if(other.Side==request.Side && Flat(other.Position-crate.position).sqrMagnitude<94*94){
                    result="Nearby patrol is committed";return false;
                }
                if(!Spawn(w,p,request.Side,true,false,crate,out result))return false;
            }
            sent++;return true;
        }
        static void CheckDrops(World w,float t){
            for(int i=waiting.Count-1;i>=0;i--){
                var call=waiting[i];
                var c=call.Crate;
                if(!Intact(w,c) || t-call.Ready>125f){
                    waiting.RemoveAt(i);
                    Radio(w,call.Side,call.At,"rmDropGoneEarly",145f);
                    continue;
                }
                if(t<call.Ready || !Landed(c))continue;
                var observer=Observer(w,c.position,call.Manual);
                if(!observer)continue;
                string result;
                waiting.RemoveAt(i);
                if(!Dispatch(w,call,observer,out result))Radio(w,call.Side,c.position,"rmDropGoneEarly",145f);
                break;
            }
            if(waiting.Count>=2)return;
            var director=Director(w);
            if(director==null || director.supplyCrates==null)return;
            var list=director.supplyCrates;
            // A large world can contain many abandoned entries. Bound the
            // work per scan and never load a chunk to look at a remote crate.
            for(int i=0;i<Math.Min(48,list.Count);i++){
                if(cursor>=list.Count)cursor=0;
                int id=list[cursor++].entityId;
                if(decided.Contains(id))continue;
                var c=w.GetEntity(id) as EntitySupplyCrate;
                if(!Intact(w,c) || (Landed(c) && !c.isSmokeOn) || !Observer(w,c.position,false))continue;
                decided.Add(id);
                if(rng.Next(100)>=chance)continue;
                waiting.Add(Reserve(w,c,false));
                break;
            }
        }
        static string DropStatus(World w){
            int count=0;
            var director=Director(w);
            if(director!=null && director.supplyCrates!=null)
                foreach(var item in director.supplyCrates)
                    if(Intact(w,w.GetEntity(item.entityId) as EntitySupplyCrate))count++;
            return "intact loaded crates "+count+" | chance "+chance+"% | waiting "+waiting.Count+
                " | sent "+sent+" | perimeter "+perimeters+" | crew defeated "+secured+" | opened or gone "+rescued;
        }
        static string Intercept(World w,EntityPlayer p){
            if(chance<=0)return "RMDropChance disabled";
            var director=Director(w);
            EntitySupplyCrate near=null;
            float best=125*125;
            if(director!=null && director.supplyCrates!=null){
                foreach(var item in director.supplyCrates){
                    var c=w.GetEntity(item.entityId) as EntitySupplyCrate;
                    if(!Intact(w,c))continue;
                    float d=Flat(p.position-c.position).sqrMagnitude;
                    if(d<best){best=d;near=c;}
                }
            }
            if(!near)return "No intact vanilla supply crate loaded within 125 m";
            foreach(var g in active)if(g.DropId==near.entityId)return "Already assigned to "+g.Describe();
            Call request=null;
            for(int i=waiting.Count-1;i>=0;i--)if(waiting[i].Crate==near){
                request=waiting[i];waiting.RemoveAt(i);break;
            }
            decided.Add(near.entityId);
            if(request==null)request=Reserve(w,near,true);
            if(!Landed(near)){
                request.Ready=Time.time;request.Manual=true;
                waiting.Add(request);
                return "Watching real parachute #"+near.entityId;
            }
            string result;
            Dispatch(w,request,p,out result);
            return result;
        }
    }
}
