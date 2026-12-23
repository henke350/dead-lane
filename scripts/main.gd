extends Node
## Ties the rules, the view and the HUD together and owns the game state.
##
## Test switches (after `--` on the command line):
##   --level=N      start level N (1-3) straight away
##   --autoplay     let the bot steer
##   --shot=PATH    save a screenshot after --shot-at seconds (default 6) and quit
##   --shot-at=S

const SAVE_PATH := "user://save.cfg"

var sim: Sim
var view: GameView
var hud: Hud
var audio: GameAudio
var level: int = 0
var state: String = "title"  # title, play, pause, end
var bests: Array[int] = [0, 0, 0]
var _sound_on := {"Music": true, "Effects": true}
var _demo_level: int = 0  # the level playing itself behind the title
var _use_mouse: bool = true
## Touch play (phones, tablets): a finger anywhere steers, buttons throw bombs and fire.
var _touch: bool = false
var _steer_finger: int = -1
var _touch_x: float = NAN
var _autoplay: bool = false
var _shot_path: String = ""
var _shot_at: float = 6.0
var _shot_firing: bool = false
var _fire_held: float = 0.0
var _timing: bool = false
var _shot_bomb: String = ""
var _bomb_landed_at: float = -1.0
var _shot_bomb_delay: float = 0.12
var _shot_event: String = ""  # --shot-event=NAME:SECONDS, e.g. enraged:0.5, burrowed:1.0, surfaced:0.3, gate:0.2
var _shot_event_delay: float = 0.0
var _event_at: float = -1.0
var _tsum := Vector4.ZERO
var _tn: int = 0
var _clock: float = 0.0


func _ready() -> void:
	_load()
	hud = Hud.new()
	add_child(hud)
	hud.start_level.connect(_start)
	hud.resume_game.connect(_resume)
	hud.back_to_title.connect(_title)
	hud.bomb_tapped.connect(func() -> void:
		if state == "play" and not _autoplay:
			sim.throw_bomb())
	hud.pause_tapped.connect(_pause)
	hud.sound_toggled.connect(func(bus: String) -> void:
		_sound_on[bus] = not _sound_on[bus]
		_apply_sound()
		_save())
	_apply_sound()
	# Phones and tablets get touch controls from the start; a PC switches on its first touch.
	# --touch (or ?touch in a browser address) forces them, and lets the mouse press them.
	var force_touch := OS.get_cmdline_user_args().has("--touch")
	if OS.has_feature("web"):
		var q = JavaScriptBridge.eval("window.location.search", true)
		force_touch = force_touch or (q is String and (q as String).contains("touch"))
	if force_touch:
		Input.emulate_touch_from_mouse = true
	if force_touch or OS.has_feature("mobile") or OS.has_feature("web_android") \
			or OS.has_feature("web_ios"):
		_set_touch(true)
	var auto_level := -1
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--level="):
			auto_level = clampi(int(a.get_slice("=", 1)) - 1, 0, Levels.count() - 1)
		elif a == "--autoplay":
			_autoplay = true
		elif a.begins_with("--shot="):
			_shot_path = a.get_slice("=", 1)
		elif a.begins_with("--shot-at="):
			_shot_at = float(a.get_slice("=", 1))
		elif a == "--shot-firing":
			_shot_firing = true
		elif a == "--no-hud":
			hud.visible = false  # testing aid: clean screenshots for store pages
		elif a == "--timing":
			_timing = true
		elif a.begins_with("--shot-event="):
			var v := a.get_slice("=", 1)
			_shot_event = v.get_slice(":", 0)
			_shot_event_delay = float(v.get_slice(":", 1)) if v.contains(":") else 0.3
		elif a.begins_with("--shot-bomb="):
			_shot_bomb = a.get_slice("=", 1)
			if _shot_bomb.begins_with("blast:"):
				# --shot-bomb=blast:0.5 shoots that many seconds after the bomb lands.
				_shot_bomb_delay = float(_shot_bomb.get_slice(":", 1))
				_shot_bomb = "blast"
	if auto_level >= 0:
		_start(auto_level)
		# Testing aid: --weapon=flame (or minigun, rocket) starts the run holding it.
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--weapon="):
				sim._collect(a.get_slice("=", 1))
	else:
		_title()


func _set_touch(on: bool) -> void:
	_touch = on
	hud.set_touch(on)


func _pause() -> void:
	if state != "play":
		return
	state = "pause"
	audio.stop_all()
	hud.show_pause()


func _notification(what: int) -> void:
	# Switching app or tab on a phone pauses the run.
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED:
		if not _autoplay:
			_pause()


func _apply_sound() -> void:
	for bus: String in _sound_on:
		GameAudio.set_on(bus, _sound_on[bus])
	hud.show_sound(_sound_on)


func _title() -> void:
	_clear()
	state = "title"
	hud.show_title(bests)
	if Art.low_quality() or OS.has_feature("web"):
		return  # a plain title: in a browser the demo would hold the page up for several seconds
	# The game plays itself, silently, behind the title. Show the title before loading it.
	for i in 2:
		await get_tree().process_frame
	if state != "title" or sim != null:
		return
	sim = Sim.new(Levels.build(_demo_level), randi())
	_demo_level = (_demo_level + 1) % Levels.count()
	view = GameView.new()
	view.sim = sim
	add_child(view)
	move_child(hud, -1)


func _clear() -> void:
	if view != null:
		view.queue_free()
		view = null
	if audio != null:
		audio.queue_free()
		audio = null
	sim = null


func _start(i: int) -> void:
	_clear()
	level = i
	sim = Sim.new(Levels.build(i), randi())
	sim.finished.connect(_on_finished)
	sim.boss_enraged.connect(func(t: Target) -> void: hud.boss_phase2(t.boss_kind))
	sim.target_added.connect(func(t: Target) -> void:
		if t.kind == "boss":
			hud.boss_intro(t.boss_kind))
	sim.gate_passed.connect(func(_good: bool) -> void:
		if _shot_event == "gate" and _event_at < 0.0 and sim.time > 8.0:
			_event_at = _clock)
	for ev in ["enraged", "burrowed", "surfaced"]:
		sim.connect("boss_" + ev, func(_t: Target) -> void:
			if ev == _shot_event and _event_at < 0.0:
				_event_at = _clock)
	sim.bomb_landed.connect(func(_p: Vector3) -> void:
		if _bomb_landed_at < 0.0:
			_bomb_landed_at = _clock)
	view = GameView.new()
	view.sim = sim
	add_child(view)
	audio = GameAudio.new()
	audio.sim = sim
	add_child(audio)
	move_child(hud, -1)
	state = "play"
	_touch_x = NAN
	_steer_finger = -1
	hud.show_play(i)


func _resume() -> void:
	state = "play"
	hud.show_play(level)


func _on_finished(_won: bool) -> void:
	state = "end"
	var final_score := sim.score
	var new_best := final_score > bests[level] and not _autoplay
	if new_best:
		bests[level] = final_score
		_save()
	await get_tree().create_timer(1.2).timeout
	if state == "end":
		hud.show_end(sim, level, new_best, bests[level])


func _process(delta: float) -> void:
	_clock += delta
	# Testing aid: --shot-firing waits until the power-up weapon has been firing a moment.
	if sim != null and sim.firing_weapon:
		_fire_held += delta
	else:
		_fire_held = 0.0
	var ready := not _shot_firing or _fire_held >= 0.35 or _clock >= _shot_at + 40.0
	# Testing aid: --shot-bomb=flight (bomb in the air) or =blast (just after it lands).
	if _shot_bomb != "" and sim != null:
		if _shot_bomb == "flight":
			ready = not sim.bombs_flying.is_empty() and float(sim.bombs_flying[0]["t"]) > 0.4
		else:
			ready = _bomb_landed_at > 0.0 and _clock - _bomb_landed_at > _shot_bomb_delay
		ready = ready or _clock >= _shot_at + 60.0
	# Testing aid: --shot-event waits for a boss event (enraged, burrowed, surfaced).
	if _shot_event != "":
		ready = (_event_at > 0.0 and _clock - _event_at >= _shot_event_delay) or _clock >= _shot_at + 200.0
	if _shot_path != "" and _clock >= _shot_at and ready:
		get_viewport().get_texture().get_image().save_png(_shot_path)
		_shot_path = ""
		get_tree().quit()
	if view == null or sim == null:
		return
	if state == "play":
		var dt := minf(delta, 1.0 / 30.0)
		var t0 := Time.get_ticks_usec()
		var steer := _steer()
		# The power-up weapon fires only while its button is held; the bot always holds it.
		sim.trigger = _autoplay or Input.is_physical_key_pressed(KEY_SPACE) \
				or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) or hud.fire_held()
		if _autoplay and Bot.bomb(sim):
			sim.throw_bomb()
		var t1 := Time.get_ticks_usec()
		sim.step(dt, steer)
		var t2 := Time.get_ticks_usec()
		hud.update_play(sim)
		view.sync(dt)
		var t3 := Time.get_ticks_usec()
		audio.update(dt)
		if _timing:
			# Testing aid: --timing prints where each frame's CPU time goes.
			_tsum += Vector4(t1 - t0, t2 - t1, t3 - t2, Time.get_ticks_usec() - t3)
			_tn += 1
			if _tn == 60:
				_tsum /= 60.0
				print("ms  bot %.1f  sim %.1f  view %.1f  audio %.1f  zombies %d" % [_tsum.x / 1000.0,
						_tsum.y / 1000.0, _tsum.z / 1000.0, _tsum.w / 1000.0, sim.targets.size()])
				_tsum = Vector4.ZERO
				_tn = 0
	elif state == "end":
		view.sync(minf(delta, 1.0 / 30.0) * 0.0)
	elif state == "title":
		var dt := minf(delta, 1.0 / 30.0)
		if Bot.bomb(sim):
			sim.throw_bomb()
		sim.step(dt, Bot.steer(sim))
		view.sync(dt)
		if sim.over:
			_title()


func _steer() -> float:
	if _autoplay:
		return Bot.steer(sim)
	var dir := 0.0
	if Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT):
		dir -= 1.0
	if Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT):
		dir += 1.0
	if dir != 0.0:
		_use_mouse = false
		return sim.squad_x + dir * 10.0
	if _touch:
		return sim.squad_x if is_nan(_touch_x) else _touch_x
	if _use_mouse:
		return view.mouse_to_road_x(get_viewport().get_mouse_position())
	return sim.squad_x


func _input(event: InputEvent) -> void:
	# Touch steering: the first finger that doesn't land on a button steers, by its x.
	if event is InputEventScreenTouch:
		var st := event as InputEventScreenTouch
		if not _touch and st.device != InputEvent.DEVICE_ID_EMULATION:
			_set_touch(true)
		if st.pressed and _steer_finger < 0 and not hud.on_touch_button(st.position):
			_steer_finger = st.index
		elif not st.pressed and st.index == _steer_finger:
			_steer_finger = -1
		if st.index == _steer_finger and view != null:
			_touch_x = view.mouse_to_road_x(st.position)
	elif event is InputEventScreenDrag:
		var sd := event as InputEventScreenDrag
		if sd.index == _steer_finger and view != null:
			_touch_x = view.mouse_to_road_x(sd.position)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_use_mouse = true
	# The bomb has its own button: E or a left click.
	var bomb_pressed: bool = (event is InputEventMouseButton and event.pressed \
			and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT) \
			or (event is InputEventKey and event.pressed and not event.echo \
			and (event as InputEventKey).physical_keycode == KEY_E)
	# In touch play a tap is a steer (the BOMB button throws), so a click doesn't bomb.
	if bomb_pressed and state == "play" and not _autoplay and not _touch:
		sim.throw_bomb()
	elif event is InputEventKey and event.pressed and not event.echo \
			and (event as InputEventKey).physical_keycode in [KEY_ENTER, KEY_KP_ENTER] and state != "play":
		hud.press_default()
	elif event is InputEventKey and event.pressed and not event.echo \
			and (event as InputEventKey).physical_keycode == KEY_ESCAPE:
		if state == "play":
			_pause()
		elif state == "pause":
			_resume()


func _load() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SAVE_PATH) == OK:
		for i in bests.size():
			bests[i] = int(cfg.get_value("best", str(i), 0))
		for bus: String in _sound_on:
			_sound_on[bus] = bool(cfg.get_value("sound", bus, true))


func _save() -> void:
	var cfg := ConfigFile.new()
	for i in bests.size():
		cfg.set_value("best", str(i), bests[i])
	for bus: String in _sound_on:
		cfg.set_value("sound", bus, _sound_on[bus])
	cfg.save(SAVE_PATH)
