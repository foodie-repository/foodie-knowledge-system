"""Render with Blender in background mode. Distances are in scene units."""
import bpy
import math
import sys
from math import pi, sin, cos
from pathlib import Path
from mathutils import Vector
from argparse import ArgumentParser

parser = ArgumentParser()
parser.add_argument('--frames', type=int, nargs='+')
parser.add_argument('--percent', type=int, default=100)
parser.add_argument('--samples', type=int, default=8)
parser.add_argument('--first',type=int,default=1)
parser.add_argument('--last',type=int,default=540)
opts = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
root = Path(__file__).resolve().parents[1]
output = root / 'output' / 'studio'
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = opts.samples
scene.eevee.use_raytracing = True
scene.render.use_persistent_data = True
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = opts.percent
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, 540
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.compression = 12
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Dusk')
scene.world.color = (.085,.105,.21)
scene.render.filepath = str(output / 'frame-')
parent = None


def material(name, rgb, metal=0, rough=.3, glow=0, glass=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes.get('Principled BSDF')
    for k, v in [('Base Color', (*rgb,1)), ('Metallic',metal), ('Roughness',rough),
                 ('Emission Color',(*rgb,1)), ('Emission Strength',glow),
                 ('Transmission Weight',glass), ('Coat Weight',0 if name=='Midnight' else .22)]:
        shader.inputs[k].default_value = v
    return m


floor = material('Midnight',(.006,.012,.032),.28,.51)
graphite = material('Titanium',(.046,.064,.135),.75,.25)
ink = material('Obsidian',(.009,.011,.039),.36,.19)
pearl = material('Ceramic',(.69,.78,.94),.3,.23)
silver = material('Platinum',(.42,.53,.76),.83,.23)
iris = material('Iris',(.185,.06,.78),.39,.24)
ice = material('Optical violet',(.34,.23,1),.2,.16,0,.48)
cyan = material('Aquamarine',(.018,.49,.53),.56,.19)
lagoon = material('Jade glass',(.015,.41,.46),.36,.19,0,.18)
amber = material('Amber alloy',(1,.335,.049),.51,.24)
purple = material('Indigo light',(.29,.135,1),.15,.25,3.4)
mint = material('Turquoise light',(.01,.92,.75),.14,.2,3.2)
gold = material('Apricot light',(1,.32,.04),.14,.25,2.7)
white = material('Porcelain light',(.75,.92,1),.2,.24,2.1)
rail = material('Guide',(.12,.19,.39),.4,.36,.55)
axis = material('Drafting lines',(.027,.049,.102),.2,.47,.14)


def place(ob, name, loc, mat=None):
    ob.name = name
    ob.parent = parent
    ob.location = loc
    if mat:
        ob.data.materials.append(mat)
    return ob


def empty(name, loc):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    return place(obj,name,loc)


def finish(obj, bevel):
    if bevel:
        mod = obj.modifiers.new('Rolled edge','BEVEL')
        mod.width, mod.segments, mod.harden_normals = bevel, 5, True
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    return obj


def box(pos, size, mat, bevel=.035):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = place(bpy.context.object,mat.name,pos,mat)
    for vertex in ob.data.vertices:
        for i in range(3):
            vertex.co[i] *= size[i]
    return finish(ob,bevel)


def drum(pos, r, h, mat, edge=.025, small=None):
    bpy.ops.mesh.primitive_cone_add(vertices=80, radius1=r, radius2=r if small is None else small, depth=h)
    ob = place(bpy.context.object,mat.name,pos,mat)
    for face in ob.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    return finish(ob,edge)


def orb(pos, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=20,radius=r)
    ob = place(bpy.context.object,mat.name,pos,mat)
    for face in ob.data.polygons:
        face.use_smooth = True
    return ob


def wire(points, mat, radius=.014):
    path = bpy.data.curves.new('Path','CURVE')
    path.dimensions = '3D'
    path.bevel_depth, path.bevel_resolution = radius, 3
    s = path.splines.new('POLY')
    s.points.add(len(points)-1)
    for v,pt in zip(s.points,points):
        v.co = (*pt,1)
    obj = bpy.data.objects.new('Path',path)
    scene.collection.objects.link(obj)
    return place(obj,mat.name,(0,0,0),mat)


def lamp(name, pos, aim, power, color, w, h):
    light = bpy.data.lights.new(name,'AREA')
    light.energy, light.color = power,color
    light.shape,light.size,light.size_y = 'RECTANGLE',w,h
    ob = bpy.data.objects.new(name,light)
    scene.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()


lamp('Softbox',(-5,-5,9),(0,0,0),1250,(.79,.86,1),8,4)
lamp('Indigo rim',(2,7,4),(0,1,.7),1050,(.42,.32,1),11,1)
lamp('Jade rim',(-10,1,3),(-4,0,.5),550,(.16,.85,1),1,6)
lamp('Peach rim',(10,-1,6),(4,0,.5),730,(1,.65,.48),3,6)
lamp('Strip',(2,-8,3),(0,1,.4),400,(.6,.8,1),9,1)
box((0,0,-.21),(52,52,.4),floor,0)
for i in range(-14,15):
    wire([(-15,i,-.009),(15,i,-.009)],axis,.004)
    wire([(i,-15,-.009),(i,15,-.009)],axis,.004)


def platform(light):
    box((0,0,.088),(1.57,1.57,.176),graphite,.08)
    box((0,0,.176),(1.54,1.54,.035),light,.017)
    box((0,0,.235),(1.64,1.64,.11),silver,.05)
    box((0,0,.301),(1.56,1.56,.05),ink,.025)
    for i in range(3):
        box((-.56+i*.105,-.822,.236),(.067,.012,.022),light,.005)


def monitor():
    box((0,.15,.356),(.7,.46,.06),silver,.03)
    box((0,.25,.65),(.27,.08,.55),silver)
    box((0,.16,1.1),(1.34,.15,.88),silver,.074)
    box((0,.081,1.1),(1.27,.035,.807),ink,.017)
    for i,m in enumerate([gold,purple,mint]):
        orb((-.52+i*.074,.061,1.405),.019,m)
    wire([(-.49,.055,1.21),(-.38,.055,1.11),(-.49,.055,1.01)],mint,.023)
    box((-.2,.054,1.025),(.17,.014,.033),white,.006)
    for i in range(3):
        box((.22,.056,1.23-i*.1),(.44-.1*i,.015,.027),purple,.006)
    box((0,-.44,.356),(1.04,.34,.05),silver,.02)
    for i in range(10):
        for j in range(3):
            box((-.44+.098*i,-.54+.104*j,.393),(.08,.078,.027),graphite,.008)


def hub():
    for i in range(3):
        z=.48+.32*i
        box((0,0,z),(1.17,1.07,.24),ice if i==2 else iris,.072)
        box((0,0,z-.108),(1.09,.99,.045),purple,.02)
        box((0,-.533,z),(.91,.02,.099),graphite,.009)
        for j in range(4):
            box((-.372+.075*j,-.547,z),(.037,.014,.043),white,.006)
        box((.278,-.547,z),(.236,.014,.026),mint,.006)
    box((0,0,1.28),(.8,.68,.07),pearl,.032)
    for i in range(3):
        box((-.06,.155-.145*i,1.319),(.48-i*.065,.044,.01),iris,.004)


def files():
    for i,m in enumerate([ice,cyan,amber]):
        x=-.44+i*.343
        box((x,0,.868),(.30,.92,1.08),m,.046)
        box((x,0,1.402),(.23,.82,.023),pearl,.011)
        box((x,-.463,1.12),(.174,.014,.114),pearl,.006)
        orb((x,-.457,.53),.046,silver)
    box((.48,.03,.813),(.124,.88,.95),silver).rotation_euler.y=.21


def curator():
    drum((0,0,.5),.17,.34,cyan)
    drum((0,0,.85),.17,.48,lagoon,.025,.57)
    drum((0,0,1.1),.575,.07,silver)
    drum((0,0,1.129),.467,.025,ink,.01)
    drum((0,0,1.145),.344,.016,mint,.007)
    for i,mat in enumerate([amber,iris,pearl]):
        cube=box((-.23+.22*i,.05*i,1.4+.16*(i%2)),(.166,)*3,mat,.033)
        cube.rotation_euler=(.53,.15,i*.85)


def human():
    drum((-.085,.1,.591),.436,.53,amber,.122,.262)
    orb((-.085,.1,1.185),.294,amber)
    drum((.304,-.335,.78),.332,.128,gold,.029).rotation_euler.x=pi/2
    drum((.304,-.399,.78),.29,.036,ink,.016).rotation_euler.x=pi/2
    wire([(.149,-.425,.8),(.266,-.425,.69),(.454,-.425,.888)],white,.031)


def controls():
    box((0,0,.431),(1.27,1.24,.21),graphite,.097)
    for i in range(3):
        x=.38*(i-1)
        box((x,0,.548),(.10,.91,.041),silver,.02)
        box((x,0,.57),(.039,.83,.017),gold,.008)
        box((x,.24-i*.25,.64),(.286,.203,.16),amber,.047)
        box((x,.24-i*.25,.725),(.174,.03,.014),white,.007)

# Keep the same object order and sound cues as the vector pilot.
locations=[(-5.8,1.35),(0,2.72),(5.3,2.72),(-3.56,-2.77),(.1,-2.77),(3.01,-.51),(6,-2.77)]
groups=[]
layers=[]
for i,(x,y) in enumerate(locations):
    parent=empty(['Terminal','Hub','Sources','Sessions','Curator','Review','Settings'][i],(x,y,0))
    groups.append(parent)
    parent.rotation_euler.z=[-.41,-.42,-.39,.42,.4,-.28,.42][i]
    platform([mint,purple,purple,mint,mint,gold,gold][i])
    if i==3:
        for j in range(6):
            parent=empty('Volume',(0,0,.43+j*.197))
            layers.append(parent)
            drum((0,0,0),.582,.164,lagoon if j%2 else cyan,.04)
            drum((0,0,-.078),.55,.026,mint,.012)
            drum((0,0,.081),.48,.015,cyan,.007)
            for k in range(3):
                a=-1.65+k*.119
                orb((.58*cos(a),.58*sin(a),0),.018,white)
            parent=groups[i]
    else:
        [monitor,hub,files,None,curator,human,controls][i]()
    parent=None

routes=[
    [(-4.92,1.6),(-3.8,2.72),(-1.03,2.72)],
    [(1.04,2.72),(4.22,2.72)],
    [(-5.05,1.06),(-3.56,-.27),(-3.56,-1.74)],
    [(-2.5,-2.77),(-.94,-2.77)],
    [(.97,-2.2),(2.29,-1.19)],
    [(2.28,.19),(.74,2.02)],
    [(3.97,-.85),(5.43,-1.66)],
    [(6.97,-2.9),(7.37,-3.17),(7.37,-4.94),(-7.36,-4.94),(-7.36,.79),(-6.77,1.11)]
]


def along(points,u):
    lengths=[math.dist(a,b) for a,b in zip(points,points[1:])]
    length=sum(lengths)*u
    for a,b,d in zip(points,points[1:],lengths):
        if length<=d:
            return tuple(v+(w-v)*length/d for v,w in zip(a,b))
        length-=d
    return points[-1]


paths=[]
for i,points in enumerate(routes):
    color=[purple,purple,mint,rail,rail,gold,gold,rail][i]
    parts=[]
    if i<=1:
        for j in range(13):
            parts.append(wire([(*along(points,u/13),.06) for u in (j,j+.54)],color,.017))
    else:
        parts.append(wire([(*p,.06) for p in points],color,.019 if i!=2 else .035))
    x,y=points[-1]
    dx,dy=points[-2][0]-x,points[-2][1]-y
    a=math.atan2(dy,dx)
    head=wire([(x+.19*cos(a+.57),y+.19*sin(a+.57),.065),(x,y,.065),
               (x+.19*cos(a-.57),y+.19*sin(a-.57),.065)],color,.028)
    paths.append((parts,head))

signal=orb((0,0,0),.083,white)
packets=[box((0,0,0),(.235,)*3,m,.052) for m in [ice,pearl,amber,iris]]
cam=bpy.data.cameras.new('Studio lens')
camera=bpy.data.objects.new('Orbit',cam)
scene.collection.objects.link(camera)
scene.camera=camera
cam.type='ORTHO'


def smooth(x):
    x=min(1,max(0,x))
    return x*x*x*(10+x*(6*x-15))


def pose(t):
    zoom=smooth((t-5.64)/1.65)-smooth((t-14.23)/1.64)
    yaw=(-.045*(1-smooth(t/4))+.023*smooth((t-14)/4)
         +zoom*(.165-.31*smooth((t-7)/7)))
    elev=.693+.115*(1-smooth(t/3))-.14*zoom
    cam.ortho_scale=16-5.42*zoom
    pivot=Vector((-2.95*zoom,-.82*zoom,.08+.13*zoom))
    camera.location=pivot+Vector((sin(yaw)*cos(elev),-cos(yaw)*cos(elev),sin(elev)))*30
    camera.rotation_euler=(pi/2-elev,0,yaw)
    for i,ob in enumerate(groups):
        k=smooth((t-[.12,.43,.72,1.02,1.28,1.52,1.8][i])/.78)
        ob.scale=(max(.0001,k),)*3
        ob.location.z=.40*(1-k)-(0 if i in (0,3) else 2*smooth(zoom*2))
        ob.rotation_euler.z=[-.41,-.42,-.39,.42,.4,-.28,.42][i]+(1-k)*.72
    for i,(parts,head) in enumerate(paths):
        u=smooth((t-.75-i*.25)/1.12)
        for j,part in enumerate(parts):
            part.data.bevel_factor_end=max(.0001,min(1,u*len(parts)-j))
            part.location.z=0 if i==2 else -.15*smooth(zoom*2)
        # Scale the arrowhead about the tip of its own route.
        x,y=routes[i][-1]
        k=max(.0001,smooth((u-.89)/.11))
        head.scale=(k,)*3
        head.location=(x*(1-k),y*(1-k),parts[0].location.z)
    for j,at in enumerate([9.6,10.8,12,13.2]):
        k=(t-at+1.72)/1.72
        cube=packets[j]
        cube.scale=(max(.001,smooth(k*7)*(1-smooth((k-.92)*10))),)*3
        x,y=along(routes[2],min(1,max(0,k*1.34)))
        end=smooth((k-.68)/.32)
        cube.location=(x,y-1.03*end,.26+(.62+.197*j)*smooth((k-.37)/.47)+.26*sin(pi*end))
        cube.rotation_euler=(.36+.3*sin(k*5),.33,k*3)
        ob=layers[2+j]
        ob.scale=(max(.0001,smooth((t-at+.045)/.365)),)*3
    u=(t-3.42)/1.02
    signal.location=(*along(routes[int(u)],u%1),.16) if 0<u<2 else (0,0,-1)


def render_pose(scene, *args):
    pose((scene.frame_current-1)/30)


if opts.frames:
    for frame in opts.frames:
        pose(frame/30)
        scene.render.filepath=str(output/f'{frame:04}.png')
        bpy.ops.render.render(write_still=True)
else:
    bpy.app.handlers.frame_change_pre.append(render_pose)
    scene.render.filepath=str(output/'studio-')
    scene.frame_start,scene.frame_end=opts.first, opts.last
    bpy.ops.render.render(animation=True)
