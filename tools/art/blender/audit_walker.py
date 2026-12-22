"""Run with blender -b --factory-startup --python-exit-code 1 -P tools/art/blender/audit_walker.py."""
import bpy, json, struct, hashlib, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[3]
models=root/'assets/models/walker'
def inspect(path):
    data=path.read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+size])
    binary=memoryview(data)[28+size:]
    def view(i):
        d=doc['bufferViews'][i]
        a=d.get('byteOffset',0)
        return binary[a:a+d['byteLength']]
    def floats(i,n):
        a=doc['accessors'][i]
        assert a['componentType']==5126
        return np.frombuffer(view(a['bufferView']),dtype='<f4',count=a['count']*n,offset=a.get('byteOffset',0)).reshape(-1,n)
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            attrs=p['attributes']
            weights=floats(attrs['WEIGHTS_0'],4)
            assert np.allclose(weights.sum(axis=1),1)
            for k,n in [('NORMAL',3),('TANGENT',4),('POSITION',3),('TEXCOORD_0',2)]:
                assert np.isfinite(floats(attrs[k],n)).all()
            uv=floats(attrs['TEXCOORD_0'],2)
            print(path.name,'tris',doc['accessors'][p['indices']]['count']//3,'verts',len(uv),'UV range',uv.min(),uv.max())
    images={}
    for im in doc['images']:
        b=view(im['bufferView'])
        assert struct.unpack_from('>2I',b,16)==(2048,2048)
        images[im['name']]=hashlib.sha256(b).hexdigest()
    print(images)
    return images
assert inspect(models/'walker.glb')==inspect(models/'walker_lod.glb')
bpy.ops.wm.open_mainfile(filepath=str(models/'walker.blend'))
for image in bpy.data.images:
    if image.name.startswith('Walker_'):
        assert image.packed_file and tuple(image.size)==(2048,2048)
        print(image.name,'packed')
B=bpy.ops
C=bpy.context
for o in [ob for ob in C.scene.objects if ob.type=='MESH' and ob.parent]:
    assert not o.data.validate()
    B.object.select_all(action='DESELECT')
    o.hide_set(False)
    o.select_set(True)
    C.view_layer.objects.active=o
    C.scene.tool_settings.use_uv_select_sync=True
    B.object.mode_set(mode='EDIT')
    B.mesh.select_mode(type='FACE')
    B.mesh.select_all(action='DESELECT')
    B.uv.select_overlap()
    B.object.mode_set(mode='OBJECT')
    print(o.name,'overlap flag',sum(p.select for p in o.data.polygons),'of',len(o.data.polygons))
    assert not any(p.select for p in o.data.polygons)
renders=set()
for p in root.glob('assets/renders/walker/*.png'):
    if p.stem in ('front','three_quarter','side','back','face_closeup','lod_three_quarter'):
        assert struct.unpack_from('>2I',p.read_bytes(),16)==(1024,1024)
        print(p.name,'ok')
        renders.add(p.stem)
assert len(renders)==6


