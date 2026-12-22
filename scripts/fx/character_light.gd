class_name CharacterLight
extends Node2D
## 인물을 장소의 빛에 붙인다: 형제 `Visual`(CanvasGroup)에 장소 빛 색과 면의 명암(#169)을 입히고, 발밑에 부드러운 그늘을 깐다.
## 블렌더로 다시 만든 장소(tools/blender)에만 값이 있다. 없는 장소에서는 아무것도 하지 않는다.
## 길게 눕는 그림자는 PlayerShadow, 이것은 발이 땅에 닿은 자리의 짧은 그늘이다. 담당: B(월드·연출).

## place_id → [[장소 x, 색, 그늘 진하기], …] x 사이는 이어 섞는다.
const SETTINGS := {
	&"house": [
		[300.0, Color(1.0, 0.91, 0.82), 0.50],   # 창으로 드는 오후 빛
		[1340.0, Color(1.0, 0.86, 0.74), 0.55],  # 벽난로
		[2240.0, Color(1.0, 0.90, 0.80), 0.52],
		[2800.0, Color(0.96, 0.87, 0.81), 0.52],
		[3400.0, Color(0.96, 0.85, 0.74), 0.55],
		[4250.0, Color(0.88, 0.80, 0.79), 0.55], # 어둑한 현관
		[4640.0, Color(0.98, 0.91, 0.83), 0.50],
		[4900.0, Color(1.0, 0.97, 0.92), 0.45],  # 마당
	],
	&"field": [  # 낮은 금빛 해(오른쪽), 정류장 지붕 밑만 그늘
		[2000.0, Color(1.0, 0.95, 0.85), 0.42],
		[6000.0, Color(1.0, 0.94, 0.82), 0.45],
		[8900.0, Color(1.0, 0.93, 0.82), 0.45],
		[9150.0, Color(0.92, 0.84, 0.80), 0.55],
		[9450.0, Color(0.92, 0.84, 0.80), 0.55],
		[9700.0, Color(1.0, 0.93, 0.82), 0.45],
	],
	&"station": [
		[2900.0, Color(1.0, 0.88, 0.84), 0.55],
		[3700.0, Color(0.93, 0.81, 0.86), 0.60],  # 해가 뒤에 있다
		[4600.0, Color(1.0, 0.88, 0.84), 0.55],
		[7700.0, Color(1.0, 0.88, 0.84), 0.55],
		[8000.0, Color(0.86, 0.75, 0.77), 0.60],  # 어둑한 대합실
	],
	&"bridge": [  # 뒤로 갈수록 그늘이 옅다(그림자 복선, docs/story.md)
		[3700.0, Color(0.88, 0.79, 0.95), 0.36],  # 막 해가 진 보랏빛
		[4250.0, Color(0.90, 0.81, 0.93), 0.36],
		[4620.0, Color(1.0, 0.90, 0.82), 0.42],   # 강둑 등불
		[5050.0, Color(0.84, 0.77, 0.93), 0.36],
		[6300.0, Color(0.84, 0.77, 0.93), 0.36],
		[6720.0, Color(0.98, 0.88, 0.82), 0.42],
		[7150.0, Color(0.82, 0.76, 0.93), 0.32],
	],
	&"forest": [  # 잎 그늘의 청록, 빛줄기가 닿는 곳은 금빛
		[500.0, Color(0.95, 0.95, 0.86), 0.36],
		[1500.0, Color(0.88, 0.86, 0.80), 0.40],
		[3100.0, Color(0.92, 0.90, 0.80), 0.40],
		[4700.0, Color(0.88, 0.86, 0.80), 0.40],
		[5700.0, Color(0.92, 0.89, 0.80), 0.40],
		[6200.0, Color(1.0, 0.98, 0.87), 0.34],   # 하늘이 열린 빈터
		[7000.0, Color(0.90, 0.88, 0.81), 0.38],
		[8900.0, Color(0.90, 0.94, 0.94), 0.30],  # 숲 끝 안개
	],
	&"riverside": [  # 해는 졌고 하늘만 밝다. 물에서 되비친 분홍, 끝에는 등불
		[600.0, Color(0.86, 0.82, 0.95), 0.32],
		[2450.0, Color(0.98, 0.87, 0.91), 0.28],  # 물에 비친 노을 길
		[3300.0, Color(0.86, 0.82, 0.95), 0.32],
		[4450.0, Color(1.0, 0.91, 0.84), 0.34],  # 방앗간 창 불빛
		[5300.0, Color(0.86, 0.82, 0.95), 0.32],
		[6300.0, Color(0.83, 0.82, 0.97), 0.30],
		[7000.0, Color(1.0, 0.91, 0.84), 0.34],   # 나무 등불
		[7500.0, Color(0.85, 0.83, 0.97), 0.28],
	],
	&"ferry": [  # 그림자가 사라진 곳(복선)이라 그늘은 발이 뜨지 않을 만큼만
		[900.0, Color(0.99, 0.97, 0.95), 0.16],
		[1600.0, Color(1.0, 0.95, 0.88), 0.18],
		[3400.0, Color(1.0, 0.94, 0.86), 0.14],
	],
}
## 면의 명암(#169): place_id → [[장소 x, 빛이 오는 쪽, 그늘에 곱하는 색, 테 색, 테 세기, 공기 색, 공기 세기], …]
## 빛 방향은 배경을 렌더한 해(tools/blender/places/*.py의 k.sun)와 맞춘다. 화면 기준이라 x +는 오른쪽, y -는 위.
const LOOK := {
	&"house": [
		[4300.0, Vector2(0.75, -0.65), Color(0.70, 0.58, 0.60), Color(1.0, 0.86, 0.66), 0.28, Color(0.42, 0.30, 0.26), 0.07],
		[4900.0, Vector2(-0.75, -0.65), Color(0.66, 0.57, 0.66), Color(1.0, 0.86, 0.58), 0.38, Color(0.50, 0.40, 0.38), 0.06],
	],
	&"field": [[0.0, Vector2(0.9, -0.44), Color(0.72, 0.54, 0.50), Color(1.0, 0.80, 0.45), 0.50, Color(0.62, 0.42, 0.26), 0.09]],
	&"station": [
		[3300.0, Vector2(0.92, -0.40), Color(0.74, 0.55, 0.60), Color(1.0, 0.70, 0.42), 0.48, Color(0.44, 0.24, 0.24), 0.10],
		[4400.0, Vector2(-0.92, -0.40), Color(0.74, 0.55, 0.60), Color(1.0, 0.70, 0.42), 0.48, Color(0.44, 0.24, 0.24), 0.10],
	],
	&"forest": [[0.0, Vector2(0.62, -0.78), Color(0.56, 0.56, 0.60), Color(1.0, 0.92, 0.62), 0.40, Color(0.24, 0.33, 0.29), 0.10]],
	&"riverside": [
		[2600.0, Vector2(-0.80, -0.60), Color(0.56, 0.52, 0.78), Color(1.0, 0.70, 0.62), 0.34, Color(0.34, 0.32, 0.52), 0.10],
		[3600.0, Vector2(0.55, -0.83), Color(0.54, 0.52, 0.78), Color(0.76, 0.84, 1.0), 0.34, Color(0.34, 0.32, 0.52), 0.10],
	],
	&"bridge": [[0.0, Vector2(0.90, -0.44), Color(0.56, 0.44, 0.63), Color(1.0, 0.64, 0.60), 0.42, Color(0.30, 0.18, 0.36), 0.11]],
	&"ferry": [[0.0, Vector2(0.88, -0.48), Color(0.78, 0.74, 0.82), Color(1.0, 0.94, 0.78), 0.36, Color(0.84, 0.82, 0.76), 0.10]],
	&"crossing": [[0.0, Vector2(0.88, -0.48), Color(0.74, 0.70, 0.82), Color(1.0, 0.86, 0.62), 0.40, Color(0.74, 0.72, 0.74), 0.10]],
}
const SHADER := preload("res://shaders/character_light.gdshader")
const SHADE := Color(0.12, 0.06, 0.13)
const KEYS := ["light_dir", "shade", "rim", "rim_strength", "haze", "haze_strength"]
const BLEND_SECONDS := 1.2

## 그늘 크기(px). 하윤은 두 발, 하늘이는 네 발.
@export var size := Vector2(190.0, 26.0)
@export var center := Vector2(-6.0, 2.0)

var strength := 0.0
var tint := Color.WHITE
var _place_id: StringName = &""
var _t := 1.0
var _mat: ShaderMaterial
var _look: Array = []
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


## 그 장소 x에서의 면 명암 [빛 쪽, 그늘 색, 테 색, 테 세기, 공기 색, 공기 세기]. 값이 없는 장소는 빈 배열.
static func look_at_x(pid: StringName, x: float) -> Array:
	var rows: Array = LOOK.get(pid, [])
	if rows.is_empty():
		return []
	var a: Array = rows[0]
	var b: Array = rows[0]
	for row: Array in rows:
		b = row
		if x <= float(row[0]):
			break
		a = row
	var k := smoothstep(float(a[0]), float(b[0]), x) if a != b else 0.0
	var out := []
	for i in range(1, a.size()):
		out.append(lerp(a[i], b[i], k))
	return out


## 인물 모습(Visual)을 명암 없이 복사한다. 그림자·물그림자는 CanvasGroup 안에 들어가거나 제 재질을 쓰므로
## (CanvasGroup은 겹쳐 넣을 수 없다) 껍데기를 Node2D로 바꿔 조각만 옮긴다.
static func plain_copy(visual: Node2D) -> Node2D:
	var copy := Node2D.new()
	copy.name = "Visual"
	copy.transform = visual.transform
	for child in visual.get_children():
		copy.add_child(child.duplicate(0))  # 스크립트·신호 없이 모습만
	return copy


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
	if visual is CanvasGroup:
		_light(visual as CanvasGroup, look_at_x(pid, global_position.x - (place.global_position.x if place else 0.0)))
	queue_redraw()


func _light(visual: CanvasGroup, want: Array) -> void:
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = SHADER
	visual.material = null if want.is_empty() else _mat
	if want.is_empty():
		_look = []
		return
	if _look.is_empty():
		_look = want
	for i in want.size():
		_look[i] = lerp(_look[i], want[i], _t)
	var canvas := visual.get_canvas_transform()
	var screen := visual.get_viewport_rect().size
	_mat.set_shader_parameter("px", canvas.get_scale() / screen)
	_mat.set_shader_parameter("feet", canvas * global_position / screen)
	for i in KEYS.size():
		_mat.set_shader_parameter(KEYS[i], _look[i])


func _draw() -> void:
	if strength > 0.01:
		draw_texture_rect(_texture, Rect2(center - size / 2.0, size), false, Color(SHADE.r, SHADE.g, SHADE.b, strength))
		var core := size * Vector2(0.62, 0.5)  # 발이 닿은 자리는 좁고 짙게
		draw_texture_rect(_texture, Rect2(center - core / 2.0, core), false, Color(SHADE.r, SHADE.g, SHADE.b, strength * 0.7))
