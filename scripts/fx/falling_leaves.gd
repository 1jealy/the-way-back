class_name FallingLeaves
extends Node2D
## 하늘하늘 떨어지는 잎·꽃잎·눈송이(#163). `area` 위 끝에서 생겨 좌우로 흔들리며 내려오고, `ground_y`에 닿으면
## 잠깐 머물다 사라진다. 바람(왼쪽)으로 조금 밀린다. 잎은 작은 마름모를 뒤집으며(앞뒤 색) 그린다.
## 담당: B(월드·연출).

@export var area := Rect2(0, 0, 800, 400)
@export var ground_y := 810.0
@export var rate := 0.6                         ## 초당 개수
@export var colors: Array[Color] = [Color(0.86, 0.55, 0.22), Color(0.72, 0.36, 0.18), Color(0.95, 0.76, 0.32)]
@export var size := Vector2(5.0, 9.0)
@export var fall := 34.0                        ## 내려오는 빠르기(px/초)
@export var wind := -14.0
@export var linger := 3.0                       ## 땅에 닿은 뒤 머무는 시간
@export var seed := 9

var leaves: Array = []
var _acc := 0.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = seed
	for i in int(rate * 8.0):  # 처음부터 몇 장 떠 있게
		_spawn(_rng.randf_range(area.position.y, minf(area.end.y, ground_y - 10.0)))


func _spawn(y := NAN) -> void:
	leaves.append({
		"p": Vector2(area.position.x + _rng.randf() * area.size.x, area.position.y if is_nan(y) else y),
		"s": _rng.randf_range(size.x, size.y), "ph": _rng.randf() * TAU, "sw": _rng.randf_range(1.2, 2.2),
		"c": colors[_rng.randi() % colors.size()], "rest": -1.0, "rot": _rng.randf() * TAU,
	})


func _process(delta: float) -> void:
	_acc += delta * rate
	while _acc >= 1.0:
		_acc -= 1.0
		_spawn()
	for l in leaves:
		if l.rest >= 0.0:
			l.rest += delta
			continue
		l.ph += delta * l.sw
		l.p += Vector2(wind + cos(l.ph) * 26.0, fall * (0.7 + 0.3 * absf(sin(l.ph)))) * delta
		l.rot += delta * 2.0 * cos(l.ph)
		var floor_y := ground_y + Place.rise_at(self, global_position.x + l.p.x)
		if l.p.y >= floor_y:
			l.p.y = floor_y
			l.rest = 0.0
	leaves = leaves.filter(func(l): return l.rest < linger)
	queue_redraw()


func _draw() -> void:
	for l in leaves:
		var a: float = 1.0 if l.rest < 0.0 else 1.0 - smoothstep(linger * 0.5, linger, l.rest)
		var flip: float = cos(l.ph * 1.7)  # 앞뒤로 뒤집힌다
		var s: float = l.s
		var w: float = s * 0.45 * absf(flip) + 0.6
		var c: Color = l.c if flip > 0.0 else (l.c as Color).darkened(0.25)
		var r := Transform2D(float(l.rot), l.p as Vector2)
		var pts := PackedVector2Array([r * Vector2(-s * 0.5, 0), r * Vector2(0, -w), r * Vector2(s * 0.5, 0), r * Vector2(0, w)])
		draw_colored_polygon(pts, Color(c, c.a * a))
