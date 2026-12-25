# convert.py KENNEYFOLDER > kenney.py : the public domain models of Kenney (CC0), made small enough for old consoles. Needs bpy (Blender as a module) and Pillow
import bpy,sys,os,numpy as np
from mathutils.bvhtree import BVHTree
from PIL import Image
K=sys.argv[-1]; out={}
def one(name,path,targets):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path)
    ob=[o for o in bpy.data.objects if o.type=='MESH']; T=[];C=[]; im=np.asarray(Image.open(os.path.join(os.path.dirname(path),'Textures','colormap.png')).convert('RGB'))
    for o in ob:
        o.data.calc_loop_triangles(); uv=o.data.uv_layers.active.data; m=o.matrix_world
        for t in o.data.loop_triangles:
            T.append([tuple(m@o.data.vertices[i].co) for i in t.vertices]); u=sum((uv[l].uv for l in t.loops),uv[0].uv*0)/3; C.append(tuple(int(x) for x in im[min(im.shape[0]-1,int((1-u.y%1)*im.shape[0])),min(im.shape[1]-1,int(u.x%1*im.shape[1]))]))
    V=[p for t in T for p in t]; bvh=BVHTree.FromPolygons(V,[(i*3,i*3+1,i*3+2) for i in range(len(T))])
    for k,n in enumerate(targets):
        me=bpy.data.meshes.new('m'); me.from_pydata(V,[],[(i*3,i*3+1,i*3+2) for i in range(len(T))]); o=bpy.data.objects.new('o',me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.004); bpy.ops.mesh.dissolve_limited(angle_limit=.12 if k==0 else .3); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
        q=len(o.data.polygons)
        if q>n: d=o.modifiers.new('d','DECIMATE'); d.ratio=n/q; bpy.ops.object.modifier_apply(modifier='d')
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.tris_convert_to_quads(face_threshold=.5,shape_threshold=1.2); bpy.ops.object.mode_set(mode='OBJECT')
        me=o.data; vs=[(round(v.co.x,3),round(v.co.z,3),round(-v.co.y,3)) for v in me.vertices]; fs=[]; cs=[]
        for p in me.polygons:
            if p.area<1e-5: continue
            c=p.center; pts=[c]+[c.lerp(me.vertices[i].co,.5) for i in p.vertices]; cand={}
            for x in pts:
                for loc,nn,i,d in bvh.find_nearest_range(x,.12) or []:
                    if nn.dot(p.normal)>.6: w=1/(.01+d); cand[C[i]]=cand.get(C[i],0)+w
            if not cand: r=bvh.find_nearest(c); cand={C[r[2]]:1}
            fs.append(tuple(p.vertices)); cs.append(max(cand,key=cand.get))
        out[name+('' if k==0 else '_lo')]=(vs,fs,cs); print(name,k,'from',len(T),'to',len(fs),'points',len(vs),file=sys.stderr); bpy.data.objects.remove(o)
C1=K+'/car-kit/x/Models/GLB format/'; G=K+'/graveyard-kit/x/Models/GLB format/'
for c in ('van','ambulance','sedan','hatchback-sports'): one(c.split('-')[0],C1+c+'.glb',(150,44))
for c in ('skeleton','vampire','ghost','zombie'): one(c,G+'character-'+c+'.glb',(150,))
one('coffin',G+'coffin-old.glb',(70,))
sys.stdout.flush()
open('/tmp/kc/kenney.py','w').write('# made by convert.py from the Car Kit and the Graveyard Kit by Kenney (kenney.nl), CC0. name: (points, faces, colour of each face)\nK={\n'+',\n'.join(f'{n!r}:{v!r}'.replace(', ',',') for n,v in out.items())+'}\n')
