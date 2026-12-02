class_name SmokePlume
extends Node2D
## 굴뚝 연기·김(#158). 이 자리에서 옅은 덩이가 피어올라 바람 쪽으로 흩어진다.
## 담당: B(월드·연출).

@export var rate := 1.4                     ## 초당 덩이
@export var rise := 26.0                    ## 올라가는 빠르기(px/초)
@export var drift := -14.0                  ## 옆으로 흐르는 빠르기(px/초, 음수면 왼쪽)
@export var life := 7.0
@export var size := Vector2(10.0, 46.0)     ## 처음~끝 반지름
@export var color := Color(0.92, 0.9, 0.88, 0.32)
@export var seed := 3

const TW := preload("res://scripts/fx/twinkles.gd")

var puffs: Array = []
var _soft: Texture2D
var _acc := 0.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = seed
	_soft = TW._make_soft()
	for i in int(rate * life):  # 처음부터 연기가 피어 있게
		_emit(_rng.randf() * life)


func _emit(age := 0.0) -> void:
	puffs.append({"age": age, "jx": _rng.randf_range(-4, 4), "w": _rng.randf_range(0.8, 1.25), "ph": _rng.randf() * TAU})


func _process(delta: float) -> void:
	_acc += delta * rate
	while _acc >= 1.0:
		_acc -= 1.0
		_emit()
	for p in puffs:
		p.age += delta
	puffs = puffs.filter(func(p): return p.age < life)
	queue_redraw()


func _draw() -> void:
	for p in puffs:
		var t: float = p.age / life
		var r: float = lerpf(size.x, size.y, sqrt(t)) * p.w
		var pos := Vector2(p.jx + drift * p.age * (0.3 + t) + sin(p.age * 0.9 + p.ph) * 5.0, -rise * p.age)
		var a := color.a * smoothstep(0.0, 0.12, t) * (1.0 - smoothstep(0.45, 1.0, t))
		draw_texture_rect(_soft, Rect2(pos - Vector2(r, r), Vector2(r, r) * 2.0), false, Color(color, a))
