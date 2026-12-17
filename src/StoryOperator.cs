// A temporary non-combatant. Only the player’s progress survives chunk unloads.
public sealed class EntityRedMileOperator : EntityAlive {
    public override bool IsSavedToFile(){return false;}
    public override bool CanBePushed(){return false;}
    public override bool CanDamageEntity(int source){return false;}
    public override int DamageEntity(DamageSource damage,int strength,bool critical,float impulse){return 0;}
    public override void OnAddedToWorld(){
        base.OnAddedToWorld();
        hasAI=false;
        SetIgnoredByAI(true);
    }
    // The ordinary idle controller can clear the pose while the lock is held.
    public override void OnUpdateLive(){
        base.OnUpdateLive();
        if(!CrouchingLocked || isEntityRemote)return;
        if(!Crouching)Crouching=true;
        var avatar=emodel==null?null:emodel.avatarController;
        bool pose;
        if(avatar!=null && avatar.TryGetBool(AvatarController.isCrouchingHash,out pose) && !pose)
            avatar.SetCrouching(true);
    }
}
