class_name GameView
extends Node3D
## Draws a Sim. Crowds use MultiMesh; one-off objects get their own node.

const MAX_INST := {"squad": 160, "walker": 1200, "runner": 300, "brute": 60,
		"spitter": 60, "bloater": 120, "bullet": 900, "tracer": 900, "rocket": 300, "smoke": 1500}
## Weapon effects drawn as crowds, with no animation frames.
const FX := ["bullet", "tracer", "rocket", "smoke"]
## Blender models are built in metres; crowd units are drawn large so they read at a glance.
const HERO_SCALE := 0.8
const ZOMBIE_SCALE := 0.95
## Bosses are built 6-9 m tall and stay close to that, so they tower over the squad.
const BOSS_SCALE := 1.15
const ROAD_SHADER := """
shader_type spatial;
uniform float offset = 0.0;
void fragment() {
	float z = UV.y * 140.0 - offset;
	float x = UV.x * 10.0;
	vec3 col = vec3(0.13, 0.135, 0.15);
	float n = fract(sin(dot(floor(vec2(x * 5.0, z * 5.0)), vec2(12.9898, 78.233))) * 43758.5453);
	col += (n - 0.5) * 0.02;
	float lane = min(abs(x - 3.3333), abs(x - 6.6667));
	float dash = step(0.5, fract(z / 5.0)) * (1.0 - step(0.07, lane));
	float edge = 1.0 - step(0.06, abs(abs(x - 5.0) - 4.7));
	col = mix(col, vec3(0.9, 0.9, 0.85), dash * 0.85);
	col = mix(col, vec3(0.95, 0.7, 0.1), edge * 0.9);
	ALBEDO = col;
	ROUGHNESS = 0.8;
}
"""

var sim: Sim
var cam: Camera3D
var _mm: Dictionary = {}
var _nodes: Dictionary = {}  # Target -> Node3D
var _tele: Dictionary = {}  # telegraph id -> Node3D
var _road_mat: ShaderMaterial
var _buildings: Array[Node3D] = []
var _road_tiles: Array[Node3D] = []
const ROAD_TILES := 9
var _count_label: Label3D
var _count_shown: int = -1
var _count_pulse: float = 0.0  # 1 when the head count has just changed, falling to 0
var _count_up: bool = true
var _shake: float = 0.0
var _cam_x: float = 0.0
var _cam_base: Vector3
var _cnt: Dictionary = {}  # kind -> PackedInt32Array, instances used per frame
var _real: Dictionary = {}  # kind -> true when the Blender model is loaded
var _unit_y: Dictionary = {}
var _fps: Dictionary = {}
var _flame: GPUParticles3D
var _flame_light: OmniLight3D
var _muzzle: OmniLight3D
var _bombs: Dictionary = {}  # bomb id -> [bomb node, landing ring]
var _boss_y: float = 0.0  # the Brood Mother sinks into the road when she burrows
var _enraged: bool = false
var _flash_mesh: SphereMesh  # one ball shared by every flash
var _rage_mat: StandardMaterial3D  # red glow laid over an enraged boss


## Draws one unit of `kind` at animation time `anim_t` (seconds).
func _place(kind: String, anim_t: float, xf: Transform3D) -> void:
	var list: Array[MultiMesh] = _mm[kind]
	var f := int(anim_t * float(_fps[kind])) % list.size()
	var c: PackedInt32Array = _cnt[kind]
	var idx := c[f]
	if idx >= list[f].instance_count:
		return
	list[f].set_instance_transform(idx, xf)
	c[f] = idx + 1
	_cnt[kind] = c


func _flush() -> void:
	for kind: String in _mm:
		var list: Array[MultiMesh] = _mm[kind]
		var c: PackedInt32Array = _cnt[kind]
		for f in list.size():
			list[f].visible_instance_count = c[f]
			c[f] = 0
		_cnt[kind] = c


func _ready() -> void:
	_build_world()
	for kind: String in MAX_INST:
		# One MultiMesh per animation frame; each unit is drawn by the one
		# matching its current frame, so crowds animate without skeletons.
		var frames: Array[Mesh] = []
		if kind in FX:
			frames.append(Art.fx_mesh(kind))
		else:
			frames = Art.unit_frames(kind)
		var list: Array[MultiMesh] = []
		for mesh in frames:
			var mmi := MultiMeshInstance3D.new()
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = mesh
			mm.instance_count = MAX_INST[kind]
			mm.visible_instance_count = 0
			mmi.multimesh = mm
			# Only the squad casts shadows: hundreds of zombies doing so costs too much.
			mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if kind == "squad" \
					else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			# Instances move every frame, so skip culling by a fixed big box.
			mmi.custom_aabb = AABB(Vector3(-8, -1, -60), Vector3(16, 12, 80))
			add_child(mmi)
			list.append(mm)
		_mm[kind] = list
		var c := PackedInt32Array()
		c.resize(list.size())
		_cnt[kind] = c
		_real[kind] = not kind in FX and Art.has_model(kind)
		_unit_y[kind] = 0.45 if kind in FX else Art.unit_y(kind)
		_fps[kind] = list.size() / Art.loop_time(kind)
	_build_weapon_fx()
	_count_label = _label("5", 110, Color(1, 1, 1))
	add_child(_count_label)
	sim.target_added.connect(_on_target_added)
	sim.target_removed.connect(_on_target_removed)
	sim.explosion.connect(_on_explosion)
	sim.member_lost.connect(_on_member_lost)
	sim.telegraph_added.connect(_on_telegraph_added)
	sim.telegraph_fired.connect(_on_telegraph_fired)
	sim.cage_opened.connect(_on_cage_opened)
	sim.gate_taken.connect(_on_gate_taken)
	sim.powerup_collected.connect(_on_powerup)
	sim.bomb_thrown.connect(_on_bomb_thrown)
	sim.bomb_landed.connect(_on_bomb_landed)
	sim.boss_enraged.connect(_on_boss_enraged)
	sim.boss_burrowed.connect(_on_boss_burrowed)
	sim.boss_surfaced.connect(_on_boss_surfaced)
	for t in sim.targets:
		_on_target_added(t)
	_warm_up()


## Puts one of everything that turns up during the run into the scene for a moment, far down in
## the fog, so models load and shaders compile now and not in the middle of a fight.
func _warm_up() -> void:
	Art.load_ahead("res://assets/models/%s.glb" % _boss_path())
	var warm := Node3D.new()
	warm.position = Vector3(0, -30.0, -70.0)
	var paths := ["props/barrier", "props/cage", "props/gate_frame"]
	for power in Levels.POWERS:
		paths.append("props/pu_%s" % power)
	for p: String in paths:
		var m := Art.scene("res://assets/models/%s.glb" % p)
		if m != null:
			warm.add_child(m)
	for mat: Material in [Art.mat(Color.RED, 0.0, 0.5), Art.mat(Color.RED, 8.0), Art.mat(Color.RED)]:
		warm.add_child(_box(Vector3.ONE, mat, Vector3.ZERO))
	# Letters are drawn once per size: numbers for the big signs, words for the small ones.
	var words := "ABCDEFGHIKLMOPQRSTUX abcdefghiklmnoprstuvw 0123456789+-.%:"
	for size in [58, 60, 70, 80, 90, 110, 130, 150]:
		var l := _label(words if size <= 90 else "0123456789+-x", size, Color.WHITE)
		l.pixel_size = 0.00001  # labels show through everything, so make these too small to see
		warm.add_child(l)
	warm.add_child(OmniLight3D.new())
	add_child(warm)
	get_tree().create_timer(0.5).timeout.connect(warm.queue_free)


func _boss_path() -> String:
	var b: String = sim.level_def["boss"]
	return "%s/%s" % [b, b]


func _exit_tree() -> void:
	Art.forget("res://assets/models/%s.glb" % _boss_path())


func _build_world() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.62, 0.72, 0.74)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.75, 0.82, 0.9)
	env.ambient_light_energy = 0.55
	env.fog_enabled = true
	env.fog_light_color = Color(0.62, 0.72, 0.74)
	env.fog_density = 0.007
	env.glow_enabled = true
	env.glow_intensity = 0.9
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.ssao_enabled = false  # costs about a third of the frame on this PC
	var low: bool = Art.low_quality()
	if low:
		env.glow_enabled = false
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
		get_viewport().scaling_3d_scale = 0.7
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, 35, 0)
	sun.light_color = Color(1.0, 0.82, 0.65)
	sun.light_energy = 1.25
	sun.shadow_enabled = not low
	# Two shadow bands over the part of the road where the fight is: half the cost of four over 70 m.
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 45.0
	add_child(sun)

	cam = Camera3D.new()
	cam.fov = 56.0
	_cam_base = Vector3(0, 10.5, 15.5)
	cam.position = _cam_base
	add_child(cam)
	cam.look_at(Vector3(0, 0, -7.0))
	cam.current = true

	# The road: Blender tiles 10 m wide and 20 m long, scrolled with the run.
	for k in ROAD_TILES:
		var tile := Art.scene("res://assets/models/env/road_tile.glb")
		if tile == null:
			break
		add_child(tile)
		_road_tiles.append(tile)
	if _road_tiles.is_empty():
		var road := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(10, 140)
		road.mesh = pm
		road.position = Vector3(0, 0, -50)
		var sh := Shader.new()
		sh.code = ROAD_SHADER
		_road_mat = ShaderMaterial.new()
		_road_mat.shader = sh
		road.material_override = _road_mat
		add_child(road)
	_build_props()

	var ground := MeshInstance3D.new()
	var gm := PlaneMesh.new()
	gm.size = Vector2(120, 160)
	ground.mesh = gm
	ground.position = Vector3(0, -6.0, -50)
	ground.material_override = Art.mat(Color(0.2, 0.26, 0.24))
	add_child(ground)

	var rail := Art.mat(Color(0.5, 0.52, 0.55))
	for side in [-1.0, 1.0]:
		# A 2.4 m concrete shoulder outside the lanes, where the wrecks are parked.
		add_child(_box(Vector3(2.4, 0.3, 140.0), Art.mat(Color(0.42, 0.42, 0.4), 0.0, 0.9), Vector3(side * 6.2, -0.16, -50.0)))
		add_child(_box(Vector3(0.2, 0.16, 140.0), Art.mat(Color(0.55, 0.55, 0.52)), Vector3(side * 5.08, 0.08, -50.0)))
		add_child(_box(Vector3(0.35, 0.9, 140.0), rail, Vector3(side * 7.45, 0.45, -50.0)))
		add_child(_box(Vector3(1.2, 6.0, 140.0), Art.mat(Color(0.3, 0.32, 0.34)), Vector3(side * 6.9, -3.0, -50.0)))

	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var bmat := Art.mat(Color(0.34, 0.38, 0.4))
	for i in 22:
		var h := rng.randf_range(12.0, 24.0)
		var real := Art.scene("res://assets/models/env/building_%s.glb" % ["a", "b", "c"][rng.randi() % 3])
		if real == null:
			real = Art.scene("res://assets/models/env/building_a.glb")
		if real != null:
			@warning_ignore("integer_division")
			var s := -1.0 if i % 2 == 0 else 1.0
			real.rotation.y = -s * PI * 0.5
			real.scale = Vector3.ONE * rng.randf_range(1.3, 1.9)
			real.position = Vector3(s * rng.randf_range(11.0, 13.0), -6.0, 20.0 - (i / 2) * 12.0)
			# The detailed facades cost a third of the frame as shadow casters and shade little of the road.
			for mi: MeshInstance3D in real.find_children("*", "MeshInstance3D", true, false):
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(real)
			_buildings.append(real)
			continue
		var b := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(rng.randf_range(4.0, 7.0), h, rng.randf_range(5.0, 9.0))
		b.mesh = bm
		b.material_override = bmat
		@warning_ignore("integer_division")
		var side := -1.0 if i % 2 == 0 else 1.0
		b.position = Vector3(side * rng.randf_range(10.5, 14.0), h * 0.5 - 6.0, 20.0 - (i / 2) * 12.0)
		add_child(b)
		_buildings.append(b)


func mouse_to_road_x(mp: Vector2) -> float:
	var sy := cam.unproject_position(Vector3(0, 0, 1.0)).y
	var p := Vector2(mp.x, sy)
	var o := cam.project_ray_origin(p)
	var d := cam.project_ray_normal(p)
	if absf(d.y) < 0.001:
		return 0.0
	return o.x + d.x * (-o.y / d.y)


## Street lamps along both rails, and wrecks on the street below the bridge.
func _build_props() -> void:
	var lib := Art.scene("res://assets/models/env/props_roadside.glb")
	if lib == null:
		return
	var span := 132.0  # matches the wrap distance in sync()
	for side in [-1.0, 1.0]:
		for k in 6:
			var lamp := _prop(lib, "street_lamp_lit" if side < 0.0 else "street_lamp")
			# Built with the arm along +X; turn the right-hand lamps to face the road.
			lamp.rotation.y = 0.0 if side < 0.0 else PI
			lamp.position = Vector3(side * 7.2, 0.0, 26.0 - k * 22.0 - (11.0 if side > 0.0 else 0.0))
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var wrecks := ["wrecked_car", "bus_front", "oil_drum", "rubble_pile", "jersey_barrier", "oil_drum",
			"wrecked_car", "rubble_pile", "jersey_barrier", "bus_front", "oil_drum", "wrecked_car",
			"rubble_pile", "jersey_barrier"]
	for k in wrecks.size():
		var side := -1.0 if k % 2 == 0 else 1.0
		var p := _prop(lib, wrecks[k])
		# Long pieces lie along the shoulder; drums and rubble can sit any way round.
		var long: bool = wrecks[k] in ["wrecked_car", "bus_front", "jersey_barrier"]
		p.rotation.y = (PI * 0.5 + rng.randf_range(-0.12, 0.12)) if long else rng.randf_range(0.0, TAU)
		p.position = Vector3(side * (6.2 + rng.randf_range(-0.12, 0.12)), 0.0, 26.0 - k * span / wrecks.size())
	lib.free()


func _prop(lib: Node, piece: String) -> Node3D:
	var src := lib.find_child(piece, true, false) as Node3D
	var p := src.duplicate() as Node3D
	p.transform = Transform3D.IDENTITY
	add_child(p)
	_buildings.append(p)
	return p


func sync(dt: float) -> void:
	if _road_mat != null:
		_road_mat.set_shader_parameter("offset", sim.dist)
	for k in _road_tiles.size():
		# Each tile spans z -10..10; lay them end to end from just behind the camera.
		_road_tiles[k].position.z = 30.0 - k * 20.0 + fposmod(sim.dist, 20.0) - 20.0
	for b in _buildings:
		b.position.z += Sim.SPEED * dt
		if b.position.z > 26.0:
			b.position.z -= 132.0

	# squad
	var n := sim.mem.size()
	var sq_basis := Basis.IDENTITY.scaled(Vector3.ONE * HERO_SCALE) if _real["squad"] else Basis.IDENTITY
	var sy: float = _unit_y["squad"]
	for i in n:
		var p := sim.mem[i]
		var bob := 0.0 if _real["squad"] else absf(sin(sim.time * 12.0 + i * 1.7)) * 0.06
		_place("squad", sim.time + i * 0.137, Transform3D(sq_basis, Vector3(p.x, sy + bob, p.y)))
	_count_label.text = str(n)
	_count_label.position = Vector3(sim.squad_x, 2.6, -0.6)
	_count_label.visible = n > 0
	# The head count swells and tints when it changes: green for more, red for fewer.
	if n != _count_shown:
		if _count_shown >= 0:
			_count_up = n > _count_shown
			_count_pulse = 1.0
		_count_shown = n
	_count_pulse = maxf(0.0, _count_pulse - dt * 3.0)
	_count_label.scale = Vector3.ONE * (1.0 + 0.3 * _count_pulse)
	_count_label.modulate = Color.WHITE.lerp(Color(0.45, 1.0, 0.5) if _count_up else Color(1.0, 0.35, 0.3), _count_pulse)

	# zombies
	for t in sim.targets:
		if not t.alive or not t.is_zombie:
			continue
		var y: float = _unit_y[t.kind]
		var basis := Basis.IDENTITY
		if _real[t.kind]:
			basis = basis.scaled(Vector3.ONE * ZOMBIE_SCALE)
		elif t.kind == "bloater":
			y += absf(sin(t.age * 7.0)) * 0.05
			basis = basis.scaled(Vector3.ONE * (1.0 + sin(t.age * 5.0) * 0.06))
		else:
			y += absf(sin(t.age * 7.0)) * 0.05
			basis = basis.rotated(Vector3.FORWARD, sin(t.age * 7.0) * 0.12)
		_place(t.kind, t.age, Transform3D(basis, Vector3(t.x, y, t.z)))

	# bullets: rifle rounds, minigun tracers, or rockets trailing smoke
	for i in sim.bx.size():
		var dir := Vector3(sim.bvx[i], 0.0, -Sim.BULLET_SPEED).normalized()
		var b := Basis.looking_at(dir)
		var pos := Vector3(sim.bx[i], 0.55, sim.bz[i])
		match sim.brocket[i]:
			1:
				_place("rocket", 0.0, Transform3D(b * Basis(Vector3.RIGHT, PI * 0.5), pos))
				for k in 4:
					var back := pos - dir * (0.5 + k * 0.4)
					var s := 0.16 + k * 0.08
					back.y += k * 0.06
					_place("smoke", 0.0, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * s), back))
			2:
				_place("tracer", 0.0, Transform3D(b, pos))
			_:
				_place("bullet", 0.0, Transform3D(b, pos))
	_flush()
	_update_weapon_fx(dt)

	# one-off objects
	for t: Target in _nodes:
		var node: Node3D = _nodes[t]
		node.position = Vector3(t.x, 0.0, t.z)
		match t.kind:
			"gate":
				var lbl: Label3D = node.get_node("L")
				lbl.text = Levels.gate_text(t)
				lbl.font_size = 150 if lbl.text.length() <= 3 else 58
				var good := t.op != "add" or t.v >= 0
				var panel: MeshInstance3D = node.get_node("P")
				var pmat: StandardMaterial3D = panel.material_override
				var gc := Color(1.0, 0.15, 0.1, 0.7)
				if good:
					gc = Color(0.1, 0.55, 1.0, 0.7)
					if t.op == "mul":
						gc = Color(1.0, 0.75, 0.1, 0.75)
					elif t.op != "add":
						gc = Color(0.65, 0.25, 0.95, 0.75)
				if t.op == "lock":
					var pc: Color = Art.POWER_COLOR[t.power]
					# Red while it still costs soldiers, the power-up's colour once open.
					gc = Color(pc.r, pc.g, pc.b, 0.3) if t.free else Color(1.0, 0.15, 0.1, 0.7)
					lbl.font_size = 70 if t.free else 150
					var icon: Node3D = node.get_node("I")
					icon.rotation.y += dt * (3.0 if t.free else 0.8)
					if t.free:
						# Falls out of the gate onto the road, then bobs there.
						var floor_y := 0.45 + sin(t.age * 4.0) * 0.15
						icon.position.y = maxf(floor_y, icon.position.y - dt * 9.0)
				if t.passed:
					# Not taken: it stays, but faded, so it reads as gone by and hides less of the squad.
					gc.a *= 0.35
					lbl.modulate.a = 0.45
					lbl.outline_modulate.a = 0.45
					if t.op == "lock":
						# The power-up and its name would cover the squad and the head count.
						(node.get_node("I") as Node3D).visible = false
						(node.get_node("N") as Node3D).visible = false
				pmat.albedo_color = gc
			"barrier":
				(node.get_node("L") as Label3D).text = str(int(ceil(t.hp)))
			"cage":
				if t.passed:
					# Not taken: its signs would cover the squad's head count as it goes by.
					(node.get_node("N") as Node3D).visible = false
					if not t.free:
						(node.get_node("L") as Node3D).visible = false
				if t.free:
					var icon: Node3D = node.get_node("I")
					icon.rotation.y += dt * 3.0
					icon.position.y = 0.6 + sin(t.age * 4.0) * 0.2
				else:
					(node.get_node("L") as Label3D).text = str(int(ceil(t.hp)))
			"boss":
				# Under the road while burrowed; rises fast when she comes up.
				var down := t.state == "burrow"
				_boss_y = move_toward(_boss_y, -9.0 if down else 0.0, dt * (9.0 if down else 22.0))
				node.position.y = _boss_y + sin(t.age * 2.0) * 0.1
				if _enraged and _rage_mat != null:
					_rage_mat.albedo_color.a = 0.16 + 0.1 * sin(t.age * 9.0)

	# telegraphs pulse faster as they are about to land
	for tg in sim.telegraphs:
		var id: int = tg["id"]
		if _tele.has(id):
			var tn: Node3D = _tele[id]
			var prog := 1.0 - float(tg["t"]) / float(tg["dur"])
			var a := 0.2 + 0.35 * prog + 0.12 * sin(sim.time * (10.0 + prog * 30.0))
			for c in tn.get_children():
				var mi := c as MeshInstance3D
				if mi != null:
					(mi.material_override as StandardMaterial3D).albedo_color.a = a

	# bombs in flight arc up and over, tumbling, onto their landing ring
	var flying := {}
	for b in sim.bombs_flying:
		var id: int = b["id"]
		flying[id] = true
		if not _bombs.has(id):
			continue
		var p := clampf(float(b["t"]) / float(b["dur"]), 0.0, 1.0)
		var bn: Node3D = _bombs[id][0]
		bn.position = Vector3(lerpf(float(b["x0"]), float(b["x"]), p), 1.0 + 5.0 * sin(PI * p) - p * 0.7,
				lerpf(float(b["z0"]), float(b["z"]), p))
		bn.rotation = Vector3(p * 9.0, p * 3.0, 0.0)
		var blink := (bn.get_node("Blink") as MeshInstance3D)
		blink.visible = fmod(sim.time * 8.0, 1.0) < 0.5
		var ring: MeshInstance3D = _bombs[id][1]
		(ring.material_override as StandardMaterial3D).albedo_color.a = 0.25 + 0.35 * p
	for id: int in _bombs.keys():
		if not flying.has(id):
			for bnode: Node3D in _bombs[id]:
				bnode.queue_free()
			_bombs.erase(id)

	# camera shake
	_shake = maxf(0.0, _shake - dt * 2.5)
	_cam_x = lerpf(_cam_x, sim.squad_x * 0.55, 1.0 - exp(-6.0 * dt))
	cam.position = _cam_base + Vector3(_cam_x, 0, 0) + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.35


# ------------------------------------------------------------ object nodes

## Plays a named animation on a model, if it has one. Returns to Idle after
## a one-shot.
func _play_anim(model: Node, anim: String, loop: bool) -> void:
	var players := model.find_children("*", "AnimationPlayer", true, false)
	if players.is_empty():
		return
	var ap := players[0] as AnimationPlayer
	for n in ap.get_animation_list():
		if String(n).to_lower().contains(anim.to_lower()):
			var a := ap.get_animation(n)
			a.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
			ap.play(n, 0.15)
			if not loop:
				for idle in ap.get_animation_list():
					if String(idle).to_lower().contains("idle"):
						ap.queue(idle)
			return


func _boss_anim(anim: String) -> void:
	if sim.boss != null and _nodes.has(sim.boss):
		var model := (_nodes[sim.boss] as Node3D).get_node_or_null("M")
		if model != null:
			_play_anim(model, anim, false)


## The power-up model (base at its origin), or a glowing cube if it isn't built yet.
func _power_icon(power: String) -> Node3D:
	var holder := Node3D.new()
	holder.name = "I"
	var model: Node3D = Art.scene("res://assets/models/props/pu_%s.glb" % power)
	if model != null:
		holder.scale = Vector3.ONE * 1.3
		holder.add_child(model)
	else:
		holder.add_child(_box(Vector3(0.9, 0.9, 0.9), Art.mat(Art.POWER_COLOR[power], 3.0), Vector3(0, 0.45, 0)))
	return holder


func _label(text: String, size: int, color: Color) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.font_size = size
	l.pixel_size = 0.01
	l.outline_size = 24
	l.modulate = color
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.render_priority = 2
	return l


func _box(size: Vector3, material: Material, pos: Vector3) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	mi.material_override = material
	mi.position = pos
	return mi


func _on_target_added(t: Target) -> void:
	if t.is_zombie:
		return
	var node := Node3D.new()
	match t.kind:
		"gate":
			var p := _box(Vector3(t.hw * 2.0 - 0.3, 2.2, 0.5), Art.mat(Color(0.15, 0.5, 1.0), 0.0, 0.7),
					Vector3(0, 1.2, 0))
			p.name = "P"
			node.add_child(p)
			var arch := Art.scene("res://assets/models/props/gate_frame.glb")
			if arch != null:
				# Built 5 m wide by 3 m tall; fit it to one lane.
				arch.scale = Vector3(t.hw * 2.0 / 5.0, 0.85, 0.8)
				node.add_child(arch)
			else:
				var frame := Art.mat(Color(0.8, 0.9, 1.0), 2.0)
				node.add_child(_box(Vector3(0.12, 2.6, 0.12), frame, Vector3(-t.hw + 0.06, 1.3, 0)))
				node.add_child(_box(Vector3(0.12, 2.6, 0.12), frame, Vector3(t.hw - 0.06, 1.3, 0)))
			var l := _label("", 160, Color(1, 1, 1))
			l.name = "L"
			l.position = Vector3(0, 1.3, 0.35)
			node.add_child(l)
			if t.op == "lock":
				var pu := _power_icon(t.power)
				pu.position = Vector3(0, 2.75, 0)
				node.add_child(pu)
				var nm := _label(Levels.POWER_NAMES[t.power], 80, Color(1, 1, 1))
				nm.name = "N"
				nm.position = Vector3(0, 4.3, 0)
				node.add_child(nm)
				var glow := OmniLight3D.new()
				glow.light_color = Art.POWER_COLOR[t.power]
				glow.light_energy = 2.5
				glow.omni_range = 5.0
				glow.position = Vector3(0, 2.5, 0.6)
				node.add_child(glow)
		"barrier":
			var wreck := Art.scene("res://assets/models/props/barrier.glb")
			if wreck != null:
				# Built 4.4 m wide; fit it to one lane.
				wreck.scale = Vector3(t.hw * 2.0 / 4.4, 0.9, 0.9)
				node.add_child(wreck)
			else:
				node.add_child(_box(Vector3(t.hw * 2.0, 1.2, 0.8), Art.mat(Color(0.55, 0.25, 0.12)),
						Vector3(0, 0.6, 0)))
			var l := _label("", 130, Color(1, 0.95, 0.8))
			l.name = "L"
			l.position = Vector3(0, 1.7, 0)
			node.add_child(l)
		"cage":
			var color: Color = Art.POWER_COLOR[t.power]
			var cage: Node3D = Art.scene("res://assets/models/props/cage.glb")
			if cage == null:
				cage = Node3D.new()
				cage.add_child(_box(Vector3(2.0, 2.2, 2.0), Art.mat(Color(0.1, 0.1, 0.12), 0.0, 0.55),
						Vector3(0, 1.1, 0)))
				var bar := Art.mat(Color(1.0, 0.8, 0.2), 2.5)
				for bx in [-1.0, -0.33, 0.33, 1.0]:
					cage.add_child(_box(Vector3(0.1, 2.3, 0.1), bar, Vector3(bx, 1.15, 1.0)))
				cage.add_child(_box(Vector3(2.2, 0.12, 2.2), bar, Vector3(0, 2.3, 0)))
			cage.name = "C"
			node.add_child(cage)
			var icon := _power_icon(t.power)
			icon.position = Vector3(0, 0.45, 0)
			node.add_child(icon)
			var light := OmniLight3D.new()
			light.light_color = color
			light.light_energy = 3.0
			light.omni_range = 6.0
			light.position = Vector3(0, 1.5, 0)
			node.add_child(light)
			var l := _label("", 130, Color(1.0, 0.85, 0.3))
			l.name = "L"
			l.position = Vector3(0, 3.0, 0)
			node.add_child(l)
			var nm := _label(Levels.POWER_NAMES[t.power], 60, Color(1, 1, 1))
			nm.name = "N"
			nm.position = Vector3(0, 3.8, 0)
			node.add_child(nm)
		"boss":
			var model := Art.scene("res://assets/models/%s/%s.glb" % [t.boss_kind, t.boss_kind])
			if model != null:
				model.name = "M"
				model.scale = Vector3.ONE * BOSS_SCALE
				node.add_child(model)
				_play_anim(model, "Idle", true)
				_add_rage_glow(node)
				node.position = Vector3(t.x, 0, t.z)
				add_child(node)
				_nodes[t] = node
				return
			var b: Dictionary = Art.BOSS[t.boss_kind]
			var h: float = b["h"]
			var m := Art.mat(b["color"])
			var body := MeshInstance3D.new()
			var cm := CapsuleMesh.new()
			cm.radius = t.hw
			cm.height = h
			body.mesh = cm
			body.material_override = m
			body.position = Vector3(0, h * 0.5, 0)
			node.add_child(body)
			var head := MeshInstance3D.new()
			var sm := SphereMesh.new()
			sm.radius = t.hw * 0.55
			sm.height = t.hw * 1.1
			head.mesh = sm
			head.material_override = Art.mat(Color(0.5, 0.65, 0.4))
			head.position = Vector3(0, h + t.hw * 0.25, 0)
			node.add_child(head)
			var eyes := Art.mat(Color(1.0, 0.1, 0.05), 6.0)
			for ex in [-0.3, 0.3]:
				node.add_child(_box(Vector3(0.2, 0.12, 0.1), eyes,
						Vector3(ex * t.hw, h + t.hw * 0.3, t.hw * 0.52)))
	node.position = Vector3(t.x, 0, t.z)
	add_child(node)
	_nodes[t] = node


func _on_target_removed(t: Target, killed: bool) -> void:
	if _nodes.has(t):
		(_nodes[t] as Node3D).queue_free()
		_nodes.erase(t)
	if not killed:
		return
	match t.kind:
		"barrier":
			_flash(Vector3(t.x, 0.6, t.z), 1.6, Color(0.9, 0.5, 0.2))
		"boss":
			_flash(Vector3(t.x, 3.0, t.z), 9.0, Color(1.0, 0.6, 0.2))
			_shake = 2.0
		"brute":
			_flash(Vector3(t.x, 0.9, t.z), 1.4, Color(0.5, 0.1, 0.1))
		_:
			if t.is_zombie:
				# Burned zombies go up in a puff of fire; shot ones in a spray of red.
				if sim.weapon == "flame" and t.z > -Sim.FLAME_REACH - 1.0:
					_flash(Vector3(t.x, 0.7, t.z), 0.9, Color(1.0, 0.45, 0.1))
				else:
					_flash(Vector3(t.x, 0.4, t.z), 0.45, Color(0.5, 0.08, 0.08))


func _on_cage_opened(t: Target) -> void:
	if t.kind == "gate":
		_flash(Vector3(t.x, 2.6, t.z), 2.4, Art.POWER_COLOR[t.power])
		return
	if _nodes.has(t):
		var node: Node3D = _nodes[t]
		node.get_node("C").queue_free()
		node.get_node("L").queue_free()
		_flash(Vector3(t.x, 1.2, t.z), 2.2, Color(1.0, 0.85, 0.3))


## A line of text over the squad saying what the gate it took gave or cost.
func _on_gate_taken(t: Target, soldiers: int, surplus_dmg: float) -> void:
	var parts: Array[String] = []
	if soldiers != 0:
		parts.append("%+d" % soldiers)
	if surplus_dmg > 0.0:
		parts.append("FULL SQUAD: DMG +%.2f" % surplus_dmg)
	var good := soldiers >= 0
	match t.op:
		"dmg":
			parts.append("DAMAGE +%.1f" % (t.v / 10.0))
			good = true
		"rate":
			parts.append("FIRE RATE +%d%%" % t.v)
			good = true
		"pierce":
			parts.append("PIERCE +%d" % t.v)
			good = true
		"shield":
			parts.append("SHIELD +%d" % t.v)
			good = true
	if parts.is_empty():
		return
	var l := _label("\n".join(parts), 90, Color(0.5, 1.0, 0.55) if good else Color(1.0, 0.35, 0.3))
	l.position = Vector3(sim.squad_x, 4.2, -0.6)
	l.render_priority = 4
	l.outline_render_priority = 3
	add_child(l)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(l, "position:y", 6.2, 1.1).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tw.tween_property(l, "modulate:a", 0.0, 0.4).set_delay(0.7)
	tw.tween_property(l, "outline_modulate:a", 0.0, 0.4).set_delay(0.7)
	tw.chain().tween_callback(l.queue_free)


func _on_powerup(kind: String) -> void:
	_flash(Vector3(sim.squad_x, 1.0, 0.5), 3.0, Art.POWER_COLOR[kind])
	if kind == "airstrike":
		_shake = 1.5
		for i in 6:
			_flash(Vector3(randf_range(-4, 4), 0.5, randf_range(-35, -4)), 5.0, Color(1.0, 0.6, 0.2))


func _on_explosion(pos: Vector3, radius: float) -> void:
	if is_equal_approx(radius, Sim.ROCKET_RADIUS):
		# Rocket hit: a hot core inside a wider fireball.
		_flash(pos + Vector3(0, 0.6, 0), radius * 1.3, Color(1.0, 0.5, 0.1))
		_flash(pos + Vector3(0, 0.6, 0), radius * 0.6, Color(1.0, 0.95, 0.7))
	else:
		_flash(pos + Vector3(0, 0.5, 0), radius, Color(1.0, 0.65, 0.2))
	_shake = maxf(_shake, 0.25 + radius * 0.2)


## Half health: the boss roars, flashes red and keeps a pulsing red glow; the Colossus grows.
func _on_boss_enraged(t: Target) -> void:
	_boss_anim("Hit")
	_flash(Vector3(t.x, 3.0, t.z), 7.0, Color(1.0, 0.1, 0.05))
	_flash(Vector3(t.x, 3.0, t.z), 4.0, Color(1.0, 0.8, 0.6))
	_shake = maxf(_shake, 1.6)
	if not _nodes.has(t):
		return
	var node: Node3D = _nodes[t]
	_enraged = true
	if t.boss_kind == "colossus":
		var model := node.get_node_or_null("M") as Node3D
		if model != null:
			create_tween().tween_property(model, "scale", Vector3.ONE * BOSS_SCALE * 1.12, 1.2) \
					.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## The glow is on the boss from the start, unseen, so its shader is ready when the boss rages.
func _add_rage_glow(node: Node3D) -> void:
	_rage_mat = StandardMaterial3D.new()
	_rage_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_rage_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_rage_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_rage_mat.albedo_color = Color(1.0, 0.12, 0.05, 0.0)
	for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		mi.material_overlay = _rage_mat


func _on_boss_burrowed(t: Target) -> void:
	_flash(Vector3(t.x, 0.6, t.z), 4.5, Color(0.45, 0.36, 0.26))
	_shake = maxf(_shake, 0.8)


func _on_boss_surfaced(t: Target) -> void:
	_flash(Vector3(t.x, 0.8, t.z), 5.5, Color(0.5, 0.4, 0.28))
	_flash(Vector3(t.x, 1.2, t.z), 3.0, Color(0.8, 1.0, 0.3))
	_shake = maxf(_shake, 1.4)
	_boss_anim("Spawn")


## A thrown bomb: a dark casing with a blinking red light, and a ring where it will land.
func _on_bomb_thrown(b: Dictionary) -> void:
	var bn := Node3D.new()
	var body := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 0.32
	s.height = 0.64
	body.mesh = s
	body.material_override = Art.mat(Color(0.22, 0.25, 0.18))
	bn.add_child(body)
	var cap := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.12
	c.bottom_radius = 0.14
	c.height = 0.2
	cap.mesh = c
	cap.material_override = Art.mat(Color(0.35, 0.33, 0.3))
	cap.position = Vector3(0, 0.36, 0)
	bn.add_child(cap)
	var blink := MeshInstance3D.new()
	blink.name = "Blink"
	var bs := SphereMesh.new()
	bs.radius = 0.09
	bs.height = 0.18
	blink.mesh = bs
	blink.material_override = Art.mat(Color(1.0, 0.1, 0.05), 8.0)
	blink.position = Vector3(0, 0.48, 0)
	bn.add_child(blink)
	bn.position = Vector3(float(b["x0"]), 1.0, float(b["z0"]))
	add_child(bn)
	var ring := MeshInstance3D.new()
	var rm := TorusMesh.new()
	rm.inner_radius = Sim.BOMB_RADIUS - 0.25
	rm.outer_radius = Sim.BOMB_RADIUS
	ring.mesh = rm
	var m := Art.mat(Color(1.0, 0.35, 0.1), 0.0, 0.25)
	m.no_depth_test = true
	ring.material_override = m
	ring.scale = Vector3(1.0, 0.05, 1.0)
	ring.position = Vector3(float(b["x"]), 0.05, float(b["z"]))
	add_child(ring)
	_bombs[int(b["id"])] = [bn, ring]


## The bomb's blast: a white-hot core, a big fireball, a smoke cloud, a flash of light and a hard shake.
func _on_bomb_landed(pos: Vector3) -> void:
	_flash(pos + Vector3(0, 0.8, 0), Sim.BOMB_RADIUS * 0.55, Color(1.0, 0.95, 0.75))
	_flash(pos + Vector3(0, 1.0, 0), Sim.BOMB_RADIUS * 1.25, Color(1.0, 0.45, 0.08))
	var smoke := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 1.0
	s.height = 2.0
	smoke.mesh = s
	# Smoke rises once the fireball has faded, so it never reads as a dark hole inside the fire.
	var sm := Art.mat(Color(0.42, 0.4, 0.38), 0.0, 0.01)
	smoke.material_override = sm
	smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	smoke.position = pos + Vector3(0, 1.5, 0)
	smoke.scale = Vector3.ONE * 3.0
	add_child(smoke)
	var tw := create_tween()
	tw.tween_interval(0.22)
	tw.tween_property(sm, "albedo_color:a", 0.4, 0.15)
	tw.set_parallel(true)
	tw.tween_property(smoke, "scale", Vector3(5.5, 4.0, 5.5), 1.3).set_ease(Tween.EASE_OUT)
	tw.tween_property(smoke, "position:y", 4.5, 1.3)
	tw.tween_property(sm, "albedo_color:a", 0.0, 1.3).set_delay(0.15)
	tw.chain().tween_callback(smoke.queue_free)
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.6, 0.25)
	light.light_energy = 10.0
	light.omni_range = 16.0
	light.position = pos + Vector3(0, 2.0, 0)
	add_child(light)
	var lt := create_tween()
	lt.tween_property(light, "light_energy", 0.0, 0.5)
	lt.tween_callback(light.queue_free)
	_shake = maxf(_shake, 2.2)


func _on_member_lost(pos: Vector3) -> void:
	_flash(pos + Vector3(0, 0.4, 0), 0.5, Color(1.0, 0.15, 0.1))


## The flamethrower jet and the lights that flicker with each weapon.
func _build_weapon_fx() -> void:
	_flame = GPUParticles3D.new()
	_flame.amount = 380
	_flame.lifetime = 0.6
	_flame.emitting = false
	_flame.local_coords = true  # the jet stays on the squad as it steers
	_flame.visibility_aabb = AABB(Vector3(-5, -1, -16), Vector3(10, 7, 18))
	_flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(1.2, 0.15, 0.2)
	pm.direction = Vector3(0, 0.08, -1)
	# Spread matches the burn zone in Sim: about 2.4 m either side at 8 m out.
	pm.spread = 11.0
	pm.initial_velocity_min = 22.0
	pm.initial_velocity_max = 26.0
	pm.gravity = Vector3(0, 2.5, 0)
	pm.damping_min = 6.0
	pm.damping_max = 9.0
	pm.angle_min = -180.0
	pm.angle_max = 180.0
	pm.scale_min = 0.5
	pm.scale_max = 0.9
	var sc := Curve.new()
	sc.add_point(Vector2(0.0, 0.35))
	sc.add_point(Vector2(0.5, 1.4))
	sc.add_point(Vector2(1.0, 2.2))
	var sct := CurveTexture.new()
	sct.curve = sc
	pm.scale_curve = sct
	var g := Gradient.new()
	# Yellow-hot at the nozzle, orange, red, then dark smoke.
	g.set_color(0, Color(1.0, 0.85, 0.35, 0.9))
	g.set_color(1, Color(0.12, 0.1, 0.09, 0.0))
	g.add_point(0.18, Color(1.0, 0.5, 0.06, 0.8))
	g.add_point(0.5, Color(0.85, 0.18, 0.02, 0.6))
	g.add_point(0.8, Color(0.25, 0.12, 0.08, 0.35))
	var gt := GradientTexture1D.new()
	gt.gradient = g
	pm.color_ramp = gt
	_flame.process_material = pm
	var quad := QuadMesh.new()
	quad.size = Vector2(0.9, 0.9)
	var qm := StandardMaterial3D.new()
	qm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	qm.blend_mode = BaseMaterial3D.BLEND_MODE_MIX
	qm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	qm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	qm.vertex_color_use_as_albedo = true
	qm.albedo_texture = _soft_dot()
	qm.cull_mode = BaseMaterial3D.CULL_DISABLED
	quad.material = qm
	_flame.draw_pass_1 = quad
	add_child(_flame)

	_flame_light = OmniLight3D.new()
	_flame_light.light_color = Color(1.0, 0.5, 0.15)
	_flame_light.omni_range = 9.0
	_flame_light.light_energy = 0.0
	add_child(_flame_light)
	_muzzle = OmniLight3D.new()
	_muzzle.omni_range = 5.0
	_muzzle.light_energy = 0.0
	add_child(_muzzle)


## A round, soft-edged white dot for fire particles.
func _soft_dot() -> Texture2D:
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.45, Color(1, 1, 1, 0.75))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 64
	t.height = 64
	return t


func _update_weapon_fx(_dt: float) -> void:
	var firing := sim.count() > 0 and not sim.over
	var front := Vector3(sim.squad_x, 0.9, -0.2)
	var flaming := firing and sim.weapon == "flame" and sim.firing_weapon
	_flame.emitting = flaming
	_flame.position = front
	(_flame.process_material as ParticleProcessMaterial).emission_box_extents.x = maxf(0.3, sim.formation_hw())
	_flame_light.position = front + Vector3(0, 0.8, -3.5)
	_flame_light.light_energy = (3.5 + randf() * 2.0) if flaming else 0.0
	# Muzzle light: a fast yellow strobe for the minigun, an orange pulse per rocket.
	_muzzle.position = front + Vector3(0, 0.6, -0.6)
	if firing and sim.weapon == "minigun" and sim.firing_weapon:
		_muzzle.light_color = Color(1.0, 0.85, 0.4)
		_muzzle.light_energy = randf_range(1.5, 4.0)
	elif firing and sim.weapon == "rocket" and sim.firing_weapon and sim.shots_this_step > 0:
		_muzzle.light_color = Color(1.0, 0.45, 0.15)
		_muzzle.light_energy = 5.0
	else:
		_muzzle.light_energy = maxf(0.0, _muzzle.light_energy - 0.6)


## A quick expanding, fading ball of light.
func _flash(pos: Vector3, radius: float, color: Color) -> void:
	var mi := MeshInstance3D.new()
	if _flash_mesh == null:
		_flash_mesh = SphereMesh.new()
		_flash_mesh.radius = 1.0
		_flash_mesh.height = 2.0
		_flash_mesh.radial_segments = 12
		_flash_mesh.rings = 6
	mi.mesh = _flash_mesh
	var m := Art.mat(color, 0.0, 0.8)
	mi.material_override = m
	mi.position = pos
	mi.scale = Vector3.ONE * radius * 0.3
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", Vector3.ONE * radius, 0.3).set_ease(Tween.EASE_OUT)
	tw.tween_property(m, "albedo_color:a", 0.0, 0.3)
	tw.chain().tween_callback(mi.queue_free)


func _on_telegraph_added(tg: Dictionary) -> void:
	if String(tg["type"]) == "lanes":
		var bk := sim.boss.boss_kind if sim.boss != null else ""
		_boss_anim("Charge" if bk == "warden" else "Slam")
	var node := Node3D.new()
	var m := Art.mat(Color(1.0, 0.1, 0.05), 0.0, 0.3)
	m.no_depth_test = true
	var type: String = tg["type"]
	match type:
		"circle":
			var mi := MeshInstance3D.new()
			var c := CylinderMesh.new()
			var r: float = tg["r"]
			c.top_radius = r
			c.bottom_radius = r
			c.height = 0.04
			mi.mesh = c
			mi.material_override = m
			mi.position = Vector3(float(tg["x"]), 0.04, float(tg["z"]))
			node.add_child(mi)
		"lanes":
			var lanes: Array = tg["lanes"]
			for lane: int in lanes:
				node.add_child(_box(Vector3(Sim.LANE_W - 0.1, 0.04, 34.0), m.duplicate(),
						Vector3(Sim.lane_x(lane), 0.04, -5.0)))
	add_child(node)
	_tele[int(tg["id"])] = node


func _on_telegraph_fired(tg: Dictionary) -> void:
	var id: int = tg["id"]
	if _tele.has(id):
		(_tele[id] as Node3D).queue_free()
		_tele.erase(id)
	_shake = maxf(_shake, 0.9)
	var type: String = tg["type"]
	if type == "circle":
		# Acid splashes green; the Colossus's thrown slab of road lands in a burst of grit.
		var col := Color(0.55, 0.45, 0.35) if tg.get("rock", false) else Color(0.5, 1.0, 0.2)
		_flash(Vector3(float(tg["x"]), 0.3, float(tg["z"])), float(tg["r"]) * (1.3 if tg.get("rock", false) else 1.0), col)
	else:
		var lanes: Array = tg["lanes"]
		for lane: int in lanes:
			_flash(Vector3(Sim.lane_x(lane), 0.5, 1.0), 3.0, Color(1.0, 0.3, 0.1))
