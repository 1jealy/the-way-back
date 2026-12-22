class_name GroundBirds
extends Node2D
## 길가에 앉아 모이를 쪼는 작은 새(참새·비둘기, #165). `area`(이 노드 기준, 땅 높이 `ground_y`) 안을 콩콩 뛰며
## 쪼다가, 하윤이 `flee_radius` 안으로 오면 푸드덕 날아올라 화면 밖으로 간다. 하윤이 `return_distance`보다
## 멀어지고 잠시 뒤 다시 내려앉는다. 새는 코드로 그린다(둥근 몸·머리·부리·꼬리, 날 때는 날개 두 획).
## 담당: B(월드·연출).

@export var area := Rect2(0, 0, 400, 0)   ## x 범위(높이는 안 쓴다)
@export var ground_y := 806.0
@export var count := 4
@export var color := Color(0.42, 0.32, 0.24)
@export var belly := Color(0.78, 0.68, 0.52)
@export var size := 1.6
@export var flee_radius := 260.0
@export var return_distance := 900.0
@export var seed := 21

var birds: Array = []
var flying := false
var _away := 0.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = seed
	_land()


func _floor(x: float) -> float:
	return ground_y + Place.rise_at(self, global_position.x + x)


func _land() -> void:
	birds.clear()
	flying = false
	for i in count:
		var bx := area.position.x + _rng.randf() * area.size.x
		birds.append({"p": Vector2(bx, _floor(bx)), "v": Vector2.ZERO,
			"dir": -1.0 if _rng.randf() < 0.5 else 1.0, "t": _rng.randf() * 2.0, "peck": 0.0, "hop": 0.0, "ph": 0.0})


func _process(delta: float) -> void:
	var pl := get_tree().get_first_node_in_group("player") as Node2D
	var lp := to_local(pl.global_position) if pl else Vector2(INF, INF)
	# 같은 땅 높이에 있을 때만(다른 층·검사에서 멀리 띄운 장소는 반응하지 않게)
	var px := lp.x if absf(lp.y - ground_y) < 400.0 else INF
	if not flying:
		for b in birds:
			if absf(b.p.x - px) < flee_radius:
				_take_off(px)
				break
	if flying:
		for b in birds:
			b.v.y -= 260.0 * delta * 0.4
			b.p += b.v * delta
			b.ph += delta * 18.0
		var gone := absf(px - (area.position.x + area.size.x * 0.5)) > return_distance
		_away = _away + delta if gone else 0.0
		if _away > 4.0:
			_land()
	else:
		for b in birds:
			b.t -= delta
			b.peck = maxf(b.peck - delta * 4.0, 0.0)
			if b.hop > 0.0:
				b.hop -= delta
				b.p.x += b.dir * 90.0 * delta
				b.p.y = _floor(b.p.x) - sin((1.0 - b.hop / 0.22) * PI) * 8.0 * size
				if b.hop <= 0.0:
					b.p.y = _floor(b.p.x)
			if b.t <= 0.0:
				b.t = _rng.randf_range(0.4, 1.6)
				var r := _rng.randf()
				if r < 0.5:
					b.peck = 1.0
				elif r < 0.85:
					b.hop = 0.22
					if _rng.randf() < 0.3 or b.p.x < area.position.x or b.p.x > area.end.x:
						b.dir = signf(area.get_center().x - b.p.x) if (b.p.x < area.position.x or b.p.x > area.end.x) else -b.dir
				else:
					b.dir = -b.dir
	queue_redraw()


func _take_off(px: float) -> void:
	flying = true
	_away = 0.0
	for b in birds:
		var side := signf(b.p.x - px)
		if side == 0.0:
			side = 1.0
		b.dir = side
		b.v = Vector2(side * _rng.randf_range(160, 260), _rng.randf_range(-260, -180))
		b.ph = _rng.randf() * TAU


func _draw() -> void:
	var s := 6.0 * size
	for b in birds:
		var p: Vector2 = b.p
		var d: float = b.dir
		if flying:
			var flap := sin(b.ph)
			draw_circle(p + Vector2(0, -s * 0.6), s * 0.7, color)
			draw_polyline(PackedVector2Array([p + Vector2(-s * 1.8, -s * (0.6 + flap * 1.4)), p + Vector2(0, -s * 0.6), p + Vector2(s * 1.8, -s * (0.6 + flap * 1.4))]), color, 2.2 * size, true)
			continue
		var tilt: float = b.peck
		var head := p + Vector2(d * s * (0.9 + tilt * 0.4), -s * (1.6 - tilt * 1.0))
		draw_colored_polygon(PackedVector2Array([p + Vector2(-d * s * 1.0, -s * 0.9), p + Vector2(-d * s * 2.0, -s * 1.5), p + Vector2(-d * s * 1.7, -s * 0.7)]), color.darkened(0.2))  # 꼬리
		draw_set_transform(p + Vector2(0, -s * 0.9), 0.0, Vector2(1.25, 0.85))
		draw_circle(Vector2.ZERO, s, color)
		draw_set_transform(Vector2.ZERO)
		draw_circle(p + Vector2(d * s * 0.2, -s * 0.6), s * 0.6, belly)
		draw_circle(head, s * 0.55, color)
		draw_line(head + Vector2(d * s * 0.45, 0), head + Vector2(d * s * 0.95, s * 0.15 + tilt * s * 0.3), Color(0.85, 0.65, 0.3), 1.4 * size, true)
		draw_line(p + Vector2(-s * 0.2, 0), p + Vector2(-s * 0.2, -s * 0.3), Color(0.4, 0.3, 0.25), 1.0, true)
		draw_line(p + Vector2(s * 0.2, 0), p + Vector2(s * 0.2, -s * 0.3), Color(0.4, 0.3, 0.25), 1.0, true)
