"""Sample a packed Deadlane crowd mesh without changing the source file."""
import mathutils, bpy, json, struct, hashlib
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
C, D, B = bpy.context, bpy.data, bpy.ops


def inspect_glb(path):
    with path.open('rb') as f:
        assert f.read(4) == b'glTF'
        f.seek(12)
        length, kind = struct.unpack('<I4s', f.read(8))
        doc = json.loads(f.read(length))
        f.seek(8, 1)
        body = f.read()
    hashes = []
    static = path.stem.endswith('_frames')
    size = 1024 if static else 2048
    for im in doc['images']:
        v = doc['bufferViews'][im['bufferView']]
        off = v.get('byteOffset', 0)
        png = body[off:off+v['byteLength']]
        assert struct.unpack('>II', png[16:24]) == (size, size)
        hashes.append(hashlib.sha256(png).hexdigest())
    mat, = doc['materials']
    assert mat['occlusionTexture']['index'] == mat['pbrMetallicRoughness']['metallicRoughnessTexture']['index']
    assert 'normalTexture' in mat and 'baseColorTexture' in mat['pbrMetallicRoughness']
    glow = path.stem.startswith(('bloater','spitter'))
    assert len(hashes) == 3+glow and ('emissiveTexture' in mat) == glow
    counts = []
    for m in doc['meshes']:
        p, = m['primitives']
        counts.append(doc['accessors'][p['indices']]['count']//3)
        assert p['material'] == 0 and {'TEXCOORD_0','TANGENT','NORMAL'} <= p['attributes'].keys()
        assert ('JOINTS_0' in p['attributes']) != static
    assert len(set(counts)) == 1
    if static:
        assert not doc.get('animations') and not doc.get('skins')
        names = {f'frame_{i}' for i in range(8)}
        assert len(doc['nodes']) == len(counts) == 8
        for key in ('nodes','meshes'):
            assert {m['name'] for m in doc[key]} == names
        for n in doc['nodes']:
            assert not {'translation','rotation','scale','matrix'} & n.keys()
    else:
        assert len(counts) == len(doc['skins']) == 1
    print(path.name, counts, size, [a['name'] for a in doc.get('animations', [])], flush=True)
    return counts[0], sorted(hashes), doc


def export_frames(name, clip):
    folder = ROOT/'assets/models'/name
    path = folder/(name+'_frames.glb')
    B.wm.open_mainfile(filepath=str(folder/(name+'.blend')))
    scene = C.scene
    low = min((o for o in scene.objects if o.type=='MESH' and o.find_armature()),
              key=lambda o: len(o.data.polygons))
    low.hide_set(False)
    low.hide_render = False
    rig = low.find_armature()
    act = D.actions[clip]
    rig.animation_data.action = act
    start, end = act.frame_range
    temp = Path(__file__).parent/('tmp_'+name)
    temp.mkdir(exist_ok=True)
    for im in {n.image for n in low.active_material.node_tree.nodes if n.type=='TEX_IMAGE'}:
        assert im.packed_file and tuple(im.size)==(2048,2048)
        im.scale(1024,1024)
        im.filepath_raw = str(temp/(name+'_small_'+im.name+'.png'))
        im.file_format='PNG'
        im.save()
        small = D.images.load(im.filepath_raw,check_existing=False)
        small.colorspace_settings.name = im.colorspace_settings.name
        for node in low.active_material.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image == im:
                node.image = small
    B.object.select_all(action='DESELECT')
    for i in range(8):
        t = start+(end-start)*i/8
        scene.frame_set(int(t),subframe=t-int(t))
        deps = C.evaluated_depsgraph_get()
        src = low.evaluated_get(deps)
        me = D.meshes.new_from_object(src, depsgraph=deps)
        me.transform(src.matrix_world)
        # A vertical correction in mesh space keeps every node at the origin.
        me.transform(mathutils.Matrix.Translation((0,0,-min(v.co.z for v in me.vertices))))
        me.name = f'frame_{i}'
        obj = D.objects.new(me.name,me)
        scene.collection.objects.link(obj)
        obj.select_set(True)
        C.view_layer.objects.active = obj
    B.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',
        export_animations=False,export_skins=False,export_vertex_color='NONE',
        export_tangents=True,export_image_format='AUTO')
    assert inspect_glb(path)[0] == inspect_glb(folder/(name+'_lod.glb'))[0]
    verify_frames(path)


def verify_frames(path):
    B.wm.read_factory_settings(use_empty=True)
    B.import_scene.gltf(filepath=str(path))
    assert len(C.scene.objects)==8 and not D.actions
    poses = set()
    for o in C.scene.objects:
        assert o.type=='MESH' and not o.modifiers and not o.parent
        coords = np.empty(len(o.data.vertices)*3, dtype='f')
        o.data.vertices.foreach_get('co',coords)
        poses.add(hashlib.sha256(coords).digest())
        print(o.name,'ground',min(coords[2::3]))
    assert len(poses)==8
    print('Verified eight distinct poses', flush=True)


if __name__ == '__main__':
    export_frames('walker','Shamble')
