class_name WaterWheel
extends Node2D
## 도는 물레방아(#167). 원점 = 축. art 그림을 speed(도/초)로 돌린다. 속도는 천천히 붙고 천천히 준다.
## 물길에서 쏟아지는 물(pour: 이 노드 기준 시작 자리와 폭·길이)과 아래 물보라는 도는 만큼 짙어진다.
## 담당: B(월드·연출).

@export var art: Texture2D
## 쉴 때와 힘껏 돌 때의 빠르기(도/초, +면 시계 방향).
@export var idle_speed: float = 3.0
@export var full_speed: float = 46.0
@export var pour: Rect2 = Rect2(-40, -260, 46, 330)
## 이 y(이 노드 기준) 아래의 바퀴는 물길 속이라 그리지 않는다.
@export var clip_y: float = 238.0
@export var water: Color = Color(0.72, 0.8, 0.98, 0.75)

## 0 = 쉼, 1 = 힘껏. MillLift가 정한다.
var power: float = 0.0
var _now: float = 0.0
var _wheel: Sprite2D
var _t: float = 0.0
var _foam: CPUParticles2D


func _ready() -> void:
	_wheel = Sprite2D.new()
	_wheel.name = "Wheel"
	_wheel.texture = art
	var clip := Control.new()      # 네모 밖(부두 아래)을 잘라 낸다
	clip.name = "Clip"
	clip.clip_contents = true
	clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip.position = Vector2(-400.0, -400.0)
	clip.size = Vector2(800.0, 400.0 + clip_y)
	add_child(clip)
	_wheel.position = Vector2(400.0, 400.0)
	clip.add_child(_wheel)
	_foam = CPUParticles2D.new()
	_foam.amount = 40
	_foam.lifetime = 0.8
	_foam.position = Vector2(pour.position.x + pour.size.x * 0.5, pour.end.y)
	_foam.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_foam.emission_rect_extents = Vector2(pour.size.x * 0.9, 6)
	_foam.direction = Vector2(0, -1)
	_foam.spread = 55.0
	_foam.initial_velocity_min = 40.0
	_foam.initial_velocity_max = 150.0
	_foam.gravity = Vector2(0, 420)
	_foam.texture = SoftDot.texture()
	_foam.scale_amount_min = 0.2
	_foam.scale_amount_max = 0.5
	_foam.color = water
	add_child(_foam)


func speed() -> float:
	return lerpf(idle_speed, full_speed, _now)


func _process(delta: float) -> void:
	_t += delta
	_now = move_toward(_now, power, delta * 0.7)
	_wheel.rotation_degrees = fmod(_wheel.rotation_degrees + speed() * delta, 360.0)
	_foam.modulate.a = 0.25 + 0.75 * _now
	queue_redraw()


## 쏟아지는 물: 세로 결 여러 줄이 아래로 흐른다.
func _draw() -> void:
	var w := pour.size.x * (0.35 + 0.65 * _now)
	var x0 := pour.position.x + (pour.size.x - w) * 0.5
	draw_rect(Rect2(x0, pour.position.y, w, pour.size.y), Color(water, water.a * 0.35))
	for i in 9:
		var x := x0 + w * (i + 0.5) / 9.0
		var ln := 60.0 + 37.0 * fmod(i * 1.7, 2.0)
		var y := fmod(_t * (430.0 + 60.0 * (i % 3)) + i * 71.0, pour.size.y + ln) - ln
		var a := maxf(y, 0.0)
		var b := minf(y + ln, pour.size.y)
		if b > a:
			draw_line(Vector2(x, pour.position.y + a), Vector2(x, pour.position.y + b), Color(water, water.a * (0.5 + 0.5 * _now)), 2.5)
