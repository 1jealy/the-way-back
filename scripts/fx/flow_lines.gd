class_name FlowLines
extends Node2D
## 길(points)을 따라 흐르는 물결 획(#167): 물길 미끄럼틀, 홈통, 폭포, 돌 틈의 가는 물줄기.
## 배경 그림의 멈춘 물 위에 얹는다. 짧은 밝은 획 count개가 speed(px/초)로 내려간다. 담당: B(월드·연출).

@export var points: PackedVector2Array = PackedVector2Array([Vector2.ZERO, Vector2(200, 100)])
## 물길의 폭(px). 획이 길에서 이만큼 안에 흩어진다(across 방향).
@export var width: float = 40.0
## 폭이 놓이는 방향. (0, 1)이면 위아래로(누운 물길), (1, 0)이면 옆으로(폭포).
@export var across: Vector2 = Vector2(0, 1)
@export var count: int = 26
@export var speed: float = 260.0
@export var length: Vector2 = Vector2(24, 80)
@export var thickness: float = 2.4
@export var color: Color = Color(0.92, 0.96, 1.0, 0.7)
@export var seed: int = 5

var _lens: PackedFloat32Array = PackedFloat32Array()
var _total: float = 0.0
var _drops: Array = []
var _t: float = 0.0


func _ready() -> void:
	_lens.append(0.0)
	for i in range(1, points.size()):
		_total += points[i].distance_to(points[i - 1])
		_lens.append(_total)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	for i in count:
		_drops.append([rng.randf() * _total, rng.randf_range(-0.5, 0.5), rng.randf_range(length.x, length.y), rng.randf_range(0.8, 1.25), rng.randf_range(0.4, 1.0)])


func _at(d: float) -> Vector2:
	d = clampf(d, 0.0, _total)
	for i in range(1, _lens.size()):
		if d <= _lens[i]:
			var seg := maxf(_lens[i] - _lens[i - 1], 0.001)
			return points[i - 1].lerp(points[i], (d - _lens[i - 1]) / seg)
	return points[-1]


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	if _total <= 0.0:
		return
	for q in _drops:
		var span: float = _total + q[2]
		var head: float = fmod(q[0] + _t * speed * q[3], span)
		var tail: float = head - q[2]
		var a := _at(tail)
		var b := _at(head)
		var side: Vector2 = across * (q[1] * width)
		var fade: float = clampf(minf(head / 40.0, (span - head) / 40.0), 0.0, 1.0)
		var c := Color(color, color.a * q[4] * fade)
		var mid := _at((maxf(tail, 0.0) + minf(head, _total)) * 0.5)
		draw_line(a + side, mid + side, Color(c, c.a * 0.5), thickness * 0.7)
		draw_line(mid + side, b + side, c, thickness)
