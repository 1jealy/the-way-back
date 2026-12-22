class_name Slide
extends Node2D
## 미끄러지는 비탈(#167). 하윤이 들어서면 엉덩이로 주르륵 미끄러져 내려가고, 평지에서 느려지면 일어난다.
## 장소 씬에 B가 놓는다. 이름은 Slide_<장면>. 원점은 비탈이 시작되는 땅 위, length는 비탈 끝까지의 가로 길이.
## 땅 모양은 Place.terrain이 정한다. 오른쪽으로만 내려간다(되올라가지 못한다 — 왼쪽으로 걸어도 다시 미끄러진다).
## 담당: A(하윤 움직임)·B(물보라). (A 세션이 쉬는 동안 B 세션이 만듦)

signal started
signal finished
## 비탈 끝(물·땅)에 닿았을 때.
signal landed

@export var length: float = 500.0
@export var top_speed: float = 640.0
@export var accel: float = 620.0
## 평지에 내려선 뒤 느려지는 정도(px/초²).
@export var brake: float = 1500.0
## 미끄러지는 소리와 끝에 닿는 소리 이름 앞머리.
@export var sound: String = "sfx_slide_grass_"
@export var land_sound: String = "sfx_splash_"
## 미끄러지는 동안 몸 밑에서 튀는 것(풀잎·물방울)의 색. 알파 0이면 없음.
@export var spray: Color = Color(0.6, 0.72, 0.5, 0.9)
## 끝에서 튀는 물보라 색. 알파 0이면 없음.
@export var splash: Color = Color(0.85, 0.9, 1.0, 0.9)

var active: bool = false
var _landed: bool = false
var _player: Player
var _bits: CPUParticles2D
var _drops: CPUParticles2D
var _audio: AudioStreamPlayer


func _ready() -> void:
	add_to_group("slide")
	_audio = AudioStreamPlayer.new()
	_audio.bus = SoundBank.BUS_SFX
	add_child(_audio)
	_bits = _make_particles(26, 0.5, spray, Vector2(90, 230), false)
	_drops = _make_particles(46, 0.75, splash, Vector2(180, 460), true)


func _make_particles(n: int, life: float, tint: Color, speed: Vector2, burst: bool) -> CPUParticles2D:
	var p := CPUParticles2D.new()
	p.emitting = false
	p.amount = n
	p.lifetime = life
	p.one_shot = burst
	p.explosiveness = 0.9 if burst else 0.0
	p.local_coords = false
	p.direction = Vector2(0.35 if burst else -0.6, -1.0)
	p.spread = 48.0 if burst else 30.0
	p.initial_velocity_min = speed.x
	p.initial_velocity_max = speed.y
	p.gravity = Vector2(0, 900)
	p.texture = SoftDot.texture()
	p.scale_amount_min = 0.2
	p.scale_amount_max = 0.55
	p.color = tint
	p.z_index = 3
	p.visible = tint.a > 0.0
	add_child(p)
	return p


func end_x() -> float:
	return global_position.x + length


func has_x(x: float) -> bool:
	return x >= global_position.x and x < end_x()


func _physics_process(_delta: float) -> void:
	if _player == null or not is_instance_valid(_player):
		_player = get_tree().get_first_node_in_group("player") as Player
		return
	if active:
		_bits.global_position = _player.global_position + Vector2(-20.0, -6.0)
		_bits.emitting = not _landed
		if not _landed and _player.global_position.x >= end_x() - 10.0:
			_landed = true
			_drops.global_position = _player.global_position + Vector2(40.0, 0.0)
			_drops.restart()
			_play(land_sound)
			landed.emit()
	elif has_x(_player.global_position.x) and _player.is_on_floor() and not _player.sliding \
			and _player.controls_enabled and not _player.carried:
		active = true
		_landed = false
		_player.begin_slide(self)
		_play(sound)
		started.emit()


## 하윤이 멈춰 일어났다(Player가 부른다).
func finish() -> void:
	active = false
	_bits.emitting = false
	finished.emit()


func _play(prefix: String) -> void:
	var stream := SoundBank.pick(prefix)
	if stream:
		_audio.stream = stream
		_audio.play()
