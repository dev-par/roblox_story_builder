"""Elbows and knees for "motion": "fluid" videos. Loaded by bounce/run.py BEFORE bounce/render/blender_render.py (only when
the baked scene carries "fluid"): wraps rbx_import.import_avatar so each arm / leg is cut into slices and gets a Geometry
Nodes bend about its middle, keyed per frame from the bake ("bend" degrees per limb; arms forward, legs backward)."""
import json
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx_import  # noqa: E402

_bake = json.load(open(os.path.abspath(sys.argv[sys.argv.index("--") + 1])))
_orig = rbx_import.import_avatar
SOFT = 0.34                      # half length of the bent zone (studs)


def _group(name):
    """One node group per limb, with the angle in a Value node (keyed): works the same in every Blender version."""
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = g.nodes, g.links.new
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    pos, sep = N.new("GeometryNodeInputPosition"), N.new("ShaderNodeSeparateXYZ")
    L(pos.outputs[0], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange")                       # 0 above the joint .. 1 below it, smooth
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = SOFT, -SOFT
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, 1.0
    L(sep.outputs["Z"], mr.inputs["Value"])
    mul = N.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    L(mr.outputs["Result"], mul.inputs[0])
    ang = N.new("ShaderNodeValue")
    L(ang.outputs[0], mul.inputs[1])
    rot = N.new("ShaderNodeVectorRotate")
    rot.rotation_type = "X_AXIS"
    L(pos.outputs[0], rot.inputs["Vector"])
    L(mul.outputs[0], rot.inputs["Angle"])
    sp = N.new("GeometryNodeSetPosition")
    L(gi.outputs["Geometry"], sp.inputs["Geometry"])
    L(rot.outputs[0], sp.inputs["Position"])
    L(sp.outputs[0], go.inputs[0])
    return g, ang.outputs[0]


def _slice(ob):
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    for i in range(-5, 6):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                               plane_co=(0, 0, i * SOFT / 5), plane_no=(0, 0, 1))
    bm.to_mesh(me)
    bm.free()
    if "custom_normal" in me.attributes:
        me.attributes.remove(me.attributes["custom_normal"])
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(38))
    except Exception:
        pass


def import_avatar(avatar_dir, name=None):
    rig = _orig(avatar_dir, name)
    if bpy.context.scene.camera:                 # nothing floats right on the lens (snowflakes as big as a head)
        bpy.context.scene.camera.data.clip_start = 2.2
    frames = _bake["frames"]
    if not frames or "bend" not in frames[0]["actors"].get(name, {}):
        return rig
    tj = rig["joints"]["Torso"]                  # a crouch lowers the whole body ("drop", studs)
    z0 = tj.location.z
    for i, fr in enumerate(frames):
        tj.location.z = z0 - fr["actors"][name].get("drop", 0.0)
        tj.keyframe_insert("location", index=2, frame=i + 1)
    for part in ("Left Arm", "Right Arm", "Left Leg", "Right Leg"):
        ob = rig["parts"].get(part)
        if ob is None:
            continue
        _slice(ob)
        md = ob.modifiers.new("Bend", "NODES")
        md.node_group, angle = _group("bend_%s_%s" % (name, part))
        sign = 1 if "Arm" in part else -1
        for i, fr in enumerate(frames):
            angle.default_value = sign * math.radians(fr["actors"][name]["bend"][part])
            angle.keyframe_insert("default_value", frame=i + 1)
    return rig


rbx_import.import_avatar = import_avatar
