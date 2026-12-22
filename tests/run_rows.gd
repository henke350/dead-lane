extends SceneTree
## A row of gates and cages gives the squad one thing, even on a lane line.
## Run: godot --headless --path . -s tests/run_rows.gd


func _run(events: Array, steer_x: float) -> Sim:
	var level := {"name": "test", "events": events, "start_squad": 20, "boss": "warden",
			"length": 200.0, "toughen": 0.0, "ambient": 0.0}
	var sim := Sim.new(level, 1)
	sim.squad_x = steer_x
	for i in 60 * 8:
		sim.step(1.0 / 60.0, steer_x)
	return sim


func _init() -> void:
	var failed := false
	var line := Sim.lane_x(0) + Sim.LANE_W * 0.5  # the line between lanes 0 and 1
	# Two gates placed one at a time at the same distance (as in "x2 behind a barrier").
	var two_puts: Array = [
		{"d": 40.0, "t": "gates", "g": [{"op": "add", "v": 10}, null, null]},
		{"d": 40.0, "t": "gates", "g": [null, {"op": "add", "v": 7}, null]},
	]
	for x in [line, line - 0.01, line + 0.01, Sim.lane_x(0), Sim.lane_x(1)]:
		var sim := _run(two_puts.duplicate(true), x)
		var gained := sim.count() - 20
		var ok := gained == 10 or gained == 7
		print("two gates, squad at x=%.2f: +%d  %s" % [x, gained, "ok" if ok else "FAIL (took both?)"])
		failed = failed or not ok
	# A freed cage next to a gate in the same row: one or the other, never both.
	var cage_row: Array = [
		{"d": 40.0, "t": "cage", "lane": 0, "hp": 1, "power": "reinforce"},
		{"d": 40.0, "t": "gates", "g": [null, {"op": "add", "v": 7}, null]},
	]
	for x in [line, Sim.lane_x(0), Sim.lane_x(1)]:
		var events := cage_row.duplicate(true)
		var sim := _run(events, x)
		var gained := sim.count() - 20
		# Reinforcements give 15; the gate gives 7.
		var ok := gained == 15 or gained == 7 or gained == 0
		print("cage + gate, squad at x=%.2f: +%d  %s" % [x, gained, "ok" if ok else "FAIL (took both?)"])
		failed = failed or not ok
	# Gates at different distances (the strip of small bonuses) can all be taken.
	var strip: Array = []
	for k in 3:
		strip.append({"d": 40.0 + k * 3.0, "t": "gates", "g": [{"op": "add", "v": 2}, null, null]})
	var s := _run(strip, Sim.lane_x(0))
	var ok_strip := s.count() - 20 == 6
	print("strip of 3 x +2 in one lane: +%d  %s" % [s.count() - 20, "ok" if ok_strip else "FAIL"])
	failed = failed or not ok_strip
	print("FAILED" if failed else "all row tests passed")
	quit(1 if failed else 0)
