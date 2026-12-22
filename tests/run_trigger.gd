extends SceneTree
## Power-up weapons fire only while the special-weapon button is held.
## Run: godot --headless --path . -s tests/run_trigger.gd


func _run(kind: String, held: bool) -> Sim:
	var level := {"name": "test", "start_squad": 20, "boss": "warden", "length": 400.0,
			"toughen": 0.0, "ambient": 0.0,
			"events": [{"d": 30.0, "t": "horde", "kind": "walker", "n": 60, "x": 0.0, "spread": 2.0, "deep": 8.0}]}
	var sim := Sim.new(level, 1)
	sim._collect(kind)
	for i in 60 * 6:
		sim.trigger = held
		sim.step(1.0 / 60.0, 0.0)
	return sim


func _init() -> void:
	var failed := false
	for kind in ["minigun", "rocket", "flame"]:
		var idle := _run(kind, false)
		var held := _run(kind, true)
		var ok: bool = is_equal_approx(idle.ammo, idle.ammo_max) and idle.weapon == kind \
				and (held.ammo < held.ammo_max or held.weapon == "")
		print("%-8s button up: ammo %.0f/%.0f   button held: ammo %.0f   %s" % [kind, idle.ammo,
				idle.ammo_max, maxf(held.ammo, 0.0), "ok" if ok else "FAIL"])
		failed = failed or not ok
	print("FAILED" if failed else "all trigger tests passed")
	quit(1 if failed else 0)
