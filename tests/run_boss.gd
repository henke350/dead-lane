extends SceneTree
## Boss phases and aiming: phase 2 starts at half health and can't be skipped, the Brood
## Mother burrows to another lane, and following the boss hits it much more than standing still.
## Run: godot --headless --path . -s tests/run_boss.gd


func _boss_sim(kind: String, squad: int) -> Sim:
	var level := {"name": "test", "start_squad": squad, "boss": kind, "length": 400.0,
			"toughen": 0.0, "ambient": 0.0, "events": [{"d": 1.0, "t": "boss", "kind": kind}]}
	var sim := Sim.new(level, 7)
	sim.trigger = false
	# Walk the boss up to where it fights.
	while sim.boss == null or sim.boss.z < Sim.BOSS_HOLD_Z:
		sim.step(1.0 / 60.0, 0.0)
		sim.telegraphs.clear()
	return sim


## Boss damage share dealt in `secs` seconds, steering with `steer` (a Callable on the sim).
## Boss attacks are switched off so only the aiming counts.
func _damage_share(kind: String, secs: float, steer: Callable) -> float:
	var sim := _boss_sim(kind, 60)
	var hp0 := sim.boss.hp
	for i in int(secs * 60.0):
		sim.telegraphs.clear()
		sim.step(1.0 / 60.0, steer.call(sim))
	return (hp0 - sim.boss.hp) / sim.boss.max_hp


func _init() -> void:
	var failed := false

	# 1. A huge hit stops at half health and starts phase 2.
	for kind in ["warden", "brood", "colossus"]:
		var sim := _boss_sim(kind, 20)
		var enraged := [false]
		sim.boss_enraged.connect(func(_t: Target) -> void: enraged[0] = true)
		sim._damage(sim.boss, sim.boss.max_hp * 0.9)
		var b := sim.boss
		var ok: bool = enraged[0] and b.phase == 2 and is_equal_approx(b.hp, b.max_hp * 0.5) and not b.solid
		for i in int((Sim.BOSS_RAGE_TIME + 0.1) * 60.0):
			sim.telegraphs.clear()
			sim.step(1.0 / 60.0, 0.0)
		ok = ok and b.solid and b.state == ""
		print("%-8s 90%% hit stops at half health, phase 2, roars then fights   %s" % [kind, "ok" if ok else "FAIL"])
		failed = failed or not ok

	# 2. In phase 2 the Brood Mother burrows (can't be hit) and comes up in another lane.
	var bs := _boss_sim("brood", 20)
	bs._damage(bs.boss, bs.boss.max_hp * 0.6)
	var seen_burrow := false
	var lanes := {"down": -1, "up": -1}  # a Dictionary, so the signal handlers can write to it
	bs.boss_burrowed.connect(func(t: Target) -> void: lanes["down"] = Sim.lane_of(t.x))
	bs.boss_surfaced.connect(func(t: Target) -> void: lanes["up"] = Sim.lane_of(t.x))
	for i in 60 * 12:
		bs.telegraphs.clear()
		bs.step(1.0 / 60.0, 0.0)
		if bs.boss.state == "burrow":
			seen_burrow = seen_burrow or not bs.boss.solid
		if int(lanes["up"]) >= 0:
			break
	var ok2: bool = seen_burrow and int(lanes["down"]) >= 0 and int(lanes["up"]) >= 0 and lanes["up"] != lanes["down"]
	print("brood    burrows (can't be hit), goes down in lane %d, comes up in lane %d   %s" % [int(lanes["down"]) + 1,
			int(lanes["up"]) + 1, "ok" if ok2 else "FAIL"])
	failed = failed or not ok2

	# 3. Aiming matters: following the boss does far more damage than standing in a side lane.
	for kind in ["warden", "colossus"]:
		var follow := _damage_share(kind, 12.0, func(s: Sim) -> float: return s.boss.x)
		var still := _damage_share(kind, 12.0, func(_s: Sim) -> float: return Sim.lane_x(0))
		var ok3 := follow > still * 1.5
		print("%-8s 12 s of fire: following it %d%% of its health, standing in the left lane %d%%   %s" % [kind,
				int(follow * 100.0), int(still * 100.0), "ok" if ok3 else "FAIL"])
		failed = failed or not ok3

	print("FAILED" if failed else "all boss tests passed")
	quit(1 if failed else 0)
