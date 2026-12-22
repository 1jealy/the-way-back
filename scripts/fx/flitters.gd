class_name Flitters
extends Node2D
## 나비·잠자리·나방처럼 작게 팔랑이며 떠도는 것(#163). 층 아래 어디든 둔다(그 층과 같이 스크롤).
## `area`(이 노드 기준 네모) 안을 제 박자로 떠돌고, 가끔 멈칫했다 방향을 바꾼다. 날개는 코드로 그린다.
## kind: "butterfly" 팔랑이는 넓은 날개 / "dragonfly" 가늘고 긴 몸에 투명한 날개, 직선으로 휙 / "moth" 작고 흐린, 빛 둘레
## 담당: B(월드·연출).

@export var area := Rect2(0, 0, 600, 200)
@export var count := 3
@export_enum("butterfly", "dragonfly", "moth") var kind := "butterfly"
@export var color := Color(1.0, 0.86, 0.42)
@export var size := 7.0          ## 날개 한쪽 길이(px)
@export var speed := 40.0        ## 떠도는 빠르기(px/초)
@export var seed := 5
## 하윤이 이만큼 다가오면 놀라 흩어졌다가 조금 뒤 돌아온다(#165). 0이면 반응하지 않는다.
@export var flee_radius := 170.0

var bugs: Array = []
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = seed
	for i in count:
		var p := Vector2(area.position.x + _rng.randf() * area.size.x, area.position.y + _rng.randf() * area.size.y)
		bugs.append({"p": p, "t": p, "ph": _rng.randf() * TAU, "wait": _rng.randf() * 1.5, "f": _rng.randf_range(0.85, 1.2), "dir": 1.0, "flee": 0.0})


func _pick(b: Dictionary) -> void:
	var reach := 160.0 if kind == "dragonfly" else 90.0
	var t: Vector2 = b.p + Vector2(_rng.randf_range(-reach, reach), _rng.randf_range(-reach, reach) * 0.5)
	t.x = clampf(t.x, area.position.x, area.end.x)
	t.y = clampf(t.y, area.position.y, area.end.y)
	b.t = t


func _player_local() -> Variant:
	var pl := get_tree().get_first_node_in_group("player") as Node2D
	if pl == null:
		return null
	return to_local(pl.global_position + Vector2(0, -150))  # 발이 아니라 몸 가운데


func _process(delta: float) -> void:
	var pp: Variant = _player_local() if flee_radius > 0.0 else null
	for b in bugs:
		if pp != null and b.flee <= 0.0 and (b.p as Vector2).distance_to(pp) < flee_radius:
			var away: Vector2 = ((b.p as Vector2) - (pp as Vector2)).normalized()
			b.t = (b.p as Vector2) + (away * 1.0 + Vector2(0, -0.8)).normalized() * flee_radius * 1.6
			b.flee = 1.4
			b.wait = 0.0
		if b.flee > 0.0:
			b.flee -= delta
			if b.flee <= 0.0:
				_pick(b)
				b.wait = _rng.randf_range(0.6, 1.4)
		b.ph += delta * (34.0 if kind == "dragonfly" else 14.0) * b.f
		if b.wait > 0.0:
			b.wait -= delta
			if kind == "dragonfly":  # 공중에 멈춰 떠 있다
				b.p.y += sin(b.ph * 0.2) * 0.2
			continue
		var d: Vector2 = b.t - b.p
		var v: float = speed * b.f * (2.6 if kind == "dragonfly" else 1.0) * (3.0 if b.flee > 0.0 else 1.0)
		if d.length() < 6.0 and b.flee <= 0.0:
			_pick(b)
			b.wait = _rng.randf_range(0.2, 1.6) if kind != "moth" else _rng.randf_range(0.0, 0.3)
			continue
		var step: Vector2 = d.normalized() * v * delta
		if kind != "dragonfly":  # 팔랑팔랑 위아래로
			step.y += sin(b.ph * 0.35) * 22.0 * delta
		b.p += step
		if absf(d.x) > 1.0:
			b.dir = signf(d.x)
	queue_redraw()


func _draw() -> void:
	for b in bugs:
		var p: Vector2 = b.p
		var s := size
		match kind:
			"dragonfly":
				var body := Color(color, 0.95)
				draw_line(p + Vector2(-s * 1.6 * b.dir, 0), p + Vector2(s * 0.6 * b.dir, 0), body, 1.6, true)
				var wing := Color(1, 1, 1, 0.35)
				var flap: float = 0.6 + 0.4 * absf(sin(b.ph))
				for k in [-1.0, 1.0]:
					draw_line(p, p + Vector2(-s * 0.3 * b.dir, -s * flap * k * 0.9), wing, 2.4, true)
			_:
				var flap: float = absf(sin(b.ph))
				var w: float = s * (0.25 + 0.75 * flap)
				var c := color if kind == "butterfly" else Color(color, 0.6)
				_quad(_wing(p, w, -s * 0.9, b.dir), c)
				_quad(_wing(p, w * 0.8, -s * 0.5, -b.dir * 0.6), c.darkened(0.15))
				draw_line(p + Vector2(0, -1), p + Vector2(0, s * 0.5), c.darkened(0.6), 1.2, true)


## 네 점을 그대로 그린다. draw_colored_polygon은 1px보다 작은 날개에서 삼각형 나누기에 실패한다.
func _quad(pts: PackedVector2Array, c: Color) -> void:
	draw_primitive(pts, PackedColorArray([c, c, c, c]), PackedVector2Array())


func _wing(p: Vector2, w: float, h: float, side: float) -> PackedVector2Array:
	return PackedVector2Array([p, p + Vector2(w * side * 0.5, h * 0.4), p + Vector2(w * side, h * 0.15), p + Vector2(w * side * 0.7, -h * 0.4)])
