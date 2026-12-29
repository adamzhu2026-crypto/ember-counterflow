"""Verify the native EMBER timeline. Blender 4.5.18 LTS, no add-ons."""
import bpy, os, sys, json, math, hashlib, csv, struct
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
root=Path(bpy.data.filepath).resolve().parents[1]
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
alter=argv[0] if len(argv)==1 and argv[0].startswith('test-') else ''
def ok(b,m):
    if not b:raise RuntimeError(m)
    print('PASS',m,flush=True)
if alter=='test-cut':s.timeline_markers.remove(s.timeline_markers[1])
if alter=='test-format':s.render.image_settings.color_depth='8'
if alter=='test-short':s.frame_end=472
if alter=='test-grip':bpy.data.objects['TIDE . grip.L'].location.x+=.2
if alter=='test-hold':bpy.data.objects['SUN . grip.R'].location.x+=.2
ok(s.name.startswith('EMBER') and bpy.app.version[:2]==(4,5) and s.frame_start==1 and s.frame_end==720 and s.render.fps==24 and s.render.fps_base==1 and s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1,'01 timeline and units')
im=s.render.image_settings
print('SETTINGS',im.file_format,im.color_depth,im.color_mode,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.engine,s.eevee.taa_render_samples,s.view_settings.view_transform,s.render.filepath,flush=True)
ok(im.file_format=='PNG' and im.color_depth=='16' and im.color_mode=='RGB' and (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100) and s.render.engine=='BLENDER_EEVEE_NEXT' and s.eevee.taa_render_samples==8 and s.view_settings.view_transform=='Standard' and s.render.filepath.replace(chr(92),"/")=='//../04_render/SH01/####','02 RGB16 and EEVEE settings')
ok(not bpy.data.libraries and not list(bpy.utils.blend_paths(absolute=False,packed=False)) and not any(a.animation_data and len(a.animation_data.drivers) for a in s.objects) and not any(z.type in {'CLOTH','SOFT_BODY','FLUID','NODES','DYNAMIC_PAINT'} for o in s.objects for z in o.modifiers) and not s.rigidbody_world,'03 self contained and keyed')
shots=list(csv.DictReader((root/'shotlist.csv').open(encoding='utf8')))
markers=sorted(s.timeline_markers,key=lambda m:m.frame)
ok(len(shots)==len(markers)==4 and len(bpy.data.cameras)==4 and all(m.frame==i*180+1 and m.camera and m.camera.name==r['camera'] and m.name.startswith(r['shot']) and int(r['frame_in'])==m.frame and int(r['frame_out'])==m.frame+179 and m.camera.animation_data for i,(m,r) in enumerate(zip(markers,shots))),'04 bound cameras vs shotlist')
def byname(n):return s.objects[n]
arms=[byname('RIG_'+n) for n in ['SUN','TIDE']]
ok(len(bpy.data.armatures)==2 and all(len(a.pose.bones)==15 and a.animation_data and sum(1 for b in a.pose.bones if b.parent)==14 for a in arms) and all(sum(1 for x in s.objects if x.parent==a and x.parent_type=='BONE')==15 for a in arms),'05 two 15-bone rigs with bound geometry')
def matrix(tag,n):return byname(tag+' . '+n).matrix_world
def point(tag,n):return matrix(tag,n).translation
actors=['SUN','TIDE']
if alter=='test-door':byname('Care | door 1').animation_data_clear()
if alter=='test-crowd':byname('EX04 TRAVEL').animation_data_clear()
runners=[byname('EX%02d TRAVEL'%i)for i in range(1,27)]
camTurn=[];previous=None;paths=[];crowd0=[];crowd1=[];nearest=[];passing=set();near=[];doors=[];spans=[]
contacts=[];split=[];rot=[];visible=[];take=[];feet=[];marks=[];qprev=None;dprev=None;steps=[];pprint=[];armspace=[];shoes=[];gap=[];walk=[]
names=[a.name+" "+b.name for a in arms for b in a.pose.bones]
for f in range(1,721):
    s.frame_set(f)
    i=(f-1)//180;cam=s.camera
    if cam!=markers[i].camera:raise RuntimeError('Camera mismatch at '+str(f))
    if f in [i*180+1,(i+1)*180]:take.append(cam.matrix_world.translation.copy())
    xy=[o.matrix_world.translation.copy()for o in runners]
    if f==1:crowd0=xy
    if f==720:crowd1=xy
    for j,pos in enumerate(xy):
        for t in actors:
            dist=(point(t,'hips')-pos).xy.length
            if t=='SUN' and abs(point(t,'hips').x-pos.x)<.125:passing.add(j)
            near.append((dist,f,t,j))
        for k in range(j):nearest.append(((pos-xy[k]).xy.length,f,k,j))
    doors.append((byname('Care | door 1').matrix_world.translation-byname('Care | door -1').matrix_world.translation).x)
    cm=cam.matrix_world.to_quaternion()
    if previous and f%180!=1:
        rot0=math.degrees(previous.rotation_difference(cm).angle);camTurn.append((min(rot0,360-rot0),f))
    previous=cm.copy()
    for j,t in enumerate(actors):
        p=world_to_camera_view(s,cam,point(t,'head'))
        visible.append((f,j,p.z>0 and .025<p.x<.975 and .025<p.y<.975,p.x,p.y))
        for a in 'RL':
            low=min((matrix(t,'shoe.'+a)@Vector((x,y,-.108))).z for x in [-.110,.206]for y in [-.084,.084])
            feet.append((low,t,f,a))
            xy=point(t,'shoe.'+a);paths.append((min(18.5-abs(xy.x-10),3.94-abs(xy.y)),f,t,a))
    for j,u in enumerate(actors):
        for v in actors[:j]:
            gap.append(((point(u,'head')-point(v,'head')).length,u,v,f))
            for l in 'RL':
                for r in 'RL':
                    shoes.append(((point(u,'shoe.'+l)-point(v,'shoe.'+r)).length,u,v,f))
                    armspace.append(((point(u,'forearm.'+l)-point(v,'forearm.'+r)).length,u,v,f))
    if f>=157:
        for i,k in [(-1,'R'),(1,'L')]:
            q=matrix('SUN','spine')@Vector((.063,.225*i,.434))
            contacts.append(((point('TIDE','grip.'+k)-q).length,f,k))
            q=point('TIDE','thigh.'+k).lerp(point('TIDE','calf.'+k),.705)+Vector((0,.012*i,-.118))
            split.append(((point('SUN','grip.'+k)-q).length,f,k))
    for t in actors:
        for k in ['R','L']:
            for a,b,L in [('thigh','calf',.422),('calf','shoe',.426),('upper_arm','forearm',.307),('forearm','grip',.339)]:
                spans.append((abs((point(t,a+'.'+k)-point(t,b+'.'+k)).length-L),t,k,f,a))
    a,b=[point(t,'hips')for t in actors]
    marks.append((a.x,a.z,b.z,(a-b).xy.length))
    mats=[bone.matrix.to_quaternion() for a in arms for bone in a.pose.bones]
    if qprev:rot.extend((min(360-deg,deg),f,names[k]) for k,deg in enumerate(math.degrees(v.rotation_difference(w).angle) for v,w in zip(qprev,mats)))
    vloc=[a.matrix_world@b.head for a in arms for b in a.pose.bones]
    if dprev:steps.extend(((v-w).length,f,names[k]) for k,(v,w) in enumerate(zip(vloc,dprev)))
    dprev=vloc;qprev=mats
    if f in [1,73,86,151,180,270,360,401,452,481,541,557,590,696,720]:pprint.append((f,cam.name,[round(x,4) for x in marks[-1]]))
print('META',len(bpy.data.objects),len(bpy.data.materials),len(bpy.data.actions),len(visible),[a for a in visible if not a[2]][:3],min(feet),min(gap),min(shoes),min(armspace),flush=True)
print('READ',pprint,flush=True)
print('EXTREMES',sorted(rot,reverse=True)[:6],sorted(steps,reverse=True)[:4],flush=True)
print('DECK',min(paths),max(camTurn),len(passing),min(nearest),min(near),min(doors),max(doors),flush=True)
print('CATCH',max(contacts),len(contacts),'LIFT',max(split),len(split),'BONES',max(spans),flush=True)
ok(len(contacts)==1128 and max(contacts)[0]<.0001,'06 both hands on the engineer from frame 157')
ok(len(split)==1128 and max(split)[0]<.0001,'07 both hands supporting the thighs from frame 157')
ok(marks[0][3]>1.88 and marks[158][1]<.41 and marks[219][2]-marks[158][2]>.28 and marks[-1][0]-marks[219][0]>19 and min(r[2] for r in marks[218:])>.90,'08 approach, crouch, hoist and carry')
ok(all(r[2] for r in visible) and all((take[j]-take[j+1]).length>.03 for j in range(0,8,2)),'09 head projections and four moving cameras')
ok(min(feet)[0]>.003 and min(gap)[0]>.50 and min(armspace)[0]>.21 and min(shoes)[0]>.26 and max(rot)[0]<48 and max(steps)[0]<.18 and max(spans)[0]<.0001,'10 floor, helmet spacing, pose continuity and limb lengths')
ok(len(passing)==26 and min((b-a).length for a,b in zip(crowd0,crowd1))>40 and min(near)[0]>.72 and min(nearest)[0]>.82,'11 crowd motion, passing and lane spacing')
ok(doors[-1]-doors[0]>1.45 and max(camTurn)[0]<3.2 and min(paths)[0]>.11,'12 opening door, camera continuity and boots on deck')
if argv==['images']:
    images=sorted((root/'04_render').glob('SH*/*.png'))
    ok(len(images)==720 and all(p.relative_to(root).as_posix()=='04_render/SH%02d/%04d.png'%((i-1)//180+1,i) and p.open('rb').read(26)==b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBB',1280,720,16,2)for i,p in enumerate(images,1)),'13 720 numbered RGB16 PNG frames')
s.frame_set(1)
print('VERIFIED EMBER')
