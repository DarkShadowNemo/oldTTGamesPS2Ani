from struct import unpack, pack, error
import bpy
import os
import mathutils
import math
from . aniV2export1 import *

def ani_importV2(f):
    properties = (
        "location",
        "rotation_euler",
        "scale"
    )
    ob = bpy.context.object
    bpy.context.scene.render.fps = 30
    bpy.context.scene.render.fps_base = 1
    bpy.context.scene.unit_settings.system_rotation = "RADIANS"

    offsets = []
    booleans = []

    version = unpack("<I", f.read(4))[0]
    if version == 2:
        EntrySize = unpack("<I", f.read(4))[0] & max(0xFFFF,0) or not 0
        EntrySize1 = unpack("<I", f.read(4))[0] & max(0xFFFF,0) or not 0
        FloatCount = unpack("<f", f.read(4))[0]
        BoneCount = unpack("<H", f.read(2))[0]
        offsetCount = unpack("<H", f.read(2))[0]
        Type1 = unpack("<I", f.read(4))[0]
        EntrySize2 = unpack("<I", f.read(4))[0] & max(0xFFFF,0) or not 0
        EntrySize3 = unpack("<I", f.read(4))[0] & max(0xFFFF,0) or not 0
        EntrySize4 = unpack("<I", f.read(4))[0] & max(0xFFFF,0) or not 0
        
        bpy.context.scene.frame_end = int(FloatCount)
        bpy.context.scene.frame_current = 1
        bpy.context.scene.frame_start = 1

        if BoneCount == 0:
            pass
        elif BoneCount != 0:
            for i in range(BoneCount):
                offsets.append([f.read(4) for j in range(9)])
            for i in range(BoneCount):
                booleans.append(unpack("<9B", f.read(9)))

            for i in range(BoneCount):
                pbone = ob.pose.bones[i]
                pbone.rotation_mode = "XYZ"
                for j in range(9):
                    raw = offsets[i][j]
                    flag = booleans[i][j]
                    
                    prop = properties[j //3]
                    axis = j % 3
                    
                    if flag == 1:
                        offset = unpack("<I", raw)[0]&0xFFFF
                        f.seek(offset,0)
                        
                        f.seek(-32,1)
                        
                        Size1, Size2, Size3 = unpack("<3I", f.read(12))
                        
                        Size1 = (Size1 & 0xFFFF) - 32
                        Size2 = (Size2 & 0xFFFF) - 32
                        Size3 = (Size3 & 0xFFFF) - 32
                        while f.tell() + 16 <= Size1:
                            
                            data = f.read(16)
                            
                            if len(data) != 16:
                                break
                            
                            floatframe, framerate, value, unk01 = unpack("<4f", data)
                            
                            
                            getattr(pbone, prop)[axis] = value
                            pbone.keyframe_insert(data_path=prop, index=axis, frame=int(floatframe))
            

            

            

                    
def ani_importer_read(filepath, Boolean1V2=False, Boolean2V2=False, V1=False, V6=False):
    with open(filepath,"rb") as f:
        if Boolean1V2:
            ani_importV2(f)

def ani_exporter_write(filepath):
    with open(filepath,"wb") as f:
        ani_exportV2pt1(f)
                    
        
    

