class_name MillLift
extends Node2D
## 물레방아 승강대(강가 5-3, #167). 하늘이가 밧줄을 붙들면(부탁 자리 기다려) 물길이 열려 물레방아가 돌고,
## 하윤이 승강대에 오르면 방앗간 2층 데크까지 올라간다. 장소 씬에 B가 놓는다(Lift_5-3).
## 원점 = 아래에 있을 때 승강대 가운데 땅 위. 위에 닿으면 done_flag를 세우고 그대로 위에 머문다.
## 담당: A(퍼즐). (A 세션이 쉬는 동안 B 세션이 만듦)

signal rising
signal arrived

@export var rise: float = 340.0
@export var half_width: float = 105.0
@export var ride_seconds: float = 4.2
## 하늘이가 밧줄을 붙드는 부탁 자리가 세우는 플래그.
@export var power_flag: StringName = &"mill_rope_held"
@export var done_flag: StringName = &"mill_lift_done"
@export var wheel: NodePath
@export var platform_art: Texture2D
## 승강대 그림에서 윗면 앞쪽 가운데가 있는 자리(그림 px).
@export var art_origin: Vector2 = Vector2(150.0, 150.0)
## 승강대를 매단 줄이 걸린 도르래(이 노드 기준 y).
@export var pulley_y: float = -640.0

const LOCK := &"lift"

var up: bool = false
var moving: bool = false
var _platform: Node2D
var _ropes: Array[Line2D] = []
var _wheel: WaterWheel
var _audio: AudioStreamPlayer
var _rail: StaticBody2D


func _ready() -> void:
	add_to_group("lift")
	_wheel = get_node_or_null(wheel) as WaterWheel
	_platform = Node2D.new()
	_platform.name = "Platform"
	add_child(_platform)
	for x in [-half_width + 10.0, half_width - 10.0]:
		var rope := Line2D.new()
		rope.width = 5.0
		rope.default_color = Color(0.5, 0.42, 0.38)
		rope.points = PackedVector2Array([Vector2(x, pulley_y), Vector2(x, -90)])
		add_child(rope)
		_ropes.append(rope)
	if platform_art:
		var s := Sprite2D.new()
		s.texture = platform_art
		s.centered = false
		s.position = -art_origin
		_platform.add_child(s)
	_audio = AudioStreamPlayer.new()
	_audio.bus = SoundBank.BUS_SFX
	add_child(_audio)
	# 위에 닿으면 생기는 바닥과, 왼쪽으로 떨어지지 않게 막는 난간
	_rail = StaticBody2D.new()
	_rail.name = "Top"
	_rail.collision_mask = 0
	_add_box(Vector2(half_width * 2.0, 40.0), Vector2(0.0, -rise + 20.0))
	_add_box(Vector2(20.0, 400.0), Vector2(-half_width - 10.0, -rise - 200.0))
	_rail.process_mode = Node.PROCESS_MODE_INHERIT
	_rail.collision_layer = 0
	add_child(_rail)


func _add_box(size: Vector2, at: Vector2) -> void:
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = size
	shape.shape = rect
	shape.position = at
	_rail.add_child(shape)


func platform_y() -> float:
	return global_position.y + _platform.position.y


func _physics_process(_delta: float) -> void:
	var powered := GameState.has_flag(power_flag)
	if _wheel:
		_wheel.power = 1.0 if powered else 0.0
	if up or moving or not powered:
		return
	var player := get_tree().get_first_node_in_group("player") as Player
	if player and player.is_on_floor() and player.controls_enabled \
			and absf(player.global_position.x - global_position.x) < half_width * 0.55:
		_ride(player)


func _ride(player: Player) -> void:
	moving = true
	player.lock(LOCK)
	player.carried = true
	rising.emit()
	var stream := SoundBank.pick("sfx_lift_")
	if stream:
		_audio.stream = stream
		_audio.play()
	var t := create_tween()
	t.tween_interval(0.35)
	t.tween_method(func(k: float) -> void:
		_set_height(rise * k)
		player.global_position.y = platform_y(), 0.0, 1.0, ride_seconds) \
			.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await t.finished
	_rail.collision_layer = 1
	up = true
	moving = false
	player.global_position.y = platform_y() - 1.0
	player.carried = false
	player.unlock(LOCK)
	GameState.set_flag(done_flag)
	arrived.emit()


func _set_height(h: float) -> void:
	_platform.position.y = -h
	for rope in _ropes:
		rope.set_point_position(1, Vector2(rope.points[1].x, -h - 90.0))


func _exit_tree() -> void:
	var player := get_tree().get_first_node_in_group("player") as Player if get_tree() else null
	if player and moving:
		player.carried = false
		player.unlock(LOCK)
