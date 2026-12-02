class_name Twinkles
extends Node2D
## 반짝이는 점들(#158): 물비늘, 반딧불, 등불 깜빡임, 별. 층 아래 어디든 둔다(그 층과 같이 스크롤).
## `area`(이 노드 기준 네모) 안에 `count`개를 흩어 두고, 하나하나 제 박자로 밝아졌다 사그라든다.
## mode: "dot" 둥근 빛 / "streak" 가로로 긴 빛(물비늘) / "glow" 큰 빛 번짐(등불 — count 1, area 0이면 이 자리).
## 담당: B(월드·연출).

@export var area := Rect2(0, 0, 400, 60)
@export var count := 24
@export var color := Color(1.0, 0.95, 0.8, 0.8)
@export_enum("dot", "streak", "glow") var mode := "dot"
@export var size := Vector2(3.0, 6.0)    ## 지름 최소~최대(px). streak는 가로 길이, glow는 반지름
@export var period := Vector2(1.6, 4.0)  ## 한 번 반짝이는 시간 최소~최대(초)
@export var duty := 0.45                 ## 한 주기 중 켜져 있는 몫(작을수록 띄엄띄엄)
@export var wander := 0.0                ## 반딧불처럼 떠도는 폭(px)
@export var flicker := 0.0               ## glow가 불꽃처럼 떨리는 정도(0~1)
@export var additive := true
@export var seed := 1

var _pts: Array = []
var _t := 0.0
static var _soft: Texture2D


func _ready() -> void:
	if additive:
		var mat := CanvasItemMaterial.new()
		mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		material = mat
	if _soft == null:
		_soft = _make_soft()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	for i in count:
		_pts.append({
			"p": Vector2(area.position.x + rng.randf() * area.size.x, area.position.y + rng.randf() * area.size.y),
			"s": rng.randf_range(size.x, size.y),
			"per": rng.randf_range(period.x, period.y),
			"ph": rng.randf(),
			"wa": rng.randf() * TAU,
			"ws": rng.randf_range(0.15, 0.45),
		})


static func _make_soft() -> Texture2D:
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.35, Color(1, 1, 1, 0.55))
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	tex.width = 64
	tex.height = 64
	return tex


## 0~1: 지금 그 점의 밝기
func brightness(i: int) -> float:
	var q: Dictionary = _pts[i]
	var u := fposmod(_t / q.per + q.ph, 1.0)
	if u > duty:
		return 0.0
	var b := sin(u / duty * PI)
	if mode == "glow":
		b = 0.75 + 0.25 * b
		if flicker > 0.0:
			b *= 1.0 - flicker * 0.5 * (0.5 + 0.5 * sin(_t * 23.0 + q.ph * 40.0)) * (0.5 + 0.5 * sin(_t * 7.3 + q.ph * 9.0))
	return b


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	for i in _pts.size():
		var q: Dictionary = _pts[i]
		var b := brightness(i)
		if b <= 0.01:
			continue
		var p: Vector2 = q.p
		if wander > 0.0:
			p += Vector2(sin(_t * q.ws + q.wa), cos(_t * q.ws * 0.8 + q.wa * 1.7)) * wander
		var c := Color(color, color.a * b)
		var s: float = q.s
		match mode:
			"streak":
				draw_texture_rect(_soft, Rect2(p.x - s * 0.5, p.y - 1.6, s, 3.2), false, c)
			"glow":
				draw_texture_rect(_soft, Rect2(p - Vector2(s, s), Vector2(s, s) * 2.0), false, c)
			_:
				draw_texture_rect(_soft, Rect2(p - Vector2(s, s) * 0.5, Vector2(s, s)), false, c)
