from struct import unpack, pack, error
import bpy
import os
import mathutils
import math

def ani_exportV2pt1(f):
    ob = bpy.context.object
    scene = bpy.context.scene

    framecount1 = scene.frame_end - scene.frame_start+1
    channel_size1 = framecount1 * 4

    framecount2 = scene.frame_end - scene.frame_start+1
    channel_size2 = framecount2 * 4

    framecount3 = scene.frame_end - scene.frame_start+1
    channel_size3 = framecount3 * 4

    framecount4 = scene.frame_end - scene.frame_start+1
    channel_size4 = framecount4 * 4

    framecount5 = scene.frame_end - scene.frame_start+1
    channel_size5 = framecount5 * 4

    framecount6 = scene.frame_end - scene.frame_start+1
    channel_size6 = framecount6 * 4

    framecount7 = scene.frame_end - scene.frame_start+1
    channel_size7 = framecount7 * 4

    framecount8 = scene.frame_end - scene.frame_start+1
    channel_size8 = framecount8 * 4

    framecount9 = scene.frame_end - scene.frame_start+1
    channel_size9 = framecount9 * 4

    size1_ = 0
    size2_ = 0
    size3_ = 0
    
    f.write(pack("<I", 2))
    f.write(pack("<H", 32))
    f.write(pack("<H", 0))
    f.write(pack("<H", 44))
    f.write(pack("<H", 0))
    f.write(pack("<f", bpy.context.scene.frame_end))
    f.write(pack("<H", len(ob.pose.bones)))
    f.write(pack("<H", 9))
    f.write(pack("<I", 1))
    f.write(pack("<H", 68))
    f.write(pack("<H", 0))
    f.write(pack("<H", 36+36*len(ob.pose.bones)+32))
    f.write(pack("<H", 0))
    f.write(pack("<H", 36+36*len(ob.pose.bones)+9*len(ob.pose.bones)+32))
    f.write(pack("<H", 0))
    if len(ob.pose.bones) == 0:
        pass
    elif len(ob.pose.bones) != 0:

        action = ob.animation_data.action if ob.animation_data else None

        def has_keyframes(pbone, channel, index):
            if action is None:
                return False

            path = pbone.path_from_id(channel)

            for fc in action.fcurves:
                if fc.data_path == path:
                    if fc.array_index == index:
                        return len(fc.keyframe_points) > 0

            return False

        def export_channel(f, pbone, channel, index):

            nonlocal size1_, size2_, size3_
            
            if not has_keyframes(pbone, channel, index):
                return

            scene = bpy.context.scene

            start = f.tell()

            framecount = scene.frame_end - scene.frame_start+1

            fps = scene.render.fps / scene.render.fps_base

            data_start = f.tell()

            f.write(pack("<H", size1_))
            f.write(pack("<H", 0))
            f.write(pack("<H", size2_))
            f.write(pack("<H", 0))
            f.write(pack("<H", size3_))
            f.write(pack("<H", 0))

            for frame in range(scene.frame_start, scene.frame_end+1):
                scene.frame_set(frame)

                coordinate = getattr(pbone, channel)[index]

                f.write(pack("<f", frame))
                f.write(pack("<f", frame/fps))
                f.write(pack("<f", coordinate))
                f.write(pack("<f", 0))
            f.write(pack("<I", 131073))
            f.write(pack("<I", 0))

            data_s1 = f.seek(size1_,1)
            data_s2 = f.seek(size2_,1)
            data_s3 = f.seek(size3_,1)
            
            f.seek(start,0)
            f.write(pack("<H", data_s1+24))
            f.write(pack("<H", 0))
            f.write(pack("<H", data_s2+32))
            f.write(pack("<H", 0))
            f.write(pack("<H", data_s3-24+32))
            f.write(pack("<H", 0))

            for frame in range(scene.frame_start, scene.frame_end+1):
                scene.frame_set(frame)

                coordinate = getattr(pbone, channel)[index]

                f.write(pack("<f", frame))
                f.write(pack("<f", frame/fps))
                f.write(pack("<f", coordinate))
                f.write(pack("<f", 0))
            f.write(pack("<I", 131073))
            f.write(pack("<I", 0))
        for pbone in ob.pose.bones:

            m = pbone.bone.get("GHG Armature")

            if m is not None:
                matrix = mathutils.Matrix((
                    m[0:4],
                    m[4:8],
                    m[8:12],
                    m[12:16]
                )).inverted().to_4x4().transposed()
            else:
                matrix = pbone.bone.matrix_local.copy()

            pos, quat, scale = matrix.decompose()

            rot = quat.to_euler("XYZ")
            if has_keyframes(pbone, "location", 0):
                f.write(pack("<I", channel_size1))
            else:
                f.write(pack("<f", pos.x/10))

            if has_keyframes(pbone, "location", 1):
                f.write(pack("<I", channel_size2))
            else:
                f.write(pack("<f", pos.z/10))
                
            if has_keyframes(pbone, "location", 2):
                f.write(pack("<I", channel_size3))
            else:
                f.write(pack("<f", pos.y/10))

            if has_keyframes(pbone, "rotation_euler", 0):
                f.write(pack("<I", channel_size4))
            else:
                f.write(pack("<f", rot.x))

            if has_keyframes(pbone, "rotation_euler", 1):
                f.write(pack("<I", channel_size5))
            else:
                f.write(pack("<f", rot.y))
                
            if has_keyframes(pbone, "rotation_euler", 2):
                f.write(pack("<I", channel_size6))
            else:
                f.write(pack("<f", rot.z))

            if has_keyframes(pbone, "scale", 0):
                f.write(pack("<I", channel_size7))
            else:
                f.write(pack("<f", 1))

            if has_keyframes(pbone, "scale", 1):
                f.write(pack("<I", channel_size8))
            else:
                f.write(pack("<f", 1))
                
            if has_keyframes(pbone, "scale", 2):
                f.write(pack("<I", channel_size9))
            else:
                f.write(pack("<f", 1))
        for pbone in ob.pose.bones:
            f.write(pack("B", has_keyframes(pbone, "location", 0)))
            f.write(pack("B", has_keyframes(pbone, "location", 1)))
            f.write(pack("B", has_keyframes(pbone, "location", 2)))
            f.write(pack("B", has_keyframes(pbone, "rotation_euler", 0)))
            f.write(pack("B", has_keyframes(pbone, "rotation_euler", 1)))
            f.write(pack("B", has_keyframes(pbone, "rotation_euler", 2)))
            f.write(pack("B", has_keyframes(pbone, "scale", 0)))
            f.write(pack("B", has_keyframes(pbone, "scale", 1)))
            f.write(pack("B", has_keyframes(pbone, "scale", 2)))
        for pbone in ob.pose.bones:
            f.write(pack("B", 35))
        for pbone in ob.pose.bones:
            export_channel(f, pbone, "location", 0)
            export_channel(f, pbone, "location", 2)
            export_channel(f, pbone, "location", 1)
            export_channel(f, pbone, "rotation_euler", 0)
            export_channel(f, pbone, "rotation_euler", 1)
            export_channel(f, pbone, "rotation_euler", 2)
            export_channel(f, pbone, "scale", 0)
            export_channel(f, pbone, "scale", 1)
            export_channel(f, pbone, "scale", 2)
            
