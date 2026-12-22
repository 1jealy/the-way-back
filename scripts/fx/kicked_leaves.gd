class_name KickedLeaves
extends Node2D
## 걸으면 발밑에서 차여 날리는 잎(#165). 하윤이 `x_range`(이 노드 기준) 안을 걸으면 `step`px마다 발 뒤에서
## 잎 몇 장이 튀어 올랐다 땅에 내려앉아 사라진다. 땅에 떨어진 잎·낙엽이 깔린 곳(숲, 집 마당, 간이역 승강장)에 둔다.
## 담당: B(월드·연출).

@export var x_range := Vector2(0, 1000)
@export var ground_y := 810.0
@export var step := 55.0
@export var per_step := Vector2i(1, 3)
@export var colors: Array[Color] = [Color(0.78, 0.48, 0.2), Color(0.62, 0.34, 0.16), Color(0.9, 0.7, 0.3)]
@export var size := Vector2(7.0, 11.0)
@export var seed := 23

var leaves: Array = []
var _walked := 0.0
var _last_x := NAN
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = seed


func _process(delta: float) -> void:
	var pl := get_tree().get_first_node_in_group("player") as CharacterBody2D
	if pl:
		var lp := to_local(pl.global_position)
		var moving := absf(pl.velocity.x) > 10.0 and pl.is_on_floor()
		if moving and lp.x >= x_range.x and lp.x <= x_range.y:
			if not is_nan(_last_x):
				_walked += absf(lp.x - _last_x)
			if _walked >= step:
				_walked = 0.0
				var back := -signf(pl.velocity.x)
				for i in _rng.randi_range(per_step.x, per_step.y):
					leaves.append({"p": Vector2(lp.x + back * _rng.randf_range(0, 24), lp.y - 2.0),
						"v": Vector2(back * _rng.randf_range(30, 110), _rng.randf_range(-170, -90)),
						"rot": _rng.randf() * TAU, "spin": _rng.randf_range(-9, 9), "s": _rng.randf_range(size.x, size.y),
						"c": colors[_rng.randi() % colors.size()], "rest": -1.0})
		_last_x = lp.x
	for l in leaves:
		if l.rest >= 0.0:
			l.rest += delta
			continue
		l.v.y += 420.0 * delta
		l.v.x *= 1.0 - delta * 1.5
		l.p += l.v * delta
		l.rot += l.spin * delta
		var floor_y := ground_y + Place.rise_at(self, global_position.x + l.p.x)
		if l.p.y >= floor_y and l.v.y > 0.0:
			l.p.y = floor_y
			l.rest = 0.0
	leaves = leaves.filter(func(l): return l.rest < 1.5)
	queue_redraw()


func _draw() -> void:
	for l in leaves:
		var a: float = 1.0 if l.rest < 0.0 else 1.0 - l.rest / 1.5
		var s: float = l.s
		var r := Transform2D(float(l.rot), l.p as Vector2)
		var c: Color = l.c
		draw_colored_polygon(PackedVector2Array([r * Vector2(-s * 0.5, 0), r * Vector2(0, -s * 0.3), r * Vector2(s * 0.5, 0), r * Vector2(0, s * 0.3)]), Color(c, a))
