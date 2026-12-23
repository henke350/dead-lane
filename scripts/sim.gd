class_name Sim
extends RefCounted
## The game rules, with no drawing. The world scrolls toward +Z past the squad,
## which stays near z = 0 and only moves sideways.

signal target_added(t: Target)
signal target_removed(t: Target, killed: bool)
signal member_lost(pos: Vector3)
signal explosion(pos: Vector3, radius: float)
signal telegraph_added(tg: Dictionary)
signal telegraph_fired(tg: Dictionary)
signal powerup_collected(kind: String)
signal cage_opened(t: Target)
signal gate_passed(good: bool)
## What the squad got from the gate it took: soldiers gained or lost, and the damage gained
## from soldiers it had no room for.
signal gate_taken(t: Target, soldiers: int, surplus_dmg: float)
signal finished(won: bool)
signal bomb_thrown(b: Dictionary)
signal bomb_landed(pos: Vector3)
signal boss_enraged(t: Target)
signal boss_burrowed(t: Target)
signal boss_surfaced(t: Target)

const ROAD_HW := 5.0
const SPEED := 8.0
const SPAWN_AHEAD := 48.0
const MAX_SQUAD := 80
## A full squad has no room for more soldiers; each one it can't take adds this much damage
## instead, so soldier gates are still worth something at the cap.
const SURPLUS_DMG := 0.005
const LANES := 3
const LANE_W := ROAD_HW * 2.0 / LANES
const COLS := 6  # keeps the formation about one lane wide
const SPACING := 0.55
const ROW_SPACING := 0.44
const FIRE_INTERVAL := 0.4
const BULLET_SPEED := 32.0
const BULLET_RANGE := 26.0  # short, so the fight happens close where you can see it
const FAN := 3.5
const BIN_W := 0.5
## Targets are sorted into a grid of BIN_W x 1 m cells each step, so a bullet only checks what
## is right in front of it. The grid covers the road from GRID_Z0 to GRID_Z0 + GRID_ROWS.
const GRID_Z0 := -34.0  # past BULLET_RANGE: a bullet that pierces a brute comes out behind it
const GRID_ROWS := 44
const BOSS_HOLD_Z := -14.0
## Below this share of health a boss switches to its second phase.
const BOSS_PHASE2_AT := 0.5
## Roaring into phase 2: the boss can't be hurt for this long.
const BOSS_RAGE_TIME := 1.6
## How bosses move between lanes: seconds between moves and metres per second,
## in phase 1 and in phase 2.
const BOSS_MOVE := {
	"warden": {"hop1": 3.2, "spd1": 3.0, "hop2": 1.3, "spd2": 9.0},
	"brood": {"hop1": 3.6, "spd1": 2.5, "hop2": 2.6, "spd2": 4.0},
	"colossus": {"hop1": 3.8, "spd1": 2.0, "hop2": 2.4, "spd2": 4.0},
}
## Brood Mother, phase 2: seconds above ground between burrows, and seconds under the road.
const BROOD_BURROW_EVERY := 5.5
const BROOD_BURROW_TIME := 2.2
## The Colossus steps closer in phase 2.
const COLOSSUS_HOLD_Z2 := -11.0
## Gates and cages that went by untaken are cleared once they are this far behind the squad.
const PASSED_GONE_Z := 14.0
const GATE_HITS_PER_POINT := 3.0
const GATE_MAX := 25
const ROCKET_RADIUS := 1.5
const FLAME_REACH := 12.0
## The bomb: thrown on its own button, lands BOMB_Z ahead of the squad after BOMB_FLIGHT seconds.
const BOMB_MAX := 3
const BOMB_RECHARGE := 18.0
const BOMB_RADIUS := 4.0
const BOMB_DAMAGE := 40.0
const BOMB_BOSS_SHARE := 0.15  # a direct hit on a boss also takes this share of its health
const BOMB_FLIGHT := 0.75
const BOMB_Z := -13.0

const ZSTATS := {
	"walker": {"hp": 2.0, "r": 0.6, "spd": 1.5, "dmg": 1, "pts": 10},
	"runner": {"hp": 1.0, "r": 0.52, "spd": 6.0, "dmg": 1, "pts": 15},
	"brute": {"hp": 30.0, "r": 1.5, "spd": 0.8, "dmg": 6, "pts": 100},
	"spitter": {"hp": 4.0, "r": 0.7, "spd": 0.0, "dmg": 1, "pts": 40},
	"bloater": {"hp": 8.0, "r": 1.0, "spd": 1.0, "dmg": 0, "pts": 30},
}
const BOSS_STATS := {
	"warden": {"hp": 5500.0, "hw": 1.8},
	"brood": {"hp": 12000.0, "hw": 2.2},
	"colossus": {"hp": 22000.0, "hw": 2.6},
}
## Power-up weapons carry limited ammo, spent only while there is something to shoot:
## minigun rounds, rockets, and flamethrower fuel (in percent).
const AMMO := {"minigun": 300.0, "rocket": 22.0, "flame": 100.0}
## Ammo spent per second of firing.
const AMMO_USE := {"minigun": 32.0, "rocket": 2.5, "flame": 16.0}

var rng := RandomNumberGenerator.new()
var level_def: Dictionary
var events: Array
var ev_i: int = 0
var dist: float = 0.0
var time: float = 0.0
var squad_x: float = 0.0
var mem := PackedVector2Array()  # each member: (x, z)
var targets: Array[Target] = []
var bx := PackedFloat32Array()
var bz := PackedFloat32Array()
var bvx := PackedFloat32Array()  # sideways speed, so fire fans out with distance
var brocket := PackedByteArray()  # 0 rifle, 1 rocket, 2 minigun
var bpierce := PackedByteArray()
var telegraphs: Array[Dictionary] = []
var weapon: String = ""
var ammo: float = 0.0
var ammo_max: float = 1.0
var firing_weapon: bool = false  # the power-up weapon is firing this step (not plain rifles)
## The special-weapon button is held: the power-up weapon fires only then. Rifles always fire.
var trigger: bool = true
var bombs: int = 1
var bomb_charge: float = 0.0  # 0..1 toward the next bomb
var bombs_flying: Array[Dictionary] = []  # each: x0, z0 (thrown from), x, z (lands at), t, dur
var shield: int = 0
var dmg: float = 1.0  # damage per bullet
var rate: float = 1.0  # fire-rate multiplier
var pierce: int = 0  # extra zombies a bullet passes through
var score: int = 0
var kills: int = 0
var over: bool = false
var won: bool = false
var boss: Target = null
var shots_this_step: int = 0

var _used_pairs: Dictionary = {}
var _fire_acc: float = 0.0
var _amb_acc: float = 0.0
var _fire_idx: int = 0
var _dirty: bool = false
var _tg_id: int = 0
var _bomb_id: int = 0
var _later_q: Array = []  # each: [time, Callable]
var _bins: Array[Array] = []  # grid cells, row by row
var _bins_used: PackedInt32Array = []  # cells filled last step, to empty again


func _init(level: Dictionary, seed_value: int = 1) -> void:
	rng.seed = seed_value
	level_def = level
	events = level["events"]
	var n: int = level["start_squad"]
	for i in n:
		mem.append(_slot(i, n))
	var nb := int(ROAD_HW * 2.0 / BIN_W) + 1
	for i in nb * GRID_ROWS:
		_bins.append([])


func count() -> int:
	return mem.size()


static func lane_x(lane: int) -> float:
	return (lane - (LANES - 1) * 0.5) * LANE_W


static func lane_of(x: float) -> int:
	return clampi(int((x + ROAD_HW) / LANE_W), 0, LANES - 1)


func formation_hw() -> float:
	return (mini(COLS, maxi(1, mem.size())) - 1) * 0.5 * SPACING


func depth() -> float:
	@warning_ignore("integer_division")
	var rows := (maxi(1, mem.size()) - 1) / COLS
	return 0.3 + rows * ROW_SPACING


func _slot(i: int, n: int) -> Vector2:
	@warning_ignore("integer_division")
	var row := i / COLS
	var col := i % COLS
	var in_row := mini(COLS, n - row * COLS)
	return Vector2(squad_x + (col - (in_row - 1) * 0.5) * SPACING, 0.3 + row * ROW_SPACING)


func step(dt: float, steer_x: float) -> void:
	if over:
		return
	time += dt
	dist += SPEED * dt
	var lim := ROAD_HW - formation_hw() - 0.3
	squad_x = move_toward(squad_x, clampf(steer_x, -lim, lim), 14.0 * dt)
	_spawn_events()
	_spawn_ambient(dt)
	_update_members(dt)
	_fire(dt)
	if firing_weapon:
		ammo -= float(AMMO_USE[weapon]) * dt
		if ammo <= 0.0:
			weapon = ""
	_update_targets(dt)
	_update_bullets(dt)
	_update_telegraphs(dt)
	_run_later()
	_update_bombs(dt)
	if _dirty:
		_dirty = false
		targets = targets.filter(func(t: Target) -> bool: return t.alive)
	if mem.is_empty() and not over:
		_finish(false)


# ---------------------------------------------------------------- spawning

func _spawn_events() -> void:
	while ev_i < events.size():
		var e: Dictionary = events[ev_i]
		var ahead: float = float(e["d"]) - dist
		if ahead > SPAWN_AHEAD:
			break
		_spawn(e, -ahead)
		ev_i += 1


## A steady stream of zombies between the set pieces, thickening toward the boss.
func _spawn_ambient(dt: float) -> void:
	if boss != null:
		return
	var frac := minf(1.0, dist / float(level_def["length"]))
	var per_sec: float = float(level_def.get("ambient", 2.0)) * (0.15 + 1.85 * frac)
	_amb_acc += per_sec * dt
	while _amb_acc >= 1.0:
		_amb_acc -= 1.0
		var kind := "runner" if (frac > 0.15 and rng.randf() < 0.15) else "walker"
		_add_zombie(kind, rng.randf_range(-4.6, 4.6), -SPAWN_AHEAD - rng.randf_range(0.0, 3.0))


func _spawn(e: Dictionary, z: float) -> void:
	var type: String = e["t"]
	match type:
		"horde":
			var n: int = e["n"]
			var cx: float = e["x"]
			var spread: float = e.get("spread", 2.5)
			if e.has("lane"):
				cx = lane_x(int(e["lane"]))
				spread = LANE_W * 0.5 - 0.4
			var deep: float = e.get("deep", 5.0)
			var kind: String = e["kind"]
			for i in n:
				var x := clampf(cx + rng.randf_range(-spread, spread), -4.6, 4.6)
				_add_zombie(kind, x, z - rng.randf_range(0.0, deep))
		"gates":
			var gates: Array = e["g"]
			for lane in gates.size():
				if gates[lane] != null:
					_add_gate(gates[lane], lane_x(lane), z, _row_id(e))
		"barrier":
			var t := Target.new()
			t.kind = "barrier"
			t.x = lane_x(int(e["lane"]))
			t.z = z
			t.hw = LANE_W * 0.5 - 0.1
			t.hd = 0.4
			t.hp = e["hp"]
			t.max_hp = t.hp
			_add(t)
		"cage":
			var t := Target.new()
			t.kind = "cage"
			t.x = lane_x(int(e["lane"]))
			t.z = z
			t.hw = 1.0
			t.hd = 1.0
			t.hp = e["hp"]
			t.max_hp = t.hp
			t.power = e["power"]
			t.pair = _row_id(e)
			_add(t)
		"boss":
			var bk: String = e["kind"]
			var s: Dictionary = BOSS_STATS[bk]
			var t := Target.new()
			t.kind = "boss"
			t.boss_kind = bk
			t.z = z
			t.hw = s["hw"]
			t.hd = 1.0
			t.hp = s["hp"]
			t.max_hp = t.hp
			t.cd = 3.0
			t.trickle = 1.0
			t.hop_t = 2.0
			boss = t
			_add(t)


func _add(t: Target) -> void:
	targets.append(t)
	target_added.emit(t)


## Gates and cages at the same distance form one row: the squad gets one thing from it.
static func _row_id(e: Dictionary) -> int:
	return int(round(float(e["d"]) * 4.0))


## True when t is the one thing in its row the squad gets: inside the squad's lane,
## nothing else in the row nearer, and the row not already used.
func _is_pick(t: Target) -> bool:
	if _used_pairs.has(t.pair):
		return false
	var dx := absf(squad_x - t.x)
	if dx > LANE_W * 0.5:
		return false
	for o in targets:
		if o != t and o.alive and o.pair == t.pair and (o.kind == "gate" or o.kind == "cage") \
				and absf(squad_x - o.x) < dx:
			return false
	return true


func _add_gate(g: Dictionary, x: float, z: float, row: int) -> void:
	var t := Target.new()
	t.kind = "gate"
	t.x = x
	t.z = z
	t.hw = LANE_W * 0.5
	t.hd = 0.15
	t.op = g["op"]
	t.v = g["v"]
	t.shoot = g.get("shoot", false)
	t.cost = g.get("cost", 0)
	t.solid = t.shoot
	if t.op == "lock":
		# A power-up gate starts negative (v < 0). Shoot it up to zero and the power-up drops out.
		t.power = g["power"]
		t.solid = true
	t.pair = row
	_add(t)


func _add_zombie(kind: String, x: float, z: float) -> void:
	var s: Dictionary = ZSTATS[kind]
	var t := Target.new()
	t.kind = kind
	t.is_zombie = true
	t.x = x
	t.base_x = x
	t.z = z
	t.hw = s["r"]
	t.hd = s["r"]
	# Zombies toughen as the level goes on, so upgrades matter.
	var tough: float = float(level_def.get("toughen", 0.0)) * pow(minf(1.0, dist / float(level_def["length"])), 2.0)
	if boss != null:
		tough *= 0.3  # the boss is the threat; its helpers are softer
	t.hp = float(s["hp"]) * (1.0 + tough)
	t.max_hp = t.hp
	t.spd = s["spd"]
	t.dmg = s["dmg"]
	t.cd = rng.randf_range(1.0, 2.5)
	t.age = rng.randf_range(0.0, 3.0)
	_add(t)


# ------------------------------------------------------------------- squad

func _update_members(dt: float) -> void:
	var n := mem.size()
	var k := 1.0 - exp(-12.0 * dt)
	for i in n:
		mem[i] = mem[i].lerp(_slot(i, n), k)


## Returns the damage gained from soldiers there was no room for.
func _add_members(n: int) -> float:
	var surplus := maxi(0, n - (MAX_SQUAD - mem.size())) * SURPLUS_DMG
	dmg += surplus
	for i in n:
		if mem.size() >= MAX_SQUAD:
			break
		mem.append(Vector2(squad_x + rng.randf_range(-0.4, 0.4), depth() + 0.6))
	return surplus


## Removes members from the back row; used by gates, ignores the shield.
func _remove_members(n: int) -> void:
	for i in n:
		if mem.is_empty():
			break
		var p := mem[mem.size() - 1]
		member_lost.emit(Vector3(p.x, 0.0, p.y))
		mem.resize(mem.size() - 1)


func _lose_member(i: int) -> void:
	if shield > 0:
		shield -= 1
		return
	var p := mem[i]
	member_lost.emit(Vector3(p.x, 0.0, p.y))
	mem[i] = mem[mem.size() - 1]
	mem.resize(mem.size() - 1)


func _kill_members_in_circle(c: Vector2, r: float) -> void:
	var r2 := r * r
	for i in range(mem.size() - 1, -1, -1):
		if i < mem.size() and mem[i].distance_squared_to(c) <= r2:
			_lose_member(i)


func _kill_nearest_members(c: Vector2, n: int) -> void:
	for k in n:
		if mem.is_empty():
			return
		var best := 0
		var best_d := INF
		for i in mem.size():
			var d := mem[i].distance_squared_to(c)
			if d < best_d:
				best_d = d
				best = i
		_lose_member(best)


# ------------------------------------------------------------------ firing

func _fire(dt: float) -> void:
	shots_this_step = 0
	firing_weapon = false
	if mem.is_empty():
		return
	if weapon == "flame" and trigger:
		for t in targets:
			if t.alive and t.solid and t.kind != "gate" and t.z <= 0.5 and t.z >= -FLAME_REACH \
					and absf(t.x - squad_x) <= 2.6 + t.hw:
				_damage(t, 30.0 * dmg * dt)
				firing_weapon = true
		if firing_weapon:
			# The jet replaces the rifles, so it has to shoot gates up as well.
			for t in targets:
				if t.alive and t.solid and t.kind == "gate" and t.z <= 0.5 and t.z >= -FLAME_REACH \
						and absf(t.x - squad_x) <= t.hw:
					_damage(t, 30.0 * dmg * dt)
			return
	# Heavy weapons only open up when something is in range; otherwise the rifles
	# carry on and the ammo is saved.
	var heavy := (weapon == "minigun" or weapon == "rocket") and trigger and _target_ahead()
	firing_weapon = firing_weapon or heavy
	var interval := FIRE_INTERVAL / rate * (0.3 if heavy and weapon == "minigun" else 1.0)
	_fire_acc += mem.size() * dt / interval
	var shots := mini(int(_fire_acc), 40)
	_fire_acc -= int(_fire_acc)
	var rocket := 0
	if heavy:
		rocket = 1 if weapon == "rocket" else 2
	for s in shots:
		_fire_idx = (_fire_idx + 1) % mem.size()
		var p := mem[_fire_idx]
		bx.append(p.x)
		bz.append(p.y - 0.3)
		bvx.append(rng.randf_range(-FAN, FAN))
		brocket.append(rocket)
		bpierce.append(pierce)
	shots_this_step = shots


## Something solid in front of the squad, within reach of the fanned-out fire.
func _target_ahead() -> bool:
	for t in targets:
		if t.alive and t.solid and t.z < 0.0 and t.z > -BULLET_RANGE \
				and absf(t.x - squad_x) <= 3.5 + t.hw:
			return true
	return false


func _update_bullets(dt: float) -> void:
	@warning_ignore("integer_division")
	var nb := _bins.size() / GRID_ROWS
	for c in _bins_used:
		_bins[c].clear()
	_bins_used.clear()
	if bx.is_empty():
		return
	for t in targets:
		if t.alive and t.solid and t.z + t.hd >= GRID_Z0 and t.z - t.hd < GRID_Z0 + GRID_ROWS:
			var lo := clampi(int((t.x - t.hw + ROAD_HW) / BIN_W), 0, nb - 1)
			var hi := clampi(int((t.x + t.hw + ROAD_HW) / BIN_W), 0, nb - 1)
			var r0 := clampi(int(t.z - t.hd - GRID_Z0), 0, GRID_ROWS - 1)
			var r1 := clampi(int(t.z + t.hd - GRID_Z0), 0, GRID_ROWS - 1)
			for r in range(r0, r1 + 1):
				for c in range(r * nb + lo, r * nb + hi + 1):
					if _bins[c].is_empty():
						_bins_used.append(c)
					_bins[c].append(t)
	var step_z := BULLET_SPEED * dt
	var i := 0
	while i < bx.size():
		var x := bx[i] + bvx[i] * dt
		bx[i] = x
		var z0 := bz[i]
		var z1 := z0 - step_z
		var hit: Target = null
		var best_z := -INF
		var col := clampi(int((x + ROAD_HW) / BIN_W), 0, nb - 1)
		var row1 := clampi(int(z1 - GRID_Z0), 0, GRID_ROWS - 1)
		var row0 := clampi(int(z0 - GRID_Z0), 0, GRID_ROWS - 1)
		for r in range(row1, row0 + 1):
			for t: Target in _bins[r * nb + col]:
				if t.alive and t.solid and absf(x - t.x) <= t.hw \
						and z1 <= t.z + t.hd and z0 >= t.z - t.hd and t.z > best_z:
					best_z = t.z
					hit = t
		if hit != null:
			if brocket[i] == 1:
				_blast(Vector2(x, hit.z), ROCKET_RADIUS, 3.0 * dmg, false)
				if hit.kind == "gate":
					_damage(hit, 3.0 * dmg)  # blasts pass gates by; a direct hit counts
				_remove_bullet(i)
			elif hit.is_zombie and bpierce[i] > 0:
				# Pierce: hurt it and carry on past it.
				_damage(hit, dmg)
				bpierce[i] -= 1
				bz[i] = hit.z - hit.hd - 0.02
				i += 1
			else:
				_damage(hit, dmg)
				_remove_bullet(i)
		elif z1 < -BULLET_RANGE:
			_remove_bullet(i)
		else:
			bz[i] = z1
			i += 1


func _remove_bullet(i: int) -> void:
	var last := bx.size() - 1
	bx[i] = bx[last]
	bz[i] = bz[last]
	bvx[i] = bvx[last]
	brocket[i] = brocket[last]
	bpierce[i] = bpierce[last]
	bx.resize(last)
	bz.resize(last)
	bvx.resize(last)
	brocket.resize(last)
	bpierce.resize(last)


# ------------------------------------------------------------------ damage

func _damage(t: Target, amount: float) -> void:
	if not t.alive:
		return
	match t.kind:
		"gate" when t.op == "lock":
			if t.free:
				return
			t.hits += amount
			while t.hits >= GATE_HITS_PER_POINT and t.v < 0:
				t.hits -= GATE_HITS_PER_POINT
				t.v += 1
			if t.v >= 0:
				t.solid = false
				t.free = true
				cage_opened.emit(t)
		"gate":
			t.hits += amount
			while t.hits >= GATE_HITS_PER_POINT:
				t.hits -= GATE_HITS_PER_POINT
				t.v = mini(t.v + 1, GATE_MAX)
		"cage":
			if t.free:
				return
			t.hp -= amount
			if t.hp <= 0.0:
				t.solid = false
				t.free = true
				cage_opened.emit(t)
		_:
			if t.kind == "boss" and t.phase == 1 and t.hp - amount <= t.max_hp * BOSS_PHASE2_AT:
				# Nothing skips phase 2: the hit stops at half health and the boss changes.
				t.hp = t.max_hp * BOSS_PHASE2_AT
				_enrage(t)
				return
			t.hp -= amount
			if t.hp <= 0.0:
				_kill(t)


func _kill(t: Target) -> void:
	if not t.alive:
		return
	t.alive = false
	_dirty = true
	target_removed.emit(t, true)
	if t.is_zombie:
		kills += 1
		var s: Dictionary = ZSTATS[t.kind]
		score += int(s["pts"])
		if t.kind == "bloater" and not t.quiet:
			_blast(Vector2(t.x, t.z), 2.2, 10.0, true)
	elif t.kind == "boss":
		score += 500
		_finish(true)
	elif t.kind == "barrier":
		score += 5


func _remove(t: Target) -> void:
	if not t.alive:
		return
	t.alive = false
	_dirty = true
	target_removed.emit(t, false)


func _blast(c: Vector2, radius: float, dmg: float, hurts_squad: bool) -> void:
	explosion.emit(Vector3(c.x, 0.0, c.y), radius)
	for t in targets:
		if t.alive and t.solid and t.kind != "gate":
			var reach := radius + t.hw
			if Vector2(t.x, t.z).distance_squared_to(c) <= reach * reach:
				_damage(t, dmg)
	if hurts_squad:
		_kill_members_in_circle(c, radius)


# ----------------------------------------------------------------- targets

func _update_targets(dt: float) -> void:
	var n := targets.size()
	for i in n:
		var t := targets[i]
		if not t.alive:
			continue
		t.age += dt
		match t.kind:
			"gate":
				t.z += SPEED * dt
				if not t.passed and t.z >= 0.0:
					_pass_gate(t)
				elif t.passed and t.z > PASSED_GONE_Z:
					_remove(t)
			"barrier":
				t.z += SPEED * dt
				if t.z + t.hd >= 0.2:
					_hit_barrier(t)
			"cage":
				t.z += SPEED * dt
				if not t.passed and t.z >= 0.4:
					if t.free and _is_pick(t):
						_used_pairs[t.pair] = true
						_collect(t.power)
						_remove(t)
					else:
						_pass_by(t)
				elif t.passed and t.z > PASSED_GONE_Z:
					_remove(t)
			"boss":
				_update_boss(t, dt)
			_:
				_update_zombie(t, dt)


func _pass_gate(t: Target) -> void:
	if _is_pick(t):
		_used_pairs[t.pair] = true
		var before := mem.size()
		var surplus := 0.0
		if t.cost > 0:
			_remove_members(t.cost)
		match t.op:
			"lock":
				if t.free:
					_collect(t.power)
				else:
					_remove_members(-t.v)
			"mul":
				surplus = _add_members(mem.size() * (t.v - 1))
			"dmg":
				dmg += t.v / 10.0
			"rate":
				rate += t.v / 100.0
			"pierce":
				pierce += t.v
			"shield":
				shield += t.v
			_:
				if t.v >= 0:
					surplus = _add_members(t.v)
				else:
					_remove_members(-t.v)
		gate_passed.emit(t.free if t.op == "lock" else (t.op != "add" or t.v >= 0))
		gate_taken.emit(t, mem.size() - before, surplus)
		_remove(t)
	else:
		_pass_by(t)


## A gate or cage the squad didn't take stays in view and scrolls on past, so it's
## clear which one was taken. It can no longer be shot or taken.
func _pass_by(t: Target) -> void:
	t.passed = true
	t.solid = false


func _hit_barrier(t: Target) -> void:
	# Costs one soldier per point left on it, but never more than half the squad.
	var need := mini(int(ceil(t.hp)), int(ceil(mem.size() * 0.5)))
	for i in range(mem.size() - 1, -1, -1):
		if need <= 0:
			break
		if i < mem.size() and absf(mem[i].x - t.x) <= t.hw + 0.15:
			_lose_member(i)
			need -= 1
	t.alive = false
	_dirty = true
	target_removed.emit(t, true)


func _collect(kind: String) -> void:
	score += 50
	match kind:
		"minigun", "rocket", "flame":
			weapon = kind
			ammo_max = AMMO[kind]
			ammo = ammo_max
		"reinforce":
			_add_members(15)
		"shield":
			shield += 12
		"airstrike":
			for t in targets:
				if t.alive and t.is_zombie:
					t.quiet = true
					_kill(t)
			if boss != null and boss.alive:
				_damage(boss, boss.max_hp * 0.15)
	powerup_collected.emit(kind)


func _update_zombie(t: Target, dt: float) -> void:
	match t.kind:
		"spitter":
			t.z = minf(t.z + SPEED * dt, -20.0)
			if t.z >= -30.0:
				t.cd -= dt
				if t.cd <= 0.0:
					t.cd = 3.2
					_telegraph({"type": "circle", "x": squad_x, "z": depth() * 0.5 + 0.3,
							"r": 1.3, "t": 1.3, "dur": 1.3, "fx": t.x, "fz": t.z})
			return
		"runner":
			# Runners weave in from anywhere on the road.
			t.base_x = move_toward(t.base_x, _nearest_column(t.base_x), (4.0 if t.z > -14.0 else 1.6) * dt)
			t.x = clampf(t.base_x + sin(t.age * 5.0) * (0.4 if t.z > -6.0 else 1.2), -4.7, 4.7)
		_:
			# Every zombie closes in on the squad: a shamble from afar, a lunge when close.
			var pull := 3.2 if t.z > -10.0 else 0.9
			t.x = move_toward(t.x, _nearest_column(t.x), pull * dt)
	t.z += (SPEED + t.spd) * dt
	if t.z + t.hw < 0.1:
		return
	if t.z > depth() + 2.0:
		_remove(t)
		return
	var c := Vector2(t.x, t.z)
	var reach := t.hw + 0.3
	var reach2 := reach * reach
	var touching := false
	for i in mem.size():
		if mem[i].distance_squared_to(c) <= reach2:
			touching = true
			break
	if not touching:
		return
	if t.kind == "bloater":
		_kill(t)
	else:
		_kill_nearest_members(c, t.dmg)
		_remove(t)


## The x of the squad's column nearest to x: where a zombie at x heads to bite.
func _nearest_column(x: float) -> float:
	var hw := formation_hw()
	return clampf(x, squad_x - hw, squad_x + hw)


## Where the boss stands while it fights.
func boss_hold(t: Target) -> float:
	return COLOSSUS_HOLD_Z2 if t.boss_kind == "colossus" and t.phase == 2 else BOSS_HOLD_Z


func _update_boss(t: Target, dt: float) -> void:
	var hold := boss_hold(t)
	if t.z < hold:
		t.z = minf(t.z + SPEED * dt * (1.0 if t.phase == 1 else 0.25), hold)
		if t.phase == 1 and t.z < hold:
			return
	t.trickle -= dt
	if t.trickle <= 0.0:
		t.trickle = 1.0
		_add_zombie("walker", rng.randf_range(-4.5, 4.5), -44.0)
	match t.state:
		"rage":
			t.state_t -= dt
			if t.state_t <= 0.0:
				t.state = ""
				t.solid = true
				t.cd = 0.8
			return
		"burrow":
			# Under the road she can't be hit; she tunnels to another lane.
			t.state_t -= dt
			t.x = move_toward(t.x, t.base_x, 6.0 * dt)
			if t.state_t <= 0.0:
				t.x = t.base_x
				t.state = ""
				t.solid = true
				t.cd = 1.2
				t.hop_t = 2.5
				t.burrow_t = BROOD_BURROW_EVERY
				for i in 10:
					_add_zombie("runner", t.x + rng.randf_range(-1.5, 1.5), t.z + 2.0 + rng.randf_range(0.0, 2.0))
				boss_surfaced.emit(t)
			return
	_move_boss(t, dt)
	if t.boss_kind == "brood" and t.phase == 2:
		t.burrow_t -= dt
		if t.burrow_t <= 0.0:
			t.state = "burrow"
			t.state_t = BROOD_BURROW_TIME
			t.solid = false
			t.base_x = _other_lane_x(t.x)
			boss_burrowed.emit(t)
			return
	t.cd -= dt
	if t.cd > 0.0:
		return
	t.attack_n += 1
	var hpf := t.hp / t.max_hp
	match t.boss_kind:
		"warden":
			if t.phase == 1:
				t.cd = lerpf(2.0, 4.0, hpf)
				# Charges down the lane the squad is standing in.
				_telegraph({"type": "lanes", "lanes": [lane_of(squad_x)], "t": 1.2, "dur": 1.2})
			else:
				t.cd = 2.6
				_telegraph({"type": "lanes", "lanes": [lane_of(squad_x)], "t": 1.0, "dur": 1.0})
				# A second charge follows into whichever lane the squad dodged to.
				_later(0.55, func() -> void:
					if t.alive and t.state == "":
						_telegraph({"type": "lanes", "lanes": [lane_of(squad_x)], "t": 0.9, "dur": 0.9}))
		"brood":
			t.cd = lerpf(2.0, 4.0, hpf) if t.phase == 1 else 2.2
			for i in 6:
				_add_zombie("walker", rng.randf_range(-4.5, 4.5), t.z + 1.5 - rng.randf_range(0.0, 3.0))
			_add_zombie("bloater", rng.randf_range(-4.0, 4.0), t.z + 1.5 - rng.randf_range(0.0, 3.0))
			if t.phase == 2 and t.attack_n % 2 == 0:
				# Spits acid where the squad stands.
				_telegraph({"type": "circle", "x": squad_x, "z": depth() * 0.5 + 0.3,
						"r": 1.4, "t": 1.2, "dur": 1.2, "fx": t.x, "fz": t.z})
		"colossus":
			if t.phase == 1:
				t.cd = lerpf(2.0, 4.0, hpf)
				_telegraph({"type": "lanes", "lanes": _all_lanes_but(rng.randi_range(0, LANES - 1)), "t": 1.7, "dur": 1.7})
			else:
				match t.attack_n % 3:
					0:
						# Sweep: the lanes are smashed one after another, left to right or right to left.
						t.cd = 3.6
						var right := rng.randi() % 2 == 0
						for k in LANES:
							var lane := k if right else LANES - 1 - k
							_telegraph({"type": "lanes", "lanes": [lane], "t": 1.0 + 0.6 * k, "dur": 1.0 + 0.6 * k})
					1:
						# Hurls a slab of road at the squad.
						t.cd = 2.6
						_telegraph({"type": "circle", "x": squad_x, "z": depth() * 0.5 + 0.3,
								"r": 1.7, "t": 1.1, "dur": 1.1, "fx": t.x, "fz": t.z, "rock": true})
					_:
						t.cd = 2.8
						_telegraph({"type": "lanes", "lanes": _all_lanes_but(rng.randi_range(0, LANES - 1)), "t": 1.4, "dur": 1.4})


## Half health: the boss roars, can't be hurt for a moment, then fights its second way.
func _enrage(t: Target) -> void:
	t.phase = 2
	t.state = "rage"
	t.state_t = BOSS_RAGE_TIME
	t.solid = false
	t.hop_t = 0.0
	t.burrow_t = 3.0
	t.attack_n = 0
	boss_enraged.emit(t)


## Bosses don't stand still: they move to another lane every few seconds.
func _move_boss(t: Target, dt: float) -> void:
	var m: Dictionary = BOSS_MOVE[t.boss_kind]
	var hop: float = m["hop1"] if t.phase == 1 else m["hop2"]
	var spd: float = m["spd1"] if t.phase == 1 else m["spd2"]
	t.hop_t -= dt
	if t.hop_t <= 0.0:
		t.hop_t = hop * rng.randf_range(0.8, 1.25)
		t.base_x = _other_lane_x(t.x)
	t.x = move_toward(t.x, t.base_x, spd * dt)


func _other_lane_x(x: float) -> float:
	var cur := lane_of(x)
	var choices: Array[int] = []
	for lane in LANES:
		if lane != cur:
			choices.append(lane)
	return lane_x(choices[rng.randi() % choices.size()])


func _all_lanes_but(safe: int) -> Array:
	var lanes: Array = []
	for lane in LANES:
		if lane != safe:
			lanes.append(lane)
	return lanes


## Runs fn after delay seconds of game time.
func _later(delay: float, fn: Callable) -> void:
	_later_q.append([time + delay, fn])


func _run_later() -> void:
	var i := 0
	while i < _later_q.size():
		if time >= float(_later_q[i][0]):
			var fn: Callable = _later_q[i][1]
			_later_q.remove_at(i)
			fn.call()
		else:
			i += 1


# -------------------------------------------------------------- telegraphs

func _telegraph(tg: Dictionary) -> void:
	_tg_id += 1
	tg["id"] = _tg_id
	telegraphs.append(tg)
	telegraph_added.emit(tg)


func _update_telegraphs(dt: float) -> void:
	var i := 0
	while i < telegraphs.size():
		var tg := telegraphs[i]
		tg["t"] = float(tg["t"]) - dt
		if float(tg["t"]) > 0.0:
			i += 1
			continue
		telegraphs.remove_at(i)
		var type: String = tg["type"]
		match type:
			"circle":
				_kill_members_in_circle(Vector2(float(tg["x"]), float(tg["z"])), float(tg["r"]))
			"lanes":
				# One smash takes at most this share of the squad, so a single late dodge hurts
				# without ending the run.
				var lanes: Array = tg["lanes"]
				var left := int(ceil(mem.size() * float(level_def.get("smash", 1.0))))
				for m in range(mem.size() - 1, -1, -1):
					if left > 0 and m < mem.size() and lanes.has(lane_of(mem[m].x)):
						_lose_member(m)
						left -= 1
		telegraph_fired.emit(tg)


# -------------------------------------------------------------------- bomb

## Throws a bomb straight ahead of the squad, if one is ready. Returns true if thrown.
func throw_bomb() -> bool:
	if over or bombs <= 0 or mem.is_empty():
		return false
	bombs -= 1
	_bomb_id += 1
	var b := {"id": _bomb_id, "x0": squad_x, "z0": -0.5, "x": squad_x, "z": BOMB_Z, "t": 0.0, "dur": BOMB_FLIGHT}
	bombs_flying.append(b)
	bomb_thrown.emit(b)
	return true


func _update_bombs(dt: float) -> void:
	if bombs < BOMB_MAX:
		bomb_charge += dt / BOMB_RECHARGE
		if bomb_charge >= 1.0:
			bomb_charge -= 1.0
			bombs += 1
	else:
		bomb_charge = 0.0
	var i := 0
	while i < bombs_flying.size():
		var b := bombs_flying[i]
		b["t"] = float(b["t"]) + dt
		if float(b["t"]) < float(b["dur"]):
			i += 1
			continue
		bombs_flying.remove_at(i)
		var c := Vector2(float(b["x"]), float(b["z"]))
		bomb_landed.emit(Vector3(c.x, 0.0, c.y))
		var hit_boss := boss != null and boss.alive and boss.solid and absf(boss.x - c.x) <= BOMB_RADIUS + boss.hw \
				and absf(boss.z - c.y) <= BOMB_RADIUS + 2.0
		_blast(c, BOMB_RADIUS, BOMB_DAMAGE * dmg, false)
		if hit_boss and boss.alive:
			_damage(boss, boss.max_hp * BOMB_BOSS_SHARE)


func _finish(w: bool) -> void:
	if over:
		return
	over = true
	won = w
	if w:
		score += mem.size() * 50
	finished.emit(w)
