class_name Hud
extends CanvasLayer
## On-screen readouts and the title, pause, win and lose screens.

signal start_level(i: int)
signal resume_game
signal back_to_title
signal bomb_tapped
signal pause_tapped
signal sound_toggled(bus: String)

## Touch controls (phones and tablets): round buttons drawn on the HUD.
const TOUCH_BOMB := Vector2(462, 772)
const TOUCH_FIRE := Vector2(78, 772)
const TOUCH_PAUSE := Vector2(506, 74)
const TOUCH_R := 56.0
const PAUSE_R := 26.0
var touch: bool = false  # set by main once the device has a touchscreen
var _t_bomb: TouchScreenButton
var _t_fire: TouchScreenButton
var _t_pause: TouchScreenButton
var _t_bomb_label: Label
var _t_fire_label: Label
var _t_pause_label: Label

var _level: Label
var _score: Label
var _boss_box: VBoxContainer
var _boss_name: Label
var _boss_bar: ProgressBar
var _power: Label
var _power_bar: ProgressBar
var _shield: Label
var _bomb: Label
var _bomb_bar: ProgressBar
var _banner: Label
var _banner_sub: Label
var _banner_tw: Tween
## What each boss does differently from half health, shown when it switches.
const PHASE2_TEXT := {
	"warden": ["THE WARDEN IS ENRAGED", "It charges twice and sidesteps fast"],
	"brood": ["THE BROOD MOTHER BURROWS", "Watch where she comes up"],
	"colossus": ["THE COLOSSUS RAMPAGES", "Sweeping smashes and thrown rocks"],
}
## How each boss fights, shown as it arrives.
const BOSS_INTRO := {
	"warden": ["THE WARDEN", "It charges down red lanes: move out"],
	"brood": ["BROOD MOTHER", "Clear her spawn and dodge the green spit"],
	"colossus": ["THE COLOSSUS", "Stand in the lane that isn't red"],
}
const TITLE_COLOR := Color(1.0, 0.62, 0.2)
var _stats: Label
var _progress: ProgressBar
var _progress_label: Label
var _sound_row: HBoxContainer
var _default_action: Callable  # what Enter does on the open screen
var _play: Control
var _overlay: ColorRect
var _title: Label
var _sub: Label
var _buttons: VBoxContainer


func _ready() -> void:
	layer = 10
	_play = Control.new()
	_play.set_anchors_preset(Control.PRESET_FULL_RECT)
	_play.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_play)

	_level = _text("", 20, HORIZONTAL_ALIGNMENT_LEFT)
	_level.position = Vector2(16, 12)
	_play.add_child(_level)
	_score = _text("0", 24, HORIZONTAL_ALIGNMENT_RIGHT)
	_score.position = Vector2(540 - 216, 10)
	_score.size = Vector2(200, 30)
	_play.add_child(_score)

	_boss_box = VBoxContainer.new()
	_boss_box.position = Vector2(60, 52)
	_boss_box.size = Vector2(420, 50)
	_boss_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_boss_name = _text("", 22, HORIZONTAL_ALIGNMENT_CENTER)
	_boss_box.add_child(_boss_name)
	_boss_bar = _bar(Color(0.85, 0.15, 0.12), 16)
	_boss_box.add_child(_boss_bar)
	# A notch at half health: the boss changes there.
	var notch := ColorRect.new()
	notch.color = Color(1, 1, 1, 0.85)
	notch.size = Vector2(3, 16)
	notch.position = Vector2(420 * Sim.BOSS_PHASE2_AT - 1.5, 0)
	notch.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_boss_bar.add_child(notch)
	_play.add_child(_boss_box)

	# How far along the road the boss is.
	_progress = _bar(Color(0.95, 0.75, 0.2), 6)
	_progress.position = Vector2(16, 48)
	_progress.size = Vector2(380, 6)
	_play.add_child(_progress)
	_progress_label = _text("BOSS", 15, HORIZONTAL_ALIGNMENT_LEFT)
	_progress_label.position = Vector2(404, 39)
	_play.add_child(_progress_label)

	var pbox := VBoxContainer.new()
	pbox.position = Vector2(16, 880)
	pbox.size = Vector2(240, 60)
	pbox.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_power = _text("", 22, HORIZONTAL_ALIGNMENT_LEFT)
	pbox.add_child(_power)
	_power_bar = _bar(Color(1.0, 0.8, 0.2), 10)
	pbox.add_child(_power_bar)
	_play.add_child(pbox)
	var bbox := VBoxContainer.new()
	bbox.position = Vector2(540 - 176, 820)
	bbox.size = Vector2(160, 50)
	bbox.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bomb = _text("", 22, HORIZONTAL_ALIGNMENT_RIGHT)
	bbox.add_child(_bomb)
	_bomb_bar = _bar(Color(1.0, 0.35, 0.2), 8)
	bbox.add_child(_bomb_bar)
	_play.add_child(bbox)
	_shield = _text("", 22, HORIZONTAL_ALIGNMENT_RIGHT)
	_shield.position = Vector2(540 - 216, 884)
	_shield.size = Vector2(200, 30)
	_shield.modulate = Color(0.5, 0.75, 1.0)
	_play.add_child(_shield)

	_banner = _text("", 34, HORIZONTAL_ALIGNMENT_CENTER)
	_banner.position = Vector2(0, 300)
	_banner.size = Vector2(540, 44)
	_banner.add_theme_color_override("font_color", Color(1.0, 0.35, 0.2))
	_banner.add_theme_constant_override("outline_size", 10)
	_play.add_child(_banner)
	_banner_sub = _text("", 22, HORIZONTAL_ALIGNMENT_CENTER)
	_banner_sub.position = Vector2(0, 346)
	_banner_sub.size = Vector2(540, 30)
	_play.add_child(_banner_sub)
	_banner.modulate.a = 0.0
	_banner_sub.modulate.a = 0.0

	_t_bomb = _touch_button(TOUCH_BOMB, TOUCH_R, Color(1.0, 0.4, 0.2))
	_t_bomb.pressed.connect(func() -> void: bomb_tapped.emit())
	_t_bomb_label = _touch_label(TOUCH_BOMB, TOUCH_R, "BOMB")
	_t_fire = _touch_button(TOUCH_FIRE, TOUCH_R, Color(1.0, 0.8, 0.2))
	_t_fire_label = _touch_label(TOUCH_FIRE, TOUCH_R, "FIRE")
	_t_pause = _touch_button(TOUCH_PAUSE, PAUSE_R, Color(0.8, 0.85, 0.9))
	_t_pause.pressed.connect(func() -> void: pause_tapped.emit())
	_t_pause_label = _touch_label(TOUCH_PAUSE, PAUSE_R, "II")
	_set_touch_visible(false)

	_stats = _text("", 18, HORIZONTAL_ALIGNMENT_CENTER)
	_stats.position = Vector2(0, 924)
	_stats.size = Vector2(540, 26)
	_play.add_child(_stats)

	_overlay = ColorRect.new()
	_overlay.color = Color(0.02, 0.03, 0.05, 0.82)
	_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_overlay)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	_overlay.add_child(center)
	var box := VBoxContainer.new()
	box.custom_minimum_size = Vector2(380, 0)
	box.add_theme_constant_override("separation", 18)
	center.add_child(box)
	_title = _text("", 52, HORIZONTAL_ALIGNMENT_CENTER)
	_title.add_theme_constant_override("outline_size", 12)
	box.add_child(_title)
	_sub = _text("", 22, HORIZONTAL_ALIGNMENT_CENTER)
	_sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_sub)
	_buttons = VBoxContainer.new()
	_buttons.add_theme_constant_override("separation", 12)
	box.add_child(_buttons)
	_sound_row = HBoxContainer.new()
	_sound_row.add_theme_constant_override("separation", 12)
	box.add_child(_sound_row)
	for bus in GameAudio.BUSES:
		var b := Button.new()
		b.name = bus
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, 48)
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_size_override("font_size", 19)
		_style(b, Color(0.1, 0.13, 0.18))
		b.pressed.connect(func() -> void: sound_toggled.emit(bus))
		_sound_row.add_child(b)


## A round on-screen button that reacts to touches directly (several fingers at once).
func _touch_button(center: Vector2, r: float, color: Color) -> TouchScreenButton:
	var b := TouchScreenButton.new()
	b.texture_normal = _disc(r, Color(color, 0.32))
	b.texture_pressed = _disc(r, Color(color, 0.6))
	var shape := CircleShape2D.new()
	shape.radius = r
	b.shape = shape
	b.shape_centered = true
	b.position = center - Vector2(r, r)
	_play.add_child(b)
	return b


func _touch_label(center: Vector2, r: float, text: String) -> Label:
	var l := _text(text, 22 if r > 40.0 else 20, HORIZONTAL_ALIGNMENT_CENTER)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.position = center - Vector2(r, r)
	l.size = Vector2(r, r) * 2.0
	_play.add_child(l)
	return l


## A filled circle with a brighter rim, as a texture for a touch button.
func _disc(r: float, color: Color) -> ImageTexture:
	var n := int(r * 2.0)
	var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
	var c := Vector2(r, r)
	for y in n:
		for x in n:
			var d := Vector2(x + 0.5, y + 0.5).distance_to(c)
			if d <= r:
				var rim := d > r - 4.0
				img.set_pixel(x, y, Color(color, minf(1.0, color.a * (2.2 if rim else 1.0))))
	return ImageTexture.create_from_image(img)


func _set_touch_visible(on: bool) -> void:
	for n: CanvasItem in [_t_bomb, _t_bomb_label, _t_pause, _t_pause_label]:
		n.visible = on
	for n: CanvasItem in [_t_fire, _t_fire_label]:
		n.visible = false


## True when screen position p is on one of the touch buttons, so a drag that starts
## there doesn't steer.
func on_touch_button(p: Vector2) -> bool:
	if not touch:
		return false
	for pair in [[TOUCH_BOMB, TOUCH_R], [TOUCH_FIRE, TOUCH_R], [TOUCH_PAUSE, PAUSE_R]]:
		if p.distance_to(pair[0]) <= float(pair[1]) + 10.0:
			return true
	return false


## The FIRE touch button is held down.
func fire_held() -> bool:
	return touch and _t_fire.visible and _t_fire.is_pressed()


func set_touch(on: bool) -> void:
	touch = on
	_set_touch_visible(on and _play.visible)


func _text(s: String, size: int, align: HorizontalAlignment) -> Label:
	var l := Label.new()
	l.text = s
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	l.add_theme_constant_override("outline_size", 6)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _bar(color: Color, height: int) -> ProgressBar:
	var b := ProgressBar.new()
	b.show_percentage = false
	b.custom_minimum_size = Vector2(0, height)
	b.max_value = 1.0
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0, 0, 0, 0.6)
	bg.set_corner_radius_all(4)
	var fg := StyleBoxFlat.new()
	fg.bg_color = color
	fg.set_corner_radius_all(4)
	b.add_theme_stylebox_override("background", bg)
	b.add_theme_stylebox_override("fill", fg)
	return b


func show_sound(on: Dictionary) -> void:
	for bus: String in on:
		(_sound_row.get_node(bus) as Button).text = "%s: %s" % [bus, "on" if on[bus] else "off"]


## Enter: the first button of whichever screen is open.
func press_default() -> void:
	if _overlay.visible and _default_action.is_valid():
		_default_action.call()


## Solid, outlined buttons that stand out from the dimmed game behind them.
func _style(b: Button, color: Color) -> void:
	for state in ["normal", "hover", "pressed"]:
		var s := StyleBoxFlat.new()
		s.bg_color = color if state == "normal" else (color.lightened(0.15) if state == "hover" else color.darkened(0.2))
		s.border_color = color.lightened(0.3)
		s.set_border_width_all(2)
		s.set_corner_radius_all(8)
		b.add_theme_stylebox_override(state, s)
	b.add_theme_color_override("font_color", Color(1, 1, 1))


func _button(text: String, action: Callable) -> void:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	# The first button on a screen is the main one: orange, and Enter presses it.
	if not _default_action.is_valid():
		_default_action = action
		_style(b, Color(0.72, 0.3, 0.08))
	else:
		_style(b, Color(0.15, 0.2, 0.28))
	b.custom_minimum_size = Vector2(0, 56)
	b.add_theme_font_size_override("font_size", 24)
	b.pressed.connect(action)
	_buttons.add_child(b)


func _screen(title: String, sub: String, color: Color = Color(1, 1, 1), dim: float = 0.72) -> void:
	_title.add_theme_color_override("font_color", color)
	_overlay.color.a = dim
	if _banner_tw != null:
		_banner_tw.kill()
	_banner.modulate.a = 0.0
	_banner_sub.modulate.a = 0.0
	for c in _buttons.get_children():
		c.queue_free()
	_default_action = Callable()
	_title.text = title
	_sub.text = sub
	_overlay.visible = true


func show_title(bests: Array[int]) -> void:
	_play.visible = false
	if touch:
		_screen("DEADLANE", "Drag anywhere to steer. Your squad fires on its own.\nHold FIRE to use a power-up weapon.\nTap BOMB to throw a bomb.", TITLE_COLOR, 0.6)
	else:
		_screen("DEADLANE", "Steer with the mouse or A / D. Your squad fires on its own.\nHold SPACE or right-click to fire a power-up weapon.\nPress E or left-click to throw a bomb.", TITLE_COLOR, 0.6)
	for i in Levels.count():
		var best := ("   best %d" % bests[i]) if bests[i] > 0 else ""
		_button("%d. %s%s" % [i + 1, Levels.NAMES[i], best], func() -> void: start_level.emit(i))
	if not OS.has_feature("web"):
		_button("Quit", func() -> void: get_tree().quit())


func show_play(level: int) -> void:
	_overlay.visible = false
	_play.visible = true
	_level.text = "%d. %s" % [level + 1, Levels.NAMES[level]]
	_boss_box.visible = false
	_banner.modulate.a = 0.0
	_banner_sub.modulate.a = 0.0
	_set_touch_visible(touch)


func show_pause() -> void:
	_screen("Paused", "")
	_button("Resume", func() -> void: resume_game.emit())
	_button("Quit to title", func() -> void: back_to_title.emit())


func show_end(sim: Sim, level: int, new_best: bool, best: int) -> void:
	var won := sim.won
	var sub := "Score %d%s\n" % [sim.score, "   New best!" if new_best else "   (best %d)" % best]
	sub += "%d zombies killed" % sim.kills
	if won:
		sub += "\n%d of %d soldiers made it" % [sim.count(), Sim.MAX_SQUAD]
	elif sim.boss != null:
		sub += "\n%s had %d%% health left" % [Levels.BOSS_NAMES[sim.boss.boss_kind],
				int(ceil(100.0 * sim.boss.hp / sim.boss.max_hp))]
	else:
		sub += "\nYou got %d%% of the way to the boss" % int(100.0 * sim.dist / float(sim.level_def["length"]))
	_screen("Level clear" if won else "Squad wiped out", sub,
			Color(0.5, 1.0, 0.55) if won else Color(1.0, 0.4, 0.3))
	if won and level + 1 < Levels.count():
		_button("Next level", func() -> void: start_level.emit(level + 1))
	_button("Play again" if won else "Retry", func() -> void: start_level.emit(level))
	_button("Title", func() -> void: back_to_title.emit())


## A big line of text across the middle of the screen that fades after a couple of seconds.
func banner(title: String, sub: String) -> void:
	_banner.text = title
	_banner_sub.text = sub
	if _banner_tw != null:
		_banner_tw.kill()
	_banner.modulate.a = 1.0
	_banner_sub.modulate.a = 1.0
	_banner.scale = Vector2.ONE
	_banner_tw = create_tween().set_parallel(true)
	_banner_tw.tween_property(_banner, "modulate:a", 0.0, 0.8).set_delay(2.4)
	_banner_tw.tween_property(_banner_sub, "modulate:a", 0.0, 0.8).set_delay(2.4)


func boss_phase2(kind: String) -> void:
	var t: Array = PHASE2_TEXT[kind]
	banner(t[0], t[1])


func boss_intro(kind: String) -> void:
	var t: Array = BOSS_INTRO[kind]
	banner(t[0], t[1])


func update_play(sim: Sim) -> void:
	_score.text = str(sim.score)
	var b := sim.boss
	_progress.visible = b == null
	_progress_label.visible = b == null
	_progress.value = sim.dist / (float(sim.level_def["length"]) - Sim.SPAWN_AHEAD)
	_boss_box.visible = b != null and b.alive
	if b != null and b.alive:
		_boss_name.text = Levels.BOSS_NAMES[b.boss_kind] + ("   (underground)" if b.state == "burrow" else "")
		_boss_bar.value = b.hp / b.max_hp
		# Phase 2: the bar turns a hotter red and pulses.
		var fill := _boss_bar.get_theme_stylebox("fill") as StyleBoxFlat
		if b.phase == 2:
			var pulse := 0.5 + 0.5 * sin(b.age * 8.0)
			fill.bg_color = Color(1.0, 0.25 + 0.2 * pulse, 0.05)
		else:
			fill.bg_color = Color(0.85, 0.15, 0.12)
	_power.visible = sim.weapon != ""
	_power_bar.visible = sim.weapon != ""
	if sim.weapon != "":
		var left := int(ceil(sim.ammo))
		match sim.weapon:
			"minigun":
				_power.text = "Minigun   %d rounds" % left
			"rocket":
				_power.text = "Rocket launcher   %d rockets" % left
			"flame":
				_power.text = "Flamethrower   fuel %d%%" % left
		if not sim.trigger:
			_power.text += "   hold FIRE" if touch else "   hold SPACE"
		_power_bar.value = sim.ammo / sim.ammo_max
	_bomb.text = ("Bombs %d" % sim.bombs) if touch else ("Bombs %d   E" % sim.bombs)
	_bomb.visible = not touch
	if touch:
		_t_bomb_label.text = "BOMB\n%d" % sim.bombs
		_t_bomb.modulate.a = 1.0 if sim.bombs > 0 else 0.4
		_t_fire.visible = sim.weapon != ""
		_t_fire_label.visible = _t_fire.visible
	_bomb.modulate = Color.WHITE if sim.bombs > 0 else Color(1, 1, 1, 0.45)
	_bomb_bar.value = 1.0 if sim.bombs >= Sim.BOMB_MAX else sim.bomb_charge
	_shield.text = ("Shield %d" % sim.shield) if sim.shield > 0 else ""
	_stats.text = "DMG %.1f   RATE %d%%   PIERCE %d" % [sim.dmg, int(round(sim.rate * 100.0)), sim.pierce]
