extends SceneTree
## The bomb: kills a crowd where it lands, uses a charge, and recharges over time.
## Run: godot --headless --path . -s tests/run_bomb.gd


func _init() -> void:
	var failed := false
	var level := {"name": "test", "start_squad": 20, "boss": "warden", "length": 400.0,
			"toughen": 0.0, "ambient": 0.0, "events": []}
	var sim := Sim.new(level, 1)
	sim.trigger = false
	# A tight crowd of 30 walkers sitting where the bomb will land.
	for i in 30:
		sim._add_zombie("walker", randf_range(-1.5, 1.5), Sim.BOMB_Z - Sim.SPEED * Sim.BOMB_FLIGHT + randf_range(-1.0, 1.0))
	for t in sim.targets:
		t.hp = 20.0  # out of reach of a few rifle rounds, not of the bomb
	var before := sim.kills
	var ok1: bool = sim.throw_bomb() and sim.bombs == 0
	for i in int(Sim.BOMB_FLIGHT * 60.0) + 2:
		sim.step(1.0 / 60.0, 0.0)
	var killed := sim.kills - before
	ok1 = ok1 and killed >= 25
	print("bomb on a crowd of 30: killed %d, bombs left %d   %s" % [killed, sim.bombs, "ok" if ok1 else "FAIL"])
	var ok2: bool = not sim.throw_bomb()
	print("throw with no bombs left refused   %s" % ("ok" if ok2 else "FAIL"))
	for i in int(Sim.BOMB_RECHARGE * 60.0) + 5:
		sim.step(1.0 / 60.0, 0.0)
	var ok3: bool = sim.bombs == 1
	print("after %.0f s a bomb is ready again: bombs %d   %s" % [Sim.BOMB_RECHARGE, sim.bombs, "ok" if ok3 else "FAIL"])
	failed = not (ok1 and ok2 and ok3)
	print("FAILED" if failed else "all bomb tests passed")
	quit(1 if failed else 0)
