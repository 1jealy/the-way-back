class_name CharacterLight
extends Node2D
## 인물을 장소의 빛에 붙인다: 형제 `Visual`에 장소 빛 색을 옅게 입히고, 발밑에 부드러운 그늘을 깐다.
## 블렌더로 다시 만든 장소(tools/blender)에만 값이 있다. 없는 장소에서는 아무것도 하지 않는다.
## 길게 눕는 그림자는 PlayerShadow, 이것은 발이 땅에 닿은 자리의 짧은 그늘이다. 담당: B(월드·연출).

## place_id → [[장소 x, 색, 그늘 진하기], …] x 사이는 이어 섞는다.
const SETTINGS := {
	&"station": [
		[2900.0, Color(1.0, 0.88, 0.84), 0.55],
		[3700.0, Color(0.93, 0.81, 0.86), 0.60],  # 해가 뒤에 있다
		[4600.0, Color(1.0, 0.88, 0.84), 0.55],
		[7700.0, Color(1.0, 0.88, 0.84), 0.55],
		[8000.0, Color(0.86, 0.75, 0.77), 0.60],  # 어둑한 대합실
	],
	&"bridge": [
		[3700.0, Color(0.88, 0.79, 0.95), 0.50],  # 막 해가 진 보랏빛
		[4250.0, Color(0.90, 0.81, 0.93), 0.50],
		[4620.0, Color(1.0, 0.90, 0.82), 0.55],   # 강둑 등불
		[5050.0, Color(0.84, 0.77, 0.93), 0.50],
		[6300.0, Color(0.84, 0.77, 0.93), 0.50],
		[6720.0, Color(0.98, 0.88, 0.82), 0.55],
		[7150.0, Color(0.82, 0.76, 0.93), 0.45],
	],
}
const SHADE := Color(0.12, 0.06, 0.13)
const BLEND_SECONDS := 1.2

## 그늘 크기(px). 하윤은 두 발, 하늘이는 네 발.
@export var size := Vector2(190.0, 26.0)
@export var center := Vector2(-6.0, 2.0)

var strength := 0.0
var tint := Color.WHITE
var _place_id: StringName = &""
var _t := 1.0
static var _texture: GradientTexture2D


func _ready() -> void:
	z_index = -1
	z_as_relative = false
	if _texture == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
		g.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.55), Color(1, 1, 1, 0)])
		_texture = GradientTexture2D.new()
		_texture.gradient = g
		_texture.fill = GradientTexture2D.FILL_RADIAL
		_texture.fill_from = Vector2(0.5, 0.5)
		_texture.fill_to = Vector2(1.0, 0.5)
		_texture.width = 128
		_texture.height = 128


## 그 장소 x에서의 [색, 그늘 진하기]
static func light_at(pid: StringName, x: float) -> Array:
	var rows: Array = SETTINGS.get(pid, [])
	if rows.is_empty():
		return [Color.WHITE, 0.0]
	if x <= rows[0][0]:
		return [rows[0][1], rows[0][2]]
	for i in range(1, rows.size()):
		if x <= rows[i][0]:
			var k := smoothstep(float(rows[i - 1][0]), float(rows[i][0]), x)
			return [(rows[i - 1][1] as Color).lerp(rows[i][1], k), lerpf(rows[i - 1][2], rows[i][2], k)]
	return [rows[-1][1], rows[-1][2]]


func _process(delta: float) -> void:
	var place := get_tree().get_first_node_in_group("place") as Node2D
	var pid: StringName = place.get("place_id") if place else &""
	if pid != _place_id:
		_place_id = pid
		_t = 0.0
	_t = minf(_t + delta / BLEND_SECONDS, 1.0)
	var want := light_at(pid, global_position.x - (place.global_position.x if place else 0.0))
	tint = tint.lerp(want[0], _t)
	var air := bool(get_parent().get("hopping")) if get_parent().get("hopping") != null else false
	strength = lerpf(strength, 0.0 if air else float(want[1]), _t)
	var visual := get_parent().get_node_or_null("Visual") as CanvasItem
	if visual:
		visual.modulate = Color(tint.r, tint.g, tint.b, visual.modulate.a)
	queue_redraw()


func _draw() -> void:
	if strength > 0.01:
		draw_texture_rect(_texture, Rect2(center - size / 2.0, size), false, Color(SHADE.r, SHADE.g, SHADE.b, strength))
