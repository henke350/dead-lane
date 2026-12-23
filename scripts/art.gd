class_name Art
extends RefCounted
## Where the view gets its meshes. These are stand-in shapes; the Blender
## models replace them here without touching the game rules.

## Phones and tablets (or --low): no glow, no sun shadows, no MSAA, and 3D drawn at a
## lower resolution, so the crowds keep a playable frame rate.
## In a browser, adding ?low to the address forces it.
static func low_quality() -> bool:
	if OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios") \
			or OS.get_cmdline_user_args().has("--low"):
		return true
	if OS.has_feature("web"):
		var q = JavaScriptBridge.eval("window.location.search", true)
		return q is String and (q as String).contains("low")
	return false

const UNIT := {
	"squad": {"r": 0.2, "h": 0.95, "color": Color(0.15, 0.55, 1.0)},
	"walker": {"r": 0.26, "h": 1.0, "color": Color(0.42, 0.6, 0.32)},
	"runner": {"r": 0.2, "h": 0.95, "color": Color(0.72, 0.85, 0.6)},
	"brute": {"r": 0.8, "h": 2.4, "color": Color(0.24, 0.4, 0.2)},
	"spitter": {"r": 0.3, "h": 1.0, "color": Color(0.55, 0.4, 0.75)},
	"bloater": {"r": 0.7, "h": 1.4, "color": Color(0.75, 0.8, 0.3)},
}
const POWER_COLOR := {
	"minigun": Color(1.0, 0.85, 0.2), "rocket": Color(1.0, 0.4, 0.15),
	"flame": Color(1.0, 0.25, 0.05), "reinforce": Color(0.2, 0.6, 1.0),
	"airstrike": Color(0.4, 0.8, 1.0), "shield": Color(0.3, 0.6, 1.0),
}
const BOSS := {
	"warden": {"h": 5.0, "color": Color(0.3, 0.36, 0.42)},
	"brood": {"h": 5.5, "color": Color(0.6, 0.5, 0.3)},
	"colossus": {"h": 7.0, "color": Color(0.35, 0.45, 0.3)},
}


static func mat(color: Color, emission: float = 0.0, alpha: float = 1.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(color.r, color.g, color.b, alpha)
	m.roughness = 0.7
	if emission > 0.0:
		m.emission_enabled = true
		m.emission = color
		m.emission_energy_multiplier = emission
	if alpha < 1.0:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


static func unit_mesh(kind: String) -> Mesh:
	var u: Dictionary = UNIT[kind]
	var mesh: PrimitiveMesh
	if kind == "bloater":
		var s := SphereMesh.new()
		s.radius = u["r"]
		s.height = u["h"]
		mesh = s
	else:
		var c := CapsuleMesh.new()
		c.radius = u["r"]
		c.height = u["h"]
		mesh = c
	mesh.material = mat(u["color"], 0.6 if kind == "squad" else 0.0)
	return mesh


static func unit_y(kind: String) -> float:
	if has_model(kind):
		return 0.0
	var u: Dictionary = UNIT[kind]
	return float(u["h"]) * 0.5


## Folder and file name of a unit's Blender model.
static func model_name(kind: String) -> String:
	return "survivor" if kind == "squad" else kind


static func _frames_path(kind: String) -> String:
	var n := model_name(kind)
	return "res://assets/models/%s/%s_frames.glb" % [n, n]


static func has_model(kind: String) -> bool:
	return ResourceLoader.exists(_frames_path(kind))


## Seconds for one loop of the unit's baked animation.
static func loop_time(kind: String) -> float:
	var t: Dictionary = {"squad": 0.6, "walker": 1.0, "runner": 0.5, "brute": 1.4,
			"spitter": 1.2, "bloater": 1.1}
	return t.get(kind, 1.0)


## The unit's animation as a list of static meshes (one per frame). Falls back
## to a single stand-in shape when the Blender model is not there yet.
static func unit_frames(kind: String) -> Array[Mesh]:
	var out: Array[Mesh] = []
	if has_model(kind):
		var scene := load(_frames_path(kind)) as PackedScene
		if scene != null:
			var root := scene.instantiate()
			var found: Dictionary = {}
			_collect_frames(root, found)
			var names := found.keys()
			names.sort_custom(func(a: String, b: String) -> bool: return a.naturalnocasecmp_to(b) < 0)
			for n: String in names:
				out.append(found[n])
			root.free()
	if out.is_empty():
		out.append(unit_mesh(kind))
	return out


static func _collect_frames(node: Node, found: Dictionary) -> void:
	var mi := node as MeshInstance3D
	if mi != null and mi.mesh != null and String(mi.name).to_lower().begins_with("frame"):
		found[String(mi.name)] = mi.mesh
	for c in node.get_children():
		_collect_frames(c, found)


## A whole model scene (boss, prop, scenery), or null if it is not made yet.
static func scene(path: String) -> Node3D:
	var ps := packed(path)
	return ps.instantiate() as Node3D if ps != null else null


## Models kept loaded, so a cage or gate that comes into view never waits for the disk.
static var _packed: Dictionary = {}


static func packed(path: String) -> PackedScene:
	if not _packed.has(path):
		if ResourceLoader.load_threaded_get_status(path) != ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
			_packed[path] = ResourceLoader.load_threaded_get(path) as PackedScene
		else:
			_packed[path] = load(path) as PackedScene if ResourceLoader.exists(path) else null
	return _packed[path]


## Starts loading a big model in the background; scene() picks it up when it is needed.
static func load_ahead(path: String) -> void:
	if not _packed.has(path) and ResourceLoader.exists(path):
		ResourceLoader.load_threaded_request(path)


## Forgets a big model (a boss) once its level is over. A load still running is finished
## first: leaving the game in the middle of one can crash it.
static func forget(path: String) -> void:
	if not _packed.has(path) and ResourceLoader.load_threaded_get_status(path) != ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		ResourceLoader.load_threaded_get(path)
	_packed.erase(path)


## Meshes for weapon effects drawn as crowds: minigun tracers, rockets and their smoke.
static func fx_mesh(kind: String) -> Mesh:
	match kind:
		"tracer":
			# Long, thin and white-hot: reads as a stream at minigun fire rates.
			var b := BoxMesh.new()
			b.size = Vector3(0.07, 0.07, 1.8)
			var m := mat(Color(1.0, 0.9, 0.45), 6.0)
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			b.material = m
			return b
		"rocket":
			var c := CapsuleMesh.new()
			c.radius = 0.14
			c.height = 0.9
			c.radial_segments = 8
			c.rings = 2
			var m := mat(Color(1.0, 0.35, 0.08), 5.0)
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			c.material = m
			return c
		"smoke":
			var s := SphereMesh.new()
			s.radius = 0.5
			s.height = 1.0
			s.radial_segments = 8
			s.rings = 4
			var m := mat(Color(0.6, 0.58, 0.55), 0.0, 0.22)
			s.material = m
			return s
	return bullet_mesh()


static func bullet_mesh() -> Mesh:
	var b := BoxMesh.new()
	b.size = Vector3(0.1, 0.1, 0.7)
	var m := mat(Color(1.0, 0.45, 0.1), 4.0)
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	b.material = m
	return b
