extends SceneTree
## Headless playthrough of every level with the bot.
## Run: godot --headless --path . -s tests/run_sim.gd [-- LEVEL]


func _init() -> void:
	var failed := false
	# After `--`, a level number (1-3) plays just that level, so the three can run side by side.
	var only := OS.get_cmdline_user_args()
	for level in Levels.count():
		if not only.is_empty() and int(only[0]) != level + 1:
			continue
		for seed_value in [1, 2, 3]:
			var sim := Sim.new(Levels.build(level), seed_value)
			var peak := 0
			var steps := 0
			var lost := [0]
			sim.member_lost.connect(func(_p: Vector3) -> void: lost[0] += 1)
			while not sim.over and steps < 60 * 600:
				if Bot.bomb(sim):
					sim.throw_bomb()
				sim.step(1.0 / 60.0, Bot.steer(sim))
				peak = maxi(peak, sim.count())
				steps += 1
			var boss_hp := -1.0
			if sim.boss != null:
				boss_hp = sim.boss.hp
			print("level %d seed %d: %s  time %.0fs  squad %d (peak %d)  lost %d  kills %d  score %d  boss hp %.0f  dmg %.1f rate %.2f pierce %d" % [
					level + 1, seed_value,
					("WON" if sim.won else ("LOST" if sim.over else "TIMEOUT")),
					sim.time, sim.count(), peak, lost[0], sim.kills, sim.score, boss_hp, sim.dmg, sim.rate, sim.pierce])
			if not sim.over:
				failed = true
	quit(1 if failed else 0)
