from datetime import date
from math import cos, radians, sin

import bpy
from mathutils import Vector

from gzw.sun import solar_position


def build(site):
    s = site.scene
    config = site.common["sun"]
    h, m = map(int, config.get(site.region, "09:50").split(":"))
    alt, az = solar_position(
        h, m, day=date.fromisoformat(config["date"]), lat=config["lat"], lon=config["lon"]
    )
    alt, az = radians(alt), radians(az)
    world = s.world = bpy.data.worlds.new("Dry season")
    world.use_nodes = True
    tree = world.node_tree
    sky = tree.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_disc = False
    sky.sun_elevation = alt
    sky.sun_rotation = -az
    sky.dust_density = 1.4
    sky.location = (-700, 0)
    bg = tree.nodes["Background"]
    # A small amount of procedural high cloud, with no volumetric scattering.
    coord = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6
    tree.links.new(coord.outputs["Normal"], noise.inputs[0])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.57
    ramp.color_ramp.elements[1].position = 0.76
    tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.inputs[2].default_value = (2.8, 2.8, 2.8, 1)
    tree.links.new(ramp.outputs[0], mix.inputs[0])
    tree.links.new(sky.outputs[0], mix.inputs[1])
    tree.links.new(mix.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.158
    lamp = bpy.data.lights.new("Sun", "SUN")
    lamp.energy = 4.2
    lamp.angle = radians(0.78)
    obj = bpy.data.objects.new("Sun", lamp)
    s.collection.objects.link(obj)
    direction = Vector((cos(alt) * sin(az), cos(alt) * cos(az), sin(alt)))
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    s.view_layers[0].use_pass_mist = True
    world.mist_settings.start = 8
    world.mist_settings.depth = 200
    world.mist_settings.falloff = "LINEAR"
