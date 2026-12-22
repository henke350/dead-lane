"""Fresh Blender re-import and cross-check for the Deadlane street set."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.dont_write_bytecode=True
from survivor_studio import *
from hashlib import sha256
names={'survivor':'survivor survivor_lod survivor_frames',
'props':'gate_frame barrier cage pu_minigun pu_rocket pu_flame pu_reinforce pu_airstrike pu_shield',
'env':'road_tile building_a building_b building_c props_roadside'}
def coords(ob):
    me=ob.evaluated_get(C.evaluated_depsgraph_get()).data
    v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v)
    return v.reshape(-1,3)
def audit(folder,name):
    reset()
    path=root/'assets/models'/folder/(name+'.glb')
    doc,counts=read(path);total=sum(counts.values())
    data=path.read_bytes()
    offset=28+struct.unpack_from('<I',data,12)[0]
    def blob(img):
        view=doc['bufferViews'][img['bufferView']];pos=offset+view.get('byteOffset',0)
        return data[pos:pos+view['byteLength']]
    ims=[blob(im) for im in doc['images']]
    hashes=[sha256(i).hexdigest() for i in ims]
    size=2048 if name in ('survivor','survivor_lod','road_tile') else 1024
    note('PNG dimensions',[(struct.unpack_from('>2I',i,16),len(i)) for i in ims])
    assert all(struct.unpack_from('>2I',i,16)==(size,size) for i in ims)
    attrs=[set(p['attributes']) for m in doc['meshes'] for p in m['primitives']]
    note('tangents',all('TANGENT' in a for a in attrs),'colour',all('COLOR_0' in a for a in attrs))
    assert all({'NORMAL','TEXCOORD_0'}<=a for a in attrs)
    if name!='road_tile':assert all('COLOR_0' in a for a in attrs)
    if name not in ('road_tile','barrier','cage'):assert 'emissiveTexture' in doc['materials'][0]
    B.import_scene.gltf(filepath=str(path))
    obs=[o for o in C.scene.objects if o.type=='MESH']
    assert sum(map(tri,obs))==total
    lo,hi=bounds(obs)
    note(name,'bounds',lo,hi,'meshes',[ob.name for ob in obs])
    if name in ('survivor','survivor_lod'):
        assert len(obs)==1 and total<(30000 if name=='survivor' else 2500)
        ob=obs[0];rig=ob.find_armature();assert rig
        assert doc['animations'][0]['name']=='RunShoot'
        a=next(action for action in D.actions if 'RunShoot' in action.name)
        rig.animation_data.action=a
        assert max(abs(1-sum(g.weight for g in v.groups)) for v in ob.data.vertices)<.001
        def pose(t):
            C.scene.frame_set(int(t),subframe=t-int(t));return coords(ob)
        start,end=a.frame_range;v=pose(start)
        drift=np.max(abs(v-pose(end)));motion=np.max(abs(v-pose((start+end)/2)))
        note('Action',a.name,start,end,'motion',motion,'drift',drift)
        assert motion>.18 and drift<.001
        if name=='survivor':expected[:]=hashes
        if expected:assert hashes==expected
    elif name=='survivor_frames':
        assert len(obs)==8 and len(doc['materials'])==1 and len(ims)==4
        assert not doc.get('animations') and not doc.get('skins')
        assert {o.name for o in obs}=={'frame_'+str(i) for i in range(8)}
        assert all(o.location.length<.0001 and tri(o)<2500 and not o.modifiers for o in obs)
        assert len({sha256(coords(o).tobytes()).hexdigest() for o in obs})==8
    else:
        assert 'skins' not in doc and 'animations' not in doc
        if folder=='props':
            assert total<8000 and abs(lo.z)<.001 and abs(lo.x+hi.x)<.001 and abs(lo.y+hi.y)<.001
        if name=='cage':assert {o.name for o in obs}=={'cage_bars','cage_base'}
        if name=='props_roadside':assert len(obs)==7
        if name.startswith('building'):assert total<12000 and 8<=hi.z<=16
        if name=='road_tile':assert abs(hi.x-lo.x-10)<.001 and abs(hi.y-lo.y-20)<.001
    note('PASS',name,total)
    return (folder,name,total,counts)

expected=[];results=[]
for folder,group in names.items():
    for name in group.split():
        if not args or name in args or folder in args:results.append(audit(folder,name))
if not args:
    reset()
    B.wm.open_mainfile(filepath=str(root/'assets/models/survivor/survivor.blend'))
    assert all(n.image.packed_file for n in D.objects['Dispatch 07'].active_material.node_tree.nodes if n.type=='TEX_IMAGE')
    note('PASS survivor.blend')
    (tmp/'survivor_counts.json').write_text(json.dumps(results,indent=2))

