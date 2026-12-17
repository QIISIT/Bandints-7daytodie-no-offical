using System;
using HarmonyLib;
using System.Runtime.CompilerServices;
using UnityEngine;

// XML resolves the class by its unqualified name. The native chassis owns
// suspension, steering, seat poses, sound, replication and wheel animation.
public sealed class EntityRedMileTruck : EntityVJeep {
    internal EntityAlive[] Crew;
    internal float Steering;
    float angle;
    public override void UpdateWheelsSteering(){
        if(!isEntityRemote && hasDriver && Crew!=null){
            angle=Mathf.MoveTowards(angle,Steering,90f*Time.fixedDeltaTime);
            wheelDir=angle;
        }
        base.UpdateWheelsSteering();
    }
    public override void Init(int type,EntityInstanceAssets assets,EModelInstanceAssets model){
        // Ask the engine to construct its 4x4 parts and item. Keep our distinct
        // entity class for subsequent spawns on clients. No shared XML edits.
        base.Init(EntityClass.FromString("vehicleTruck4x4"),assets,model);
        entityClass=type;
    }
    public override AttachedToEntitySlotInfo GetAttachedToInfo(int slot){
        var info=base.GetAttachedToInfo(slot);
        if(info!=null){
            info.bKeep3rdPersonModelVisible=true;
            info.bHolsterHeldItem=true;
        }
        return info;
    }
    public override int AttachEntityToSelf(Entity rider,int slot){
        if(!rider || rider is EntityPlayer)return Entity.cAttachSlotNone;
        if(world!=null && !world.IsRemote() && (Crew==null || slot<0 || slot>=Crew.Length || Crew[slot]!=rider))
            return Entity.cAttachSlotNone;
        return base.AttachEntityToSelf(rider,slot);
    }
    public override bool IsSavedToFile(){return false;}
    public override void HandleNavObject(){}
    public override void InitLocalActivationCommands(Action<EntityActivationCommand> add){}
    public override bool AllowActivationCommand(ReadOnlySpan<char> name,EntityPlayerLocal player){return false;}
    public override void OnEntityActivated(EntityActivationCommand command,EntityPlayerLocal player){}
    public override string GetActivationText(){return "";}
    public override void OnCollectServer(int playerId){}
    public override bool OnLockRequestServer(int playerId,PooledBinaryReader reader,ushort channel){return false;}
    // Keep normal rigid-body contact, but never give a patrol collision a
    // terrain damage budget or a vehicle-kill reward.
    public override float GetBlockDamageScale(bool terrain){return 0;}
    public override void OnCollisionForward(Transform source,Collision collision,bool staying){}
}

namespace RedMile {
    internal static class PatrolVehicles {
        internal static bool Ready {get;private set;}
        internal static bool TemporaryCrew {get;private set;}
        // A wild NPC can gain save eligibility after entering a seat.
        // Only the exact instances spawned here are transient. Weak keys
        // keep the rule valid through a late save without retaining actors.
        sealed class Ticket { public int Id; }
        static readonly ConditionalWeakTable<Entity,Ticket> tickets=new ConditionalWeakTable<Entity,Ticket>();
        public static void Temporary(EntityAlive e){
            tickets.Remove(e);
            tickets.Add(e,new Ticket{Id=e.entityId});
        }
        static void SaveCrew(Entity __instance,ref bool __result){
            Ticket ticket;
            if(__result && tickets.TryGetValue(__instance,out ticket) && ticket.Id==__instance.entityId)__result=false;
        }
        // Vehicles also have a separate save manager. Exclude only this
        // subclass, including while clients are reconstructing the world.
        static bool Track(EntityVehicle __0){return !(__0 is EntityRedMileTruck);}
        public static void Install(){
            if(Ready)return;
            try{
                var h=new Harmony("redmile.transient.vehicles");
                var npc=AccessTools.TypeByName("EntityAliveSDXV4");
                var save=AccessTools.DeclaredMethod(npc,nameof(Entity.IsSavedToFile));
                if(save==null)throw new MissingMethodException("NPC persistence hook");
                h.Patch(save,postfix:new HarmonyMethod(typeof(PatrolVehicles),nameof(SaveCrew)){priority=Priority.Last});
                TemporaryCrew=true;
                var check=new HarmonyMethod(typeof(PatrolVehicles),nameof(Track));
                h.Patch(AccessTools.Method(typeof(VehicleManager),nameof(VehicleManager.AddTrackedVehicle)),check);
                h.Patch(AccessTools.Method(typeof(VehicleManager),nameof(VehicleManager.RemoveTrackedVehicle)),check);
                Ready=true;
            }catch(Exception e){
                Log.Warning("[RedMile] Could not isolate patrol save data. "+e.Message);
            }
        }
    }
}
