class_name SkyBirds
extends Node2D
## 하늘을 가로지르는 작은 새 떼(#158). 하늘·먼 층 아래에 둔다. 가끔(interval) 떼 하나가
## 화면 한쪽 끝에서 나와 날갯짓하며 건너간다. 새는 날개 두 획으로 그린다(멀리 있어 실루엣만).
## 담당: B(월드·연출).

@export var interval := Vector2(9.0, 20.0)  ## 떼가 나오는 간격(초)
@export var flock := Vector2i(3, 7)
@export var y_range := Vector2(140.0, 420.0)
@export var speed := Vector2(60.0, 95.0)    ## px/초
@export var color := Color(0.25, 0.22, 0.28, 0.8)
@export var bird_size := 9.0                ## 날개 한쪽 길이(px)
@export var to_left := true                 ## 바람 따라 왼쪽으로
@export var first_delay := 2.0
@export var seed := 7

var birds: Array = []
var _rng := RandomNumberGenerator.new()
var _wait := 0.0


func _ready() -> void:
	_rng.seed = seed
	_wait = first_delay


func _visible_rect() -> Rect2:
	var inv := get_global_transform_with_canvas().affine_inverse()
	var vp := get_viewport_rect()
	return Rect2(inv * vp.position, inv.basis_xform(vp.size))


func spawn() -> void:
	var view := _visible_rect()
	var n := _rng.randi_range(flock.x, flock.y)
	var dir := -1.0 if to_left else 1.0
	var x0 := view.end.x + 40.0 if to_left else view.position.x - 40.0
	var y0 := _rng.randf_range(y_range.x, y_range.y)
	var v := _rng.randf_range(speed.x, speed.y)
	for i in n:  # 흐트러진 V자
		var k := float(i)
		birds.append({
			"p": Vector2(x0 - dir * (k * 22.0 + _rng.randf_range(0, 14)), y0 + (k if i % 2 == 0 else -k) * 7.0 + _rng.randf_range(-6, 6)),
			"v": Vector2(dir * v * _rng.randf_range(0.95, 1.05), _rng.randf_range(-3.0, 3.0)),
			"ph": _rng.randf() * TAU,
			"f": _rng.randf_range(5.5, 7.5),
			"s": bird_size * _rng.randf_range(0.75, 1.15),
		})


func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0:
		spawn()
		_wait = _rng.randf_range(interval.x, interval.y)
	var view := _visible_rect().grow(120.0)
	for b in birds:
		b.p += b.v * delta
		b.ph += b.f * delta
	birds = birds.filter(func(b): return view.has_point(b.p))
	queue_redraw()


func _draw() -> void:
	for b in birds:
		var p: Vector2 = b.p
		var s: float = b.s
		var flap := sin(b.ph)
		var tip := Vector2(s, -s * 0.55 * flap)
		draw_polyline(PackedVector2Array([p + Vector2(-tip.x, tip.y), p + Vector2(-s * 0.35, -s * 0.1 * flap), p]), color, 1.6, true)
		draw_polyline(PackedVector2Array([p, p + Vector2(s * 0.35, -s * 0.1 * flap), p + tip]), color, 1.6, true)
