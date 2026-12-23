extends SceneTree
## Cages take all their points before they open, every weapon can shoot a power-up gate open,
## soldiers a full squad can't take become damage, and a boss smash takes a capped share.
## Run: godot --headless --path . -s tests/run_targets.gd

var failed := false


func _check(what: String, ok: bool) -> void:
	print("%s   %s" % [what, "ok" if ok else "FAIL"])
	failed = failed or not ok


func _sim(events: Array, squad: int, extra: Dictionary = {}) -> Sim:
	var level := {"name": "test", "events": events, "start_squad": squad, "boss": "warden",
			"length": 900.0, "toughen": 0.0, "ambient": 0.0}
	level.merge(extra)
	return Sim.new(level, 1)


func _init() -> void:
	# 1. A cage opens after exactly its points in damage, not on the first hit.
	var s := _sim([{"d": 40.0, "t": "cage", "lane": 1, "hp": 60, "power": "shield"}], 10)
	s.step(1.0 / 60.0, 0.0)
	var cage := s.targets[0]
	s._damage(cage, 59.0)
	var shut := not cage.free
	s._damage(cage, 1.0)
	_check("60-point cage: shut after 59 damage, open after 60", shut and cage.free)

	# 2. Every weapon opens a power-up gate it can reach.
	for weapon in ["", "minigun", "rocket", "flame"]:
		var g := _sim([{"d": 40.0, "t": "gates", "g": [null, {"op": "lock", "v": -10, "power": "shield"}, null]}], 10)
		if weapon != "":
			g._collect(weapon)
		for i in 60 * 6:
			g.step(1.0 / 60.0, 0.0)
		_check("power-up gate shot with %s: opened" % (weapon if weapon != "" else "rifles"), g.shield == 12)

	# 3. A full squad turns extra soldiers into damage; a squad with room doesn't.
	for squad in [70, 80]:
		var f := _sim([{"d": 4.0, "t": "gates", "g": [null, {"op": "add", "v": 10}, null]}], squad)
		for i in 60:
			f.step(1.0 / 60.0, 0.0)
		var want := 1.0 if squad == 70 else 1.0 + 10 * Sim.SURPLUS_DMG
		_check("+10 with %d soldiers: squad %d, damage %.2f" % [squad, f.count(), f.dmg],
				f.count() == 80 and is_equal_approx(f.dmg, want))

	# 4. A smash on the squad's lane takes at most the level's share.
	var b := _sim([], 60, {"smash": 0.33})
	b._telegraph({"type": "lanes", "lanes": [0, 1, 2], "t": 0.1, "dur": 0.1})
	for i in 12:
		b.step(1.0 / 60.0, 0.0)
	_check("smash with a 33%% cap: 60 soldiers, %d left" % b.count(), b.count() == 40)

	print("FAILED" if failed else "all target tests passed")
	quit(1 if failed else 0)
