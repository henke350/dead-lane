class_name Bot
extends RefCounted
## A simple auto-player used for automated playthroughs and demos.


static func steer(sim: Sim) -> float:
	# Dodge telegraphed attacks first. Lane attacks can come in a row (a sweep, a double
	# charge), so stand in the lane whose next hit is furthest off; nearest lane on a tie.
	var next_hit: Array[float] = [INF, INF, INF]
	var any_lanes := false
	for tg in sim.telegraphs:
		if String(tg["type"]) == "lanes":
			any_lanes = true
			for lane: int in tg["lanes"]:
				next_hit[lane] = minf(next_hit[lane], float(tg["t"]))
	if any_lanes:
		# Only lanes it can reach in time without crossing a lane that is hit on the way.
		var here := Sim.lane_of(sim.squad_x)
		var best_x := sim.squad_x
		var best := -1.0
		var best_d := INF
		for lane in Sim.LANES:
			var lx := Sim.lane_x(lane)
			var d := absf(lx - sim.squad_x)
			var arrive := d / 14.0 + 0.1
			var ok := lane == here or next_hit[lane] > arrive + 0.15
			var step := 1 if lane > here else -1
			var k := here + step
			while ok and lane != here and k != lane:
				ok = next_hit[k] > arrive
				k += step
			if not ok:
				continue
			if next_hit[lane] > best + 0.05 or (absf(next_hit[lane] - best) <= 0.05 and d < best_d):
				best = next_hit[lane]
				best_d = d
				best_x = lx
		return best_x
	for tg in sim.telegraphs:
		if String(tg["type"]) == "circle":
			var cx: float = tg["x"]
			var off := float(tg["r"]) + sim.formation_hw() + 0.4
			# Dodge to whichever side has room: at the edge of the road, the other way.
			var lim := Sim.ROAD_HW - sim.formation_hw() - 0.3
			var side := 1.0 if sim.squad_x >= cx else -1.0
			if absf(cx + side * off) > lim:
				side = -side
			return cx + side * off
	# In a boss fight, keep the boss in the line of fire.
	var b := sim.boss
	if b != null and b.alive and b.solid and b.z >= Sim.BOSS_HOLD_Z - 0.5:
		return b.x
	# Then the nearest gate pair: pick the better outcome.
	var best_gate: Target = null
	var best_val := -INF
	var gate_z := -INF
	for t in sim.targets:
		if t.alive and t.kind == "gate" and not t.passed and t.z > -22.0:
			if t.z > gate_z + 0.5:
				gate_z = t.z
				best_gate = null
				best_val = -INF
			if absf(t.z - gate_z) <= 0.5:
				var val := _value(sim, t)
				for o in sim.targets:
					if o.alive and absf(o.x - t.x) < 1.0 and o.z > t.z - 12.0:
						if o.kind == "barrier":
							val -= o.hp * 0.6
						elif o.kind == "brute":
							val -= 6.0
				if val > best_val:
					best_val = val
					best_gate = t
	if best_gate != null:
		return best_gate.x
	# Then a power-up cage.
	for t in sim.targets:
		if t.alive and t.kind == "cage" and not t.passed and t.z > -40.0:
			return t.x
	# Otherwise line up with the nearest zombie, but keep clear of brutes when small.
	var nearest: Target = null
	for t in sim.targets:
		if t.alive and (t.is_zombie or t.kind == "boss") and (nearest == null or t.z > nearest.z):
			nearest = t
	if nearest != null:
		if nearest.kind == "brute" and sim.count() < 25 and nearest.z > -12.0:
			return nearest.x + (3.5 if nearest.x < 0.0 else -3.5)
		return nearest.x
	return 0.0


## True when a bomb thrown now would be worth it: a big crowd where it lands, or the boss.
static func bomb(sim: Sim) -> bool:
	if sim.bombs <= 0 or not sim.bombs_flying.is_empty():
		return false
	var c := Vector2(sim.squad_x, Sim.BOMB_Z)
	var b := sim.boss
	if b != null and b.alive and b.solid and b.z >= Sim.BOSS_HOLD_Z and absf(b.x - c.x) <= Sim.BOMB_RADIUS + b.hw:
		return true
	var n := 0
	for t in sim.targets:
		# Where the zombie will be when the bomb lands.
		if t.alive and t.is_zombie and Vector2(t.x, t.z + Sim.SPEED * Sim.BOMB_FLIGHT).distance_to(c) <= Sim.BOMB_RADIUS:
			n += 1
	return n >= 14


## Rough worth of a gate, in soldiers.
static func _value(sim: Sim, t: Target) -> float:
	var n := float(sim.count())
	var room := float(Sim.MAX_SQUAD) - n
	var val := 0.0
	match t.op:
		"mul":
			val = minf(n * (t.v - 1), room)
		"dmg":
			val = n * 0.6 * (t.v / 10.0) / sim.dmg
		"rate":
			val = n * 0.6 * (t.v / 100.0) / sim.rate
		"pierce":
			val = n * 0.25 / (1.0 + sim.pierce)
		"shield":
			val = t.v * 0.7
		"lock":
			# Worth it if the squad can shoot it open in the time left; otherwise it costs soldiers.
			var need := -t.v * Sim.GATE_HITS_PER_POINT - t.hits
			val = 18.0 if t.free else (6.0 if need < n * sim.dmg * sim.rate * 0.6 * (-t.z / Sim.SPEED) else float(t.v))
		_:
			val = minf(float(t.v), room) + (4.0 if t.shoot else 0.0)
	return val - t.cost