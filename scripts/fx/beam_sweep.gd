class_name BeamSweep
extends Node2D
## 등대 불빛(#167). 두 갈래 빛줄기가 등탑을 따라 천천히 돈다 — 옆에서 보면 빛줄기가 길어졌다 짧아졌다 한다.
## 원점 = 등불 자리. 장소 씬 층 바로 아래에 `Fx_<무엇>`으로 놓는다. 담당: B(연출).

@export var length: float = 1500.0
## 빛줄기 끝의 반 폭(px).
@export var spread: float = 130.0
@export var color: Color = Color(1.0, 0.84, 0.56, 0.3)
## 한 바퀴 도는 시간(초).
@export var period: float = 14.0
## 빛줄기가 기우는 각도(도, 아래가 +).
@export var dip: float = 4.0

var _beams: Array[Polygon2D] = []
var _t: float = 0.0


func _ready() -> void:
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	for i in 2:
		var p := Polygon2D.new()
		# 위 가장자리(투명) - 가운데(밝음) - 아래 가장자리(투명), 등불에서 멀수록 흐리다
		p.polygon = PackedVector2Array([Vector2(0, -7), Vector2(length, -spread), Vector2(length, 0), Vector2(length, spread), Vector2(0, 7), Vector2(0, 0)])
		p.polygons = [PackedInt32Array([0, 1, 2]), PackedInt32Array([0, 2, 5]), PackedInt32Array([5, 2, 3]), PackedInt32Array([5, 3, 4])]
		var clear := Color(color, 0.0)
		p.vertex_colors = PackedColorArray([Color(color, color.a * 0.4), clear, clear, clear, Color(color, color.a * 0.4), color])
		p.material = add
		add_child(p)
		_beams.append(p)
	_aim()


func _process(delta: float) -> void:
	_t += delta
	_aim()


func _aim() -> void:
	var a := TAU * _t / period + 0.6
	for i in 2:
		var c := cos(a + PI * i)
		var near := sin(a + PI * i)  # 화면 쪽을 향하면 +
		var b := _beams[i]
		b.scale = Vector2(c if absf(c) > 0.02 else 0.02, 1.0 + 0.5 * maxf(0.0, near))
		b.rotation = deg_to_rad(dip) * signf(c)
		b.modulate.a = smoothstep(0.05, 0.5, absf(c)) * (0.75 + 0.25 * near)
