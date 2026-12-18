import bpy, sys, math, os, json, pathlib
from mathutils import Vector,Matrix
p=pathlib.Path(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '.').resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=6;sc.cycles.use_denoising=False
sc.render.threads_mode='FIXED';sc.render.threads=3
sc.render.resolution_x=sc.render.resolution_y=320;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.film_transparent=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=0
sc.world=bpy.data.worlds.new('studio');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.82,.86,.95,1);bg.inputs['Strength'].default_value=.62
for name,pos,size,en in [('softbox',(-3,-4,5),4,190),('rim',(4,3,2.8),3,135)]:
 light=bpy.data.lights.new(name,type='AREA');light.energy=en;light.shape='DISK';light.size=size
 o=bpy.data.objects.new(name,light);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('multiview');cam.type='ORTHO';cam.ortho_scale=2.7;obj=bpy.data.objects.new('multiview',cam);sc.collection.objects.link(obj);sc.camera=obj
def load(path):
 bpy.ops.import_scene.gltf(filepath=str(path));return list(bpy.context.selected_objects)
def conv(p):return Vector((p[0],-p[2],p[1]))
def shot(n,pv,roll=False):
 d=conv(pv).normalized();a=math.atan2(17.76,22.38)
 up=conv([math.sin(a),math.cos(a),0] if roll else ([0,0,-1 if pv[1]>0 else 1] if abs(pv[1])==1 and not pv[0] and not pv[2] else [0,1,0]))
 rt=up.cross(d).normalized();up=d.cross(rt).normalized()
 obj.rotation_euler=Matrix((rt,up,d)).transposed().to_euler();obj.location=d*5
 sc.render.filepath=str(p/(n+'.png'));bpy.ops.render.render(write_still=True)
old=load(p/'input/petal-catalog/models/067-dice.glb')
shot('old_front',[0,0,1]);shot('old_angle',[1,.76,1.3])
for o in old:o.hide_render=True
new=load(p/'067-dice.glb')
for n,v in dict(front=[0,0,1],back=[0,0,-1],right=[1,0,0],left=[-1,0,0],top=[0,1,0],bottom=[0,-1,0],oblique=[1,.76,1.3],reverse=[-1,-.6,-1.4]).items():shot(n,v,n=='front')

