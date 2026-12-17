using System;
using UnityEngine;

namespace RedMile {
    internal static partial class Story {
        const string Job="rmrepeat";
        static EntityPlayerLocal owner;
        static NavObject signal;
        static float retry;
        static int shownStage,shownPost,shownMode,shownHold;
        static bool full,seenJob;
        static string L(string key){return Localization.Get(key);}
        static void Tell(string text,float time=6f){GameManager.ShowTooltip(owner,text,true,false,time);}
        static bool Marked(){
            return signal!=null && NavObjectManager.HasInstance && signal.NavObjectClass!=null &&
                signal.NavObjectClass.NavObjectClassName=="rmRadaSignal" && NavObjectManager.Instance.NavObjectList.Contains(signal);
        }
        static void Unmark(){
            if(Marked())NavObjectManager.Instance.UnRegisterNavObject(signal);
            signal=null;
        }
        static void ResetReceiver(){
            owner=null;retry=0;full=seenJob=false;shownPost=shownStage=shownMode=shownHold=0;
            Unmark();
        }
        static void Mark(Vector3 pos){
            if(!NavObjectManager.HasInstance)return;
            if(Marked() && signal.IsTrackedPosition(pos))return;
            Unmark();
            signal=NavObjectManager.Instance.RegisterNavObject("rmRadaSignal",pos);
            if(signal==null)return;
            signal.name=signal.localizedName=L("rmRadaSignal");
            signal.IsActive=true;
        }
        // The owning client is the game's inventory writer. Never add to a
        // dedicated server's replica, drop a failed delivery, or mark it paid.
        internal static bool Deliver(EntityPlayer p,bool reward){
            if(!p || p.Buffs==null)return false;
            string receipt=reward?Paid:Letter;
            if(Get(p,receipt)>0)return true;
            if(reward && Get(p,Stage)!=Safe)return false;
            if(p.bag==null || p.inventory==null || p.bag.isReading || p.inventory.isReading)return false;
            var item=ItemClass.GetItem(reward?"rmCache":"rmLetter");
            if(item==null || item.IsEmpty())return false;
            if(!reward && (Get(p,Read)>0 || p.bag.GetItemCount(item)>0 || p.inventory.GetItemCount(item)>0)){
                Set(p,receipt,1);return true;
            }
            var one=new ItemStack(item,1);
            if(!p.bag.CanTakeItem(one) || !p.bag.AddItem(one))return false;
            Set(p,receipt,1);
            if(p is EntityPlayerLocal)GameManager.Instance.LocalPlayerInventoryChanged();
            return true;
        }
        static void Package(bool reward,float now){
            if(now<retry)return;
            if(Deliver(owner,reward)){
                retry=0;full=false;Tell(L(reward?"rmRadaWon":"rmLetterArrived"),8);
            }else{
                if(!full)Tell(L(reward?"rmRadaFull":"rmLetterFull"));
                full=true;retry=now+3;
            }
        }
        // BuffSDX has no periodic update. On load a milestone can already be
        // present before its objective subscribes to the player's buff events.
        static void RefreshJournal(Quest job,int stage){
            if(job==null || job.CurrentState!=Quest.QuestState.InProgress || job.CurrentPhase>=stage)return;
            foreach(var goal in job.Objectives){
                if(goal.Phase!=job.CurrentPhase || goal.Complete || goal.ObjectiveState!=BaseObjective.ObjectiveStates.InProgress)continue;
                goal.Refresh();return;
            }
        }
        static void Receive(EntityPlayerLocal p,float now){
            if(!Available(p)||p.PlayerUI==null||p.SpawnedTicks<40||p.QuestJournal==null)return;
            if(owner!=p){ResetReceiver();owner=p;}
            int stage=Get(p,Stage);
            var job=p.QuestJournal.FindActiveQuest(Job);
            if(Get(p,Paid)>0){if(signal!=null)Unmark();RefreshJournal(job,stage);return;}
            if(job!=null && !seenJob){
                seenJob=true;
                Set(p,Letter,1);
                p.Buffs.SetCustomVar(Read,1,true,CVarOperation.set,true);
            }
            if(job==null && seenJob && stage<Released){
                // Honour cancelling the entry in the journal. The stored post
                // stays available for a voluntary restart from the transcript.
                seenJob=false;Set(p,Read,0);Unmark();shownStage=0;
                Tell(L("rmRadaPaused"));return;
            }
            if(Get(p,Read)==0){
                if(Get(p,Letter)==0)Package(false,now);
                return;
            }
            // A lost letter can be read from the transcript, without issuing
            // another item. The normal item path uses the game's quest offer.
            if(Get(p,"rmRadaBackup")>0){
                Set(p,"rmRadaBackup",0);
                if(job==null && !p.QuestJournal.FindCompletedQuest(Job)){
                    var entry=QuestClass.CreateQuest(Job);
                    if(entry!=null)p.QuestJournal.AddQuest(entry,Quest.QuestSource.QuestSystem);
                }
            }
            if(stage>=Released){
                if(signal!=null)Unmark();
                if(!p.Buffs.HasBuff("rmRadaFree"))p.Buffs.AddBuff("rmRadaFree");
                if(stage==Safe){
                    if(!p.Buffs.HasBuff("rmRadaSafe"))p.Buffs.AddBuff("rmRadaSafe");
                    if(shownStage!=Safe){
                        shownStage=Safe;
                        for(int i=0;i<3;i++)Audio.Manager.PlayInsidePlayerHead("buttonclick",p.entityId,i*.31f,false,false);
                    }
                    Package(true,now);
                }else if(shownStage!=Released)Tell(L("rmRadaExit"),8);
                shownStage=stage;RefreshJournal(job,stage);return;
            }
            if(stage!=Search)return;
            int post=Get(p,Post);
            if(shownPost!=post || shownStage!=stage){
                shownStage=stage;shownPost=post;shownMode=shownHold=0;
                Tell(Route(p)+(post>0?" • "+L("rmRadaRepeat"):""),8);
            }
            if(post<=0){if(signal!=null)Unmark();return;}
            Vector3 pos=Destination(p);
            if(pos.y<=1)return;
            Mark(pos);
            int mode=Get(p,Mode),hold=Get(p,Hold);
            if(Range(p.position,pos)>20*20)shownMode=0;
            else if(hold>0 && hold!=shownHold)Tell(string.Format(L("rmRadaCut"),hold),1.25f);
            else if(mode!=0 && (mode!=shownMode || (hold==0 && shownHold>0))){
                Tell(Approach(mode),7);shownMode=mode;
            }
            shownHold=hold;
        }
        static string Approach(int mode){return L(mode==4?"rmRadaAlly":mode==3?"rmRadaBackupHint":mode==2?"rmRadaClear":"rmRadaQuiet");}
        static string Route(EntityPlayer p){
            int post=Get(p,Post);
            if(post<0)return L("rmRadaOff");
            if(post==0){
                if(p.IsSafeZoneActive())return L("rmScanSafe");
                if(p.AttachedToEntity || (p.world is World world && world.IsWithinTraderArea(WorldGrid.At(p.position))))return L("rmScanShelter");
                return L("rmRadaScan");
            }
            int style=Get(p,Kind);
            string name=L("rmPost"+style)+" / "+Team.Title(Get(p,Side)-1);
            string coord="X "+Get(p,X)+"   Z "+Get(p,Z);
            int distance=Mathf.RoundToInt(Mathf.Sqrt(Range(p.position,Destination(p))));
            return string.Format(L(style==2?"rmRadaPost":"rmRadaMoved"),name,coord,distance);
        }
        public static string Command(World w,EntityPlayer p,string[] args){
            if(args!=null && args.Length>0 && string.Equals(args[0],"letter",StringComparison.OrdinalIgnoreCase))
                return L("rmRepeatOffer").Replace("\\n"," ").Replace("\n"," ")+"  "+L("rmRadaRepeat");
            if(!p || p.Buffs==null || p.world!=w || w.IsRemote())return L("rmRadaPlayer");
            if(Get(p,Paid)>0)return L("rmRadaDone");
            if(Get(p,Stage)==Safe)return L("rmRadaFull");
            if(Get(p,Stage)==Released)return L("rmRadaExit");
            if(Get(p,Read)==0){
                if(args==null || args.Length!=2 || !string.Equals(args[1],"start",StringComparison.OrdinalIgnoreCase) || Get(p,Letter)==0)
                    return L(Get(p,Letter)>0?"rmRadaUnread":"rmLetterFull");
                Set(p,"rmRadaBackup",1);Set(p,Read,1);
                return L("rmRadaStart");
            }
            return Route(p)+(Get(p,Post)>0?"  "+Approach(Get(p,Mode)):"");
        }
    }
}
