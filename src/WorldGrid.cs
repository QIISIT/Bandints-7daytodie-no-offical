using UnityEngine;
namespace RedMile {
    // A world position such as -0.2 belongs to cell -1. The Vector3i(Vector3)
    // constructor truncates it to zero, which can put a radio behind a wall.
    internal static class WorldGrid {
        public static Vector3i At(Vector3 point){
            return new Vector3i(Mathf.FloorToInt(point.x),Mathf.FloorToInt(point.y),Mathf.FloorToInt(point.z));
        }
    }
}
