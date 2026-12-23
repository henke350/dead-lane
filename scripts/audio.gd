class_name GameAudio
extends Node
## Plays the ElevenLabs sound effects in response to what happens in a Sim.
## Missing files are skipped, so the game runs without sound too.

const DIR := "res://assets/audio/"
const LOOPS: Array[String] = ["ambience", "zombie_horde", "minigun", "flame"]
const VOLUME := {"shot": -14.0, "zombie_die": -12.0, "soldier_lost": -8.0, "ambience": -10.0,
		"zombie_horde": -16.0, "minigun": -6.0, "flame": -3.0, "explosion": -4.0, "rocket_launch": -5.0,
		"rocket_boom": -6.0, "flame_ignite": -3.0, "minigun_spin": -4.0, "weapon_out": -6.0,
		"bomb_throw": -4.0, "bomb_blast": -1.0,
		"boss_rage": 0.0, "burrow": -2.0}
## Shortest gap in seconds between two plays of the same sound.
const GAP := {"shot": 0.07, "zombie_die": 0.08, "soldier_lost": 0.12, "explosion": 0.15,
		"rocket_launch": 0.16, "rocket_boom": 0.12, "spit": 0.3, "boss_warn": 0.5, "gate_good": 0.1}

## Music and sound effects play on their own buses, so each can be switched off by itself.
const BUSES: Array[String] = ["Music", "Effects"]

var sim: Sim
var _streams: Dictionary = {}
var _pool: Array[AudioStreamPlayer] = []
var _loops: Dictionary = {}
var _last: Dictionary = {}
var _clock: float = 0.0
var _weapon: String = ""
## Music: a theme per level, and one per boss that takes over when the boss arrives.
const MUSIC_DB := -11.0
var _level_music: AudioStreamPlayer
var _boss_music: AudioStreamPlayer


static func set_on(bus: String, on: bool) -> void:
	var i := AudioServer.get_bus_index(bus)
	if i < 0:
		i = AudioServer.bus_count
		AudioServer.add_bus(i)
		AudioServer.set_bus_name(i, bus)
	AudioServer.set_bus_mute(i, not on)


func _ready() -> void:
	for i in 16:
		var p := AudioStreamPlayer.new()
		p.bus = "Effects"
		add_child(p)
		_pool.append(p)
	for n in LOOPS:
		var s := _stream(n)
		if s != null:
			var p := AudioStreamPlayer.new()
			p.bus = "Effects"
			p.stream = s
			p.volume_db = VOLUME.get(n, -6.0)
			add_child(p)
			_loops[n] = p
	_loop("ambience", true)
	# Load every effect now, so the first play of one never causes a hitch.
	for f in ResourceLoader.list_directory(DIR):
		if f.ends_with(".mp3"):
			_stream(f.get_basename())
	var level := Levels.BOSSES.find(String(sim.level_def["boss"]))
	_level_music = _music_player("level%d" % (level + 1))
	_boss_music = _music_player("boss_%s" % sim.level_def["boss"])
	_fade(_level_music, true, 2.0)
	sim.target_added.connect(_on_added)
	sim.target_removed.connect(_on_removed)
	sim.explosion.connect(func(_p: Vector3, r: float) -> void:
		if is_equal_approx(r, Sim.BOMB_RADIUS):
			return  # the bomb has its own blast sound
		play("rocket_boom" if is_equal_approx(r, Sim.ROCKET_RADIUS) else "explosion"))
	sim.bomb_thrown.connect(func(_b: Dictionary) -> void: play("bomb_throw"))
	sim.bomb_landed.connect(func(_p: Vector3) -> void: play("bomb_blast"))
	sim.boss_enraged.connect(func(_t: Target) -> void:
		play("boss_rage")
		# The boss theme speeds up a touch for the second half of the fight.
		if _boss_music != null:
			create_tween().tween_property(_boss_music, "pitch_scale", 1.07, 1.5))
	sim.boss_burrowed.connect(func(_t: Target) -> void: play("burrow"))
	sim.boss_surfaced.connect(func(_t: Target) -> void:
		play("burrow")
		play("boss_roar", 0.0))
	sim.member_lost.connect(func(_p: Vector3) -> void: play("soldier_lost"))
	sim.gate_passed.connect(func(good: bool) -> void: play("gate_good" if good else "gate_bad"))
	sim.cage_opened.connect(func(_t: Target) -> void: play("cage_break"))
	sim.powerup_collected.connect(_on_powerup)
	sim.telegraph_added.connect(_on_telegraph)
	sim.telegraph_fired.connect(func(tg: Dictionary) -> void:
		if String(tg["type"]) == "lanes":
			play("boss_attack"))
	sim.finished.connect(func(won: bool) -> void:
		for n: String in _loops:
			_loop(n, false)
		_fade(_level_music, false, 1.0)
		_fade(_boss_music, false, 1.0)
		play("win" if won else "lose"))


## A looping music player for assets/audio/music/<name>.mp3, or null if the file is missing.
func _music_player(n: String) -> AudioStreamPlayer:
	var path := DIR + "music/" + n + ".mp3"
	if not ResourceLoader.exists(path):
		return null
	var s := load(path) as AudioStreamMP3
	if s == null:
		return null
	s.loop = true
	var p := AudioStreamPlayer.new()
	p.bus = "Music"
	p.stream = s
	p.volume_db = -60.0
	add_child(p)
	return p


## Fades a music player in (starting it) or out (stopping it at the end).
func _fade(p: AudioStreamPlayer, on: bool, secs: float) -> void:
	if p == null:
		return
	if on and not p.playing:
		p.volume_db = -40.0
		p.play()
	var tw := create_tween()
	tw.tween_property(p, "volume_db", MUSIC_DB if on else -60.0, secs)
	if not on:
		tw.tween_callback(p.stop)


func _stream(n: String) -> AudioStream:
	if _streams.has(n):
		return _streams[n]
	var path := DIR + n + ".mp3"
	var s: AudioStream = null
	if ResourceLoader.exists(path):
		s = load(path)
		var mp3 := s as AudioStreamMP3
		if mp3 != null:
			mp3.loop = LOOPS.has(n)
	_streams[n] = s
	return s


func play(n: String, pitch_spread: float = 0.08) -> void:
	var s := _stream(n)
	if s == null:
		return
	var gap: float = GAP.get(n, 0.0)
	if _clock - float(_last.get(n, -10.0)) < gap:
		return
	_last[n] = _clock
	for p in _pool:
		if not p.playing:
			p.stream = s
			p.volume_db = VOLUME.get(n, -6.0)
			p.pitch_scale = 1.0 + randf_range(-pitch_spread, pitch_spread)
			p.play()
			return


func _loop(n: String, on: bool) -> void:
	if not _loops.has(n):
		return
	var p: AudioStreamPlayer = _loops[n]
	if on and not p.playing:
		p.play()
	elif not on and p.playing:
		p.stop()


## Call once per frame while the game is running.
func update(dt: float) -> void:
	_clock += dt
	for p in [_level_music, _boss_music]:
		if p != null and p.stream_paused:
			p.stream_paused = false
	var firing := sim.count() > 0 and not sim.over
	if sim.weapon != _weapon:
		# Each weapon announces itself when it comes up, and winds down when it runs out.
		match sim.weapon:
			"flame":
				play("flame_ignite", 0.0)
			"minigun":
				play("minigun_spin", 0.0)
			"":
				play("weapon_out", 0.0)
		_weapon = sim.weapon
	# The heavy weapon only sounds while it is actually firing (and spending ammo).
	var heavy := firing and sim.firing_weapon
	_loop("minigun", heavy and sim.weapon == "minigun")
	_loop("flame", heavy and sim.weapon == "flame")
	if firing and sim.shots_this_step > 0:
		if heavy and sim.weapon == "rocket":
			play("rocket_launch", 0.12)
		elif not (heavy and sim.weapon == "minigun"):
			play("shot", 0.15)
	var zombies := 0
	for t in sim.targets:
		if t.is_zombie and t.alive:
			zombies += 1
	_loop("zombie_horde", zombies >= 6 and not sim.over)


## Pause: loops stop (update() restarts them); music holds its place.
func stop_all() -> void:
	for n: String in _loops:
		_loop(n, false)
	for p in [_level_music, _boss_music]:
		if p != null:
			p.stream_paused = true


func _on_added(t: Target) -> void:
	if t.kind == "boss":
		play("boss_roar", 0.0)
		# The boss theme takes over from the level theme.
		_fade(_level_music, false, 1.5)
		_fade(_boss_music, true, 1.5)


func _on_removed(t: Target, killed: bool) -> void:
	if not killed:
		return
	match t.kind:
		"boss":
			play("brute_die", 0.0)
			play("explosion")
		"brute":
			play("brute_die")
		"barrier":
			play("barrier_break")
		_:
			if t.is_zombie:
				play("zombie_die", 0.2)


func _on_powerup(kind: String) -> void:
	play("airstrike" if kind == "airstrike" else "powerup")
	if kind != "airstrike":
		play("upgrade")


func _on_telegraph(tg: Dictionary) -> void:
	play("spit" if String(tg["type"]) == "circle" else "boss_warn")
