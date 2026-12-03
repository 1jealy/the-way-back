class_name WaterRings
extends Node2D
## 물 위에 이따금 퍼지는 동그란 물결(#163): 물고기가 톡, 소금쟁이, 떨어진 물방울. `area` 안 아무 데서나
## 납작한 타원이 퍼지며 옅어진다(두세 겹). 가끔 물고기가 튀어 오르는 작은 호를 그린다(`fish`).
## 담당: B(월드·연출).

@export var area := Rect2(0, 0, 800, 120)
@export var interval := Vector2(1.5, 4.0)
@export var color := Color(1.0, 1.0, 1.0, 0.45)
@export var max_radius := 46.0
@export var life := 2.2
@export var flatten := 0.28        ## 세로 납작함(물을 비스듬히 보니까)
@export var fish := 0.15           ## 물결이 물고기 뛰는 것으로 시작할 몫
@export var seed := 11
## 발걸음 물결(#164): 하윤이 이 x 범위(이 노드 기준)를 걸으면 `step_every`px마다 발밑(`step_y`)에 물결이 퍼진다.
## 얕은 물을 걷는 곳에만. x가 같으면(0, 0) 쓰지 않는다.
@export var step_range := Vector2.ZERO
@export var step_y := 812.0
@export var step_every := 70.0

var rings: Array = []
var _walked := 0.0
var _last_x := NAN
var _wait := 0.5
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = seed


func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0:
		_wait = _rng.randf_range(interval.x, interval.y)
		var p := Vector2(area.position.x + _rng.randf() * area.size.x, area.position.y + _rng.randf() * area.size.y)
		rings.append({"p": p, "age": 0.0, "fish": _rng.randf() < fish, "dir": -1.0 if _rng.randf() < 0.5 else 1.0})
	if step_range.y > step_range.x:
		var pl := get_tree().get_first_node_in_group("player") as CharacterBody2D
		if pl:
			var lp := to_local(pl.global_position)
			if absf(pl.velocity.x) > 10.0 and lp.x >= step_range.x and lp.x <= step_range.y:
				if not is_nan(_last_x):
					_walked += absf(lp.x - _last_x)
				if _walked >= step_every:
					_walked = 0.0
					rings.append({"p": Vector2(lp.x, step_y), "age": 0.0, "fish": false, "dir": 1.0})
			_last_x = lp.x
	for r in rings:
		r.age += delta
	rings = rings.filter(func(r): return r.age < life + 0.6)
	queue_redraw()


func _draw() -> void:
	for r in rings:
		var t0: float = r.age - (0.6 if r.fish else 0.0)
		if r.fish and r.age < 0.6:  # 물고기가 작은 호를 그리며 튀었다 들어간다
			var u: float = r.age / 0.6
			var fp: Vector2 = r.p + Vector2(r.dir * (u - 0.5) * 40.0, -sin(u * PI) * 26.0)
			draw_line(fp - Vector2(r.dir * 5.0, -2.0 * (u - 0.5)), fp + Vector2(r.dir * 5.0, 2.0 * (u - 0.5)), Color(color, 0.9), 2.4, true)
		if t0 < 0.0:
			continue
		for k in 3:
			var tk: float = t0 - k * 0.28
			if tk <= 0.0:
				continue
			var u: float = tk / life
			if u >= 1.0:
				continue
			var rad: float = max_radius * sqrt(u)
			var a: float = color.a * (1.0 - u) * (1.0 - k * 0.25)
			_ellipse(r.p, rad, a)


func _ellipse(c: Vector2, rad: float, a: float) -> void:
	var pts := PackedVector2Array()
	for i in 33:
		var t := float(i) / 32.0 * TAU
		pts.append(c + Vector2(cos(t) * rad, sin(t) * rad * flatten))
	draw_polyline(pts, Color(color, a), 1.4, true)
