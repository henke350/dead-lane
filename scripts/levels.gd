class_name Levels
extends RefCounted
## Level data: a list of events, each placed at a distance along the road.
## The road has three lanes (0 = left, 1 = middle, 2 = right).
##
## Levels are built from "choice rows": every row offers three different
## things, one per lane, and each has a price. More soldiers are both guns
## and lives; upgrades multiply every gun you have and will have; the best
## rewards sit behind something dangerous or cost soldiers outright.

const NAMES: Array[String] = ["Dead End Avenue", "The Hive Blocks", "Colossus Bridge"]
const BOSSES: Array[String] = ["warden", "brood", "colossus"]
const BOSS_NAMES := {"warden": "The Warden", "brood": "Brood Mother", "colossus": "The Colossus"}
const POWERS: Array[String] = ["minigun", "reinforce", "rocket", "shield", "flame", "airstrike"]
const POWER_NAMES := {
	"minigun": "Minigun", "rocket": "Rocket launcher", "flame": "Flamethrower",
	"reinforce": "Reinforcements", "airstrike": "Airstrike", "shield": "Shield",
}
const ROW_GAP := 30.0
## Every walker and runner horde is this much bigger than its base count.
const HORDE_MUL := 1.8
## Per-level horde size: level 1 is the warm-up, so its hordes are smaller.
const EASE := [0.85, 1.35, 1.0]
## Per level: the largest share of the squad one boss smash or charge can take.
const SMASH := [0.33, 0.6, 0.6]


static func count() -> int:
	return NAMES.size()


## Text shown on a gate.
static func gate_text(t: Target) -> String:
	var s := ""
	match t.op:
		"mul":
			s = "x%d" % t.v
		"dmg":
			s = "DMG\n+%.1f" % (t.v / 10.0)
		"rate":
			s = "RATE\n+%d%%" % t.v
		"pierce":
			s = "PIERCE\n+%d" % t.v
		"shield":
			s = "SHIELD\n+%d" % t.v
		"lock":
			# Once open, the name above the gate says what dropped out.
			s = "" if t.free else "%d" % t.v
		_:
			s = "%+d" % t.v
	if t.cost > 0:
		s += "\ncost %d" % t.cost
	return s


static func build(level: int) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1000 + level * 77
	var ev: Array[Dictionary] = []
	var rows := 14 + level * 4
	var d := 45.0
	var pw := level
	# The first row is always a plain head-count choice so nobody starts dead.
	_row(ev, d, rng, [{"op": "add", "v": 6}, {"op": "add", "v": 3}, {"op": "mul", "v": 2}])
	d += ROW_GAP
	for i in range(1, rows):
		var tier := float(i) / rows  # 0 at the start, 1 near the boss
		var big := 4 + level + int(tier * 5)
		match i % 7:
			1:
				# Soldiers now, or an upgrade that pays back later.
				_row(ev, d, rng, [
					{"op": "add", "v": big},
					{"op": "dmg", "v": 3},
					{"op": "rate", "v": 20}])
				ev.append(_horde(d + 12.0, "walker", 12 + int(i * (2.5 + level * 1.5)), rng))
			2:
				# The double sits behind a barrier; the safe lanes pay little.
				var lanes := _shuffled(rng)
				_put(ev, d, lanes[0], {"op": "mul", "v": 2})
				ev.append({"d": d - 5.0, "t": "barrier", "lane": lanes[0], "hp": 15 + i * 8 + level * 10})
				_put(ev, d, lanes[1], _lock(d, level, pw))
				pw += 1
				_put(ev, d, lanes[2], {"op": "add", "v": -6 - level, "shoot": true})
				ev.append(_horde(d + 12.0, "runner", 6 + level * 3 + i / 2, rng))
			3:
				# A caged power-up to shoot free, soldiers, or a lane full of zombies with pierce behind it.
				var lanes := _shuffled(rng)
				ev.append({"d": d, "t": "cage", "lane": lanes[0], "hp": 24 + i * 5 + level * 12,
						"power": POWERS[pw % POWERS.size()]})
				pw += 1
				_put(ev, d, lanes[1], {"op": "add", "v": big - 2})
				_put(ev, d, lanes[2], {"op": "pierce", "v": 1})
				ev.append(_lane_horde(d - 8.0, "walker", 12 + i * 2 + level * 5, lanes[2]))
				if level >= 1 and tier > 0.3:
					ev.append(_horde(d + 10.0, "spitter", level, rng))
			4:
				# Pay soldiers for power.
				_row(ev, d, rng, [
					{"op": "dmg", "v": 6, "cost": 6 + level * 2},
					{"op": "rate", "v": 40, "cost": 6 + level * 2},
					{"op": "add", "v": 4 + level}])
				ev.append(_horde(d + 10.0, "walker", 10 + int(i * (2.0 + level * 1.5)), rng))
				if i >= 6 or level >= 1:
					ev.append(_horde(d + 16.0, "brute", 1 + (level if i >= 10 else 0), rng))
			5:
				# A strip of small bonuses with a brute walking down it.
				var lanes := _shuffled(rng)
				for k in 5:
					_put(ev, d + k * 3.0, lanes[0], {"op": "add", "v": 2 + level})
				ev.append(_lane_horde(d - 4.0, "brute", 1 + level / 2, lanes[0]))
				_put(ev, d + 6.0, lanes[1], {"op": "shield", "v": 8})
				ev.append(_lane_horde(d + 2.0, "runner", 5 + level * 2, lanes[2]))
			6:
				# Shoot the gates up, or shoot the horde coming with them.
				_row(ev, d, rng, [
					{"op": "add", "v": -8 - level * 2, "shoot": true},
					{"op": "add", "v": -3 - level, "shoot": true},
					_lock(d, level, pw)])
				pw += 1
				ev.append(_horde(d - 6.0, "walker", 14 + i * 3 + level * 6, rng))
				if level >= 1:
					ev.append(_horde(d + 8.0, "bloater", 1 + level, rng))
			0:
				# Everything at once: three strong picks, each with its own cost.
				var lanes := _shuffled(rng)
				_put(ev, d, lanes[0], {"op": "mul", "v": 2})
				ev.append(_lane_horde(d - 7.0, "brute", 1 + level, lanes[0]))
				ev.append(_lane_horde(d - 4.0, "walker", 10 + i * 2 + level * 5, lanes[0]))
				_put(ev, d, lanes[1], {"op": "dmg", "v": 3})
				_put(ev, d, lanes[2], {"op": "pierce", "v": 1, "cost": 4 + level * 2})
				ev.append(_horde(d + 10.0, "runner", 4 + level * 3, rng))
		d += ROW_GAP
	# Last pick before the boss.
	_row(ev, d, rng, [
		{"op": "add", "v": 12 + level * 4},
		{"op": "shield", "v": 15 + level * 5},
		{"op": "dmg", "v": 5}])
	ev.append({"d": d + 40.0, "t": "boss", "kind": BOSSES[level]})
	# Hordes start small and grow toward the boss.
	for e in ev:
		if e["t"] == "horde" and (e["kind"] == "walker" or e["kind"] == "runner"):
			var ramp := 0.15 + 2.0 * pow(float(e["d"]) / d, 1.5)
			e["n"] = maxi(4, int(float(e["n"]) * ramp * HORDE_MUL * EASE[level] / (1.0 + level * 0.1)))
	ev.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["d"]) < float(b["d"]))
	return {
		"name": NAMES[level], "events": ev, "start_squad": 5,
		"boss": BOSSES[level], "length": d + 40.0, "toughen": 10.0 + level * 1.5, "ambient": 5.0 + level * 1.0,
		"smash": SMASH[level],
	}


## A power-up gate. It starts negative and costs that many soldiers; shoot it up to zero
## and the power-up drops out instead.
static func _lock(d: float, level: int, pw: int) -> Dictionary:
	return {"op": "lock", "v": -(8 + level * 3 + int(d * 0.02)), "power": POWERS[pw % POWERS.size()]}


static func _shuffled(rng: RandomNumberGenerator) -> Array[int]:
	var lanes: Array[int] = [0, 1, 2]
	for i in range(2, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp := lanes[i]
		lanes[i] = lanes[j]
		lanes[j] = tmp
	return lanes


## Three gates across the road in a random lane order.
static func _row(ev: Array[Dictionary], d: float, rng: RandomNumberGenerator, gates: Array) -> void:
	var lanes := _shuffled(rng)
	var g: Array = [null, null, null]
	for i in 3:
		g[lanes[i]] = gates[i]
	ev.append({"d": d, "t": "gates", "g": g})


## One gate in one lane.
static func _put(ev: Array[Dictionary], d: float, lane: int, gate: Dictionary) -> void:
	var g: Array = [null, null, null]
	g[lane] = gate
	ev.append({"d": d, "t": "gates", "g": g})


static func _horde(d: float, kind: String, n: int, rng: RandomNumberGenerator) -> Dictionary:
	return {"d": d, "t": "horde", "kind": kind, "n": n, "x": rng.randf_range(-2.5, 2.5),
			"spread": 2.7, "deep": 8.0}


static func _lane_horde(d: float, kind: String, n: int, lane: int) -> Dictionary:
	return {"d": d, "t": "horde", "kind": kind, "n": n, "x": 0.0, "lane": lane, "deep": 6.0}
