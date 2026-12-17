"""Author optional far meshes from the same equations, including a content check
to ignore stale far meshes if the player has hand-edited either Blender export."""
import hashlib
import sys
from pathlib import Path
import gear,people
def bake(destination):
    ref=[]
    for name in ('RoadKit.rmg','RoadCrew.rmc'):
        ref.append(hashlib.sha256((destination/name).read_bytes()).hexdigest())
    gear.distant=True
    try:
        gear.bake(destination/'RoadKitFar.rmg')
        people.write_rmc(destination/'RoadCrewFar.rmc')
        (destination/'Distance.sha256').write_text('\n'.join(ref)+'\n',encoding='ascii')
    finally:
        gear.distant=False
if __name__=='__main__':bake(Path(sys.argv[1]) if len(sys.argv)>1 else gear.root.parent/'build/2-RedMile/Gear')
