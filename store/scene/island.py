"""The scene in the store pictures: a small island with a lighthouse, made by this script alone.
blender -b --factory-startup -P island.py -- island.blend [preview.png]"""
import bpy, math, random, sys
from mathutils import Vector, noise
out = sys.argv[sys.argv.index('--')+1:]
random.seed(4)
C, D, O = bpy.context, bpy.data, bpy.ops
for o in list(D.objects): D.objects.remove(o)

def mat(name, rgb, rough=.6, emit=0, metal=0):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1); return m
grass, sand, rock = mat('Grass', (.13,.36,.07), .9), mat('Sand', (.75,.52,.27), .95), mat('Rock', (.19,.17,.17), .85)
white, red, glow = mat('White paint', (.85,.83,.78), .45), mat('Red paint', (.62,.035,.025), .4), mat('Lamp', (1,.62,.2), .3, 14)
leaf, leaf2, bark, wood = mat('Pine', (.025,.17,.075), .85), mat('Pine light', (.07,.27,.08), .85), mat('Bark', (.16,.075,.035), .9), mat('Wood', (.36,.17,.07), .7)
sea = mat('Sea', (.012,.17,.25), .12); cloud = mat('Cloud', (.92,.93,.97), 1)

def give(o, *ms, name=None, smooth=False, parent=None):
    o.data.materials.clear(); [o.data.materials.append(m) for m in ms]
    if name: o.name = o.data.name = name
    if smooth: O.object.shade_smooth_by_angle(angle=math.radians(35))
    if parent: o.parent = parent
    return o
def height(x, y):
    r = math.hypot(x, y*1.15); a = noise.noise(Vector((x*.32, y*.32, 3)))
    h = 1.55*math.exp(-(r/3.1)**4) + .55*a*math.exp(-(r/3.4)**2) + 1.1*math.exp(-((x+1.5)**2+(y-.9)**2)/1.6) - .45
    return h - max(0, r-3.6)*.35

# island
O.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=90, size=12); isl = give(C.object, grass, sand, rock, name='Island')
for v in isl.data.vertices: v.co.z = height(v.co.x, v.co.y) + .05*noise.noise(v.co*2.2)
for p in isl.data.polygons:
    p.material_index = 1 if p.center.z < .28 else (2 if p.normal.z < .7 else 0)
# sea with waves that move
O.mesh.primitive_grid_add(x_subdivisions=220, y_subdivisions=220, size=90); w = give(C.object, sea, name='Sea', smooth=True)
t = D.textures.new('Waves', 'CLOUDS'); t.noise_scale = 1.3
e = D.objects.new('Wave motion', None); C.collection.objects.link(e); e.location = (0,0,-2); e.hide_viewport = False; e.empty_display_size = .3
d = w.modifiers.new('Waves', 'DISPLACE'); d.texture = t; d.strength = .17; d.texture_coords = 'OBJECT'; d.texture_coords_object = e
e.keyframe_insert('location', frame=1); e.location.x = 3; e.keyframe_insert('location', frame=120)

# lighthouse
top = Vector((-1.5,.9,height(-1.5,.9)-.12)); lh = D.objects.new('Lighthouse', None); C.collection.objects.link(lh); lh.location = top; lh.empty_display_size = .2
def cyl(r1, r2, h, z, m, name, n=32, bevel=0):
    O.mesh.primitive_cone_add(vertices=n, radius1=r1, radius2=r2, depth=h, location=(0,0,z+h/2)); o = give(C.object, m, name=name, smooth=True, parent=lh)
    if bevel: b = o.modifiers.new('Bevel','BEVEL'); b.width = bevel; b.segments = 3; b.limit_method='ANGLE'
    return o
cyl(.62,.58,.22,0,rock,'Foundation',bevel=.03)
R = lambda z: .47-.17*z/2.5
for i in range(5): cyl(R(i*.5), R(i*.5+.5), .5, .22+i*.5, red if i%2 else white, f'Tower {i+1}')
cyl(.47,.47,.08,2.72,rock,'Gallery',bevel=.02); cyl(.19,.19,.42,2.8,glow,'Lamp'); cyl(.33,.02,.32,3.22,red,'Roof'); cyl(.05,.05,.12,3.5,white,'Tip')
for i in range(8):
    a = i*math.pi/4
    O.mesh.primitive_cylinder_add(vertices=8, radius=.014, depth=.42, location=(.26*math.cos(a),.26*math.sin(a),3.01)); give(C.object, rock, name=f'Lamp post {i}', parent=lh)
    O.mesh.primitive_cylinder_add(vertices=8, radius=.012, depth=.22, location=(.44*math.cos(a),.44*math.sin(a),2.9)); give(C.object, white, name=f'Rail post {i}', parent=lh)
O.mesh.primitive_torus_add(major_radius=.44, minor_radius=.014, location=(0,0,3.01)); give(C.object, white, name='Rail', smooth=True, parent=lh)
O.mesh.primitive_cube_add(size=1, location=(.33,-.33,.5), rotation=(0,0,math.radians(-45))); o = give(C.object, wood, name='Door', parent=lh); o.scale = (.24,.12,.5)
l = D.lights.new('Lamp light','POINT'); l.energy = 90; l.color = (1,.6,.25); l.shadow_soft_size=.15; o = D.objects.new('Lamp light', l); C.collection.objects.link(o); o.location=(.0,0,3.02); o.parent=lh

# cottage
hx, hy = 1.05, -.35; ho = D.objects.new('Cottage', None); C.collection.objects.link(ho); ho.location=(hx,hy,height(hx,hy)-.05); ho.rotation_euler.z=.45; ho.empty_display_size=.2
def box(size, loc, m, name, rot=(0,0,0), bev=.012):
    O.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = give(C.object, m, name=name, parent=ho); o.scale=size
    O.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: b=o.modifiers.new('Bevel','BEVEL'); b.width=bev; b.segments=2
    return o
box((1.0,.72,.6),(0,0,.3),white,'Walls')
me = D.meshes.new('Gable'); me.from_pydata([(-.5,-.36,.6),(-.5,.36,.6),(-.5,0,.98),(.5,-.36,.6),(.5,.36,.6),(.5,0,.98)],[],[(0,2,1),(3,4,5),(0,3,5,2),(1,2,5,4),(0,1,4,3)]); g=D.objects.new('Gable',me); C.collection.objects.link(g); give(g,white,parent=ho)
s = math.atan2(.38,.36)
for k in (-1,1): box((1.16,.6,.05),(0,k*.215,.79),red,'Roof side',rot=(-k*s,0,0))
box((.16,.16,.5),(-.27,.14,1.0),rock,'Chimney'); box((.2,.03,.4),(.05,-.365,.2),wood,'Cottage door')
for x in (-.28,.34): box((.19,.03,.19),(x,-.362,.34),glow,'Window',bev=.004)
# jetty and boat
for i in range(9): 
    o = box((.13,.55,.045),(0,0,0),wood,f'Plank {i}',bev=.006); o.parent=None; o.location=(2.55+i*.155,-1.75-i*.04,.17); o.rotation_euler.z=random.uniform(-.05,.05)-.25
for i in (1,4,7):
    for k in (-.22,.22):
        O.mesh.primitive_cylinder_add(vertices=10,radius=.035,depth=.9,location=(2.55+i*.155+k*.25,-1.75-i*.04+k,-.1)); give(C.object,bark,name='Post')
N=11; vs=[]; fs=[]
for i in range(N):
    u=i/(N-1); ww=.24*math.sin(math.pi*min(1,.12+u*.88))**.6*(1 if u<.7 else 1-(u-.7)*1.5); rise=.16*(2*u-1)**2
    for a in range(7): b=math.pi*a/6; vs.append((1.2*(u-.5), ww*math.cos(b), -.22*math.sin(b)**.8+rise+.1))
for i in range(N-1):
    for a in range(6): k=i*7+a; fs.append((k,k+1,k+8,k+7))
fs.append(tuple(range(7)))
me=D.meshes.new('Boat'); me.from_pydata(vs,[],fs); boat=D.objects.new('Boat',me); C.collection.objects.link(boat); C.view_layer.objects.active=boat; boat.select_set(True); give(boat,red)
m=boat.modifiers.new('Thickness','SOLIDIFY'); m.thickness=.035
[setattr(p,'use_smooth',True) for p in me.polygons]
for x in (-.2,.2):
    O.mesh.primitive_cube_add(size=1,location=(x,0,.1)); o=give(C.object,wood,name='Seat',parent=boat); o.scale=(.12,.4,.03)
for f,(x,y,z,rx,rz) in {1:(3.0,-3.1,.1,-.05,-.35),30:(3.12,-3.12,.14,.06,-.3),60:(3.22,-3.05,.08,-.06,-.42),90:(3.1,-3.04,.13,.05,-.38),120:(3.0,-3.1,.1,-.05,-.35)}.items():
    boat.location=(x,y,z); boat.rotation_euler=(rx,rx*.4,rz); boat.keyframe_insert('location',frame=f); boat.keyframe_insert('rotation_euler',frame=f)

# trees and rocks are spread over the island with geometry nodes
src=D.collections.new('Tree kinds'); C.scene.collection.children.link(src)
def tree(n, s, m):
    O.mesh.primitive_cone_add(vertices=8,radius1=.055,radius2=.04,depth=.3,location=(0,0,.12)); parts=[give(C.object,bark)]
    for i in range(3):
        O.mesh.primitive_cone_add(vertices=9,radius1=(.34-.085*i)*s,radius2=.015,depth=.42,location=(0,0,.42+i*.25),rotation=(0,0,i*.6)); parts.append(give(C.object,m))
    O.object.select_all(action='DESELECT'); [p.select_set(True) for p in parts]; C.view_layer.objects.active=parts[0]; O.object.join(); o=C.object
    O.object.transform_apply(); C.scene.cursor.location=(0,0,0); O.object.origin_set(type='ORIGIN_CURSOR'); o.name=n
    for c in list(o.users_collection): c.objects.unlink(o)
    src.objects.link(o)
tree('Pine tree',1,leaf); tree('Pine tree light',.85,leaf2)
g=D.node_groups.new('Forest','GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
ds=g.interface.new_socket('Trees per square metre',in_out='INPUT',socket_type='NodeSocketFloat'); ds.default_value=2.6; ds.min_value=0
g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); g.is_modifier=True
n={}
def nd(k,t,x,y,**kw):
    o=n[k]=g.nodes.new(t); o.location=(x,y); [setattr(o,a,b) for a,b in kw.items()]; return o
nd('in','NodeGroupInput',-900,120); nd('pos','GeometryNodeInputPosition',-1250,-260); nd('sep','ShaderNodeSeparateXYZ',-1070,-260)
nd('hi','ShaderNodeMath',-880,-200,operation='GREATER_THAN',label='Above the beach').inputs[1].default_value=.55
nd('dist','ShaderNodeVectorMath',-1070,-460,operation='DISTANCE',label='From the lighthouse').inputs[1].default_value=(-1.5,.9,1.7)
nd('far','ShaderNodeMath',-880,-440,operation='GREATER_THAN',label='Not too near').inputs[1].default_value=.85
nd('dist2','ShaderNodeVectorMath',-1070,-680,operation='DISTANCE',label='From the cottage').inputs[1].default_value=(hx,hy-.35,1.0)
nd('far2','ShaderNodeMath',-880,-660,operation='GREATER_THAN',label='Not too near').inputs[1].default_value=1.15
nd('and','ShaderNodeMath',-690,-300,operation='MULTIPLY'); nd('and2','ShaderNodeMath',-510,-360,operation='MULTIPLY')
nd('scatter','GeometryNodeDistributePointsOnFaces',-310,20,distribute_method='POISSON'); n['scatter'].inputs['Distance Min'].default_value=.3; n['scatter'].inputs['Seed'].default_value=7
nd('col','GeometryNodeCollectionInfo',-310,-330); n['col'].inputs['Collection'].default_value=src; n['col'].inputs['Separate Children'].default_value=True; n['col'].inputs['Reset Children'].default_value=True
nd('rs','FunctionNodeRandomValue',-310,-560,data_type='FLOAT',label='Size'); [setattr(s,'default_value',v) for s,v in zip([s for s in n['rs'].inputs if s.enabled],(.55,1.15))]
nd('inst','GeometryNodeInstanceOnPoints',-60,60); n['inst'].inputs['Pick Instance'].default_value=True
nd('join','GeometryNodeJoinGeometry',170,120); nd('out','NodeGroupOutput',360,120)
L=lambda a,i,b,j: g.links.new(n[a].outputs[i],n[b].inputs[j])
L('pos',0,'sep',0);L('sep',2,'hi',0);L('pos',0,'dist',0);L('dist','Value','far',0);L('pos',0,'dist2',0);L('dist2','Value','far2',0)
L('hi',0,'and',0);L('far',0,'and',1);L('and',0,'and2',0);L('far2',0,'and2',1);L('and2',0,'scatter','Selection')
L('in',0,'scatter','Mesh');L('in',1,'scatter','Density Max');L('scatter','Points','inst','Points');L('col',0,'inst','Instance');g.links.new(next(s for s in n['rs'].outputs if s.enabled),n['inst'].inputs['Scale']);L('in',0,'join',0);L('inst',0,'join',0);L('join',0,'out',0)
md=isl.modifiers.new('Forest','NODES'); md.node_group=g
C.view_layer.layer_collection.children['Tree kinds'].exclude=True
for i in range(16):
    a=random.uniform(0,6.28); r=random.uniform(3.3,4.0); x,y=r*math.cos(a),r*.87*math.sin(a)
    if x>2 and y<-.6: continue
    O.mesh.primitive_ico_sphere_add(subdivisions=2,radius=random.uniform(.1,.3),location=(x,y,max(-.05,height(x,y)))); o=give(C.object,rock,name='Rock')
    for v in o.data.vertices: v.co*=1+.45*noise.noise(v.co*4+Vector((i,0,0)))
# clouds
for (x,y,z,s) in ((-6.5,8,4.6,1.1),(3.2,9,5.0,1.35),(8,14,6.6,1.2)):
    mb=D.metaballs.new('Cloud'); mb.resolution=.12; mb.render_resolution=.08; o=D.objects.new('Cloud',mb); C.collection.objects.link(o); o.location=(x,y,z); o.scale=(s,s*.8,s*.7); mb.materials.append(cloud)
    for k in range(6): q=mb.elements.new(); q.co=(k*.42-1,random.uniform(-.2,.2),random.uniform(-.05,.22)); q.radius=random.uniform(.5,.85)-abs(k-2.5)*.09
O.object.select_all(action='DESELECT')
for o in [o for o in D.objects if o.type=='META']: o.select_set(True); C.view_layer.objects.active=o
O.object.convert(target='MESH')   # as meshes they have no rings around them
[setattr(p,'use_smooth',True) for o in C.selected_objects if o.type=='MESH' for p in o.data.polygons]
# light, sky, camera
s=D.lights.new('Sun','SUN'); s.energy=4.2; s.color=(1,.80,.60); s.angle=.05; o=D.objects.new('Sun',s); C.collection.objects.link(o); o.rotation_euler=(math.radians(62),0,math.radians(62)); o.location=(4,-4,7)
W=C.scene.world or D.worlds.new('World'); C.scene.world=W; W.use_nodes=True; nt=W.node_tree; bg=nt.nodes.get('Background')
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.95,.55,.36,1); cr.color_ramp.elements[1].color=(.12,.30,.62,1); cr.color_ramp.elements[1].position=.32; q=cr.color_ramp.elements.new(.1); q.color=(.62,.55,.62,1)
for i,x in ((tc,-700),(sp,-520),(cr,-340)): i.location=(x,300)
nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.85
cam=D.cameras.new('Camera'); cam.lens=42; co=D.objects.new('Camera',cam); C.collection.objects.link(co); co.location=(7.4,-13.2,3.7); tgt=Vector((.15,-.2,1.9)); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); C.scene.camera=co
S=C.scene; S.frame_end=120; S.render.engine='BLENDER_EEVEE'; S.render.resolution_x,S.render.resolution_y=1920,1080; S.eevee.use_raytracing=True; S.view_settings.look='AgX - Medium High Contrast'; S.cycles.samples=64
O.object.select_all(action='DESELECT'); boat.select_set(False); C.view_layer.objects.active=isl; isl.select_set(True)
for scr in D.screens:
    for a in scr.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active; v.shading.type='MATERIAL'; v.shading.use_scene_lights=True; v.shading.use_scene_world=True; v.clip_end=200; v.overlay.show_extras=v.overlay.show_cursor=False; v.overlay.show_floor=v.overlay.show_axis_x=v.overlay.show_axis_y=False
            r=v.region_3d; r.view_perspective='PERSP'; r.view_location=(.35,-.2,1.55); r.view_distance=11.5; r.view_rotation=co.rotation_euler.to_quaternion(); v.lens=50

def active(o): O.object.select_all(action='DESELECT'); C.view_layer.objects.active=o; o.select_set(True)
O.file.pack_all(); O.wm.save_as_mainfile(filepath=out[0].replace('.blend','-nodes.blend'),compress=True); active(boat); O.wm.save_as_mainfile(filepath=out[0],compress=True)
if len(out)>1: S.render.filepath=out[1]; S.render.image_settings.file_format='PNG'; O.render.render(write_still=True)
