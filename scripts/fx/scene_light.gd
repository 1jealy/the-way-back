class_name SceneLight
extends Node2D
## 장면 빛·그늘(#164). 그림에 굽지 않고 게임에서 그라데이션으로 빛을 몰아주거나 어둡게 한다. 담당: B.
## - SHADE(곱하기): 화면 아래 땅 띠를 어둡게(`ramp`), 집 방 안쪽을 어둡게 하고 창 둘레(`lights`)만 남긴다.
## - GLOW(더하기): 창빛 줄기, 시선을 모을 곳(숲 입구, 빈터, 나루터 배, 집 서랍)에 따뜻한 빛.
## 하윤(z 0)보다 뒤(z_index 음수)에 둔다 — 하윤·하늘이·글자에는 안 걸린다(Overlay는 CanvasLayer).
## 장소 씬 바로 아래(땅과 같은 scroll 1)에 둔다. 이름 `Fx_Light<무엇>`/`Fx_Shade<무엇>`. 좌표는 노드 기준 픽셀.

enum Mode { SHADE, GLOW }

const SHADE_SHADER := preload("res://shaders/scene_shade.gdshader")
const GLOW_SHADER := preload("res://shaders/scene_glow.gdshader")
const MAX_LIGHTS := 8

@export var mode: Mode = Mode.SHADE
## 그리는 네모. 비우면 장소 폭 전체(-400 ~ width + 400) × 화면 높이(-200 ~ 1280).
@export var rect := Rect2()
@export var color := Color(0.55, 0.5, 0.6)
@export_range(0.0, 1.0) var strength := 0.4
## 빛 자리: (x, y, 반지름 x, 반지름 y). SHADE에서는 어둡게 하지 않는 자리, GLOW에서는 빛나는 자리.
@export var lights := PackedVector4Array()
## 빛 자리마다 기울기(도, 시계 방향 +). 모자라면 0.
@export var angles := PackedFloat32Array()
## 빛 자리마다 세기. 모자라면 1.
@export var gains := PackedFloat32Array()
## 세로 띠: y 시작에서 0, 끝에서 1(그 사이만 세기가 오른다). (0, 0)이면 끈다.
@export var ramp := Vector2.ZERO
@export var ramp_power := 1.0
## 결: 세기를 가로로 긴 얼룩으로(땅·바닥이 밋밋한 띠로 보이지 않게).
@export_range(0.0, 1.0) var grain := 0.0
@export var grain_scale := 220.0
## GLOW가 숨 쉬듯 천천히 오르내리는 폭(0이면 가만히)과 한 번의 초.
@export_range(0.0, 0.5) var breathe := 0.0
@export var breathe_period := 6.0
## SHADE에서 반대로 빛 자리 안쪽만 어둡게(하윤 뒤 그늘).
@export var shade_inside := false
## 네모 왼쪽·오른쪽 끝을 이만큼(px)에 걸쳐 흐리게(집 안 그늘이 마당 앞에서 칼로 자른 듯 끝나지 않게).
@export var edge_fade := 0.0

var _mat: ShaderMaterial
var _t := 0.0


func _ready() -> void:
	_mat = ShaderMaterial.new()
	_mat.shader = SHADE_SHADER if mode == Mode.SHADE else GLOW_SHADER
	material = _mat
	if rect.size == Vector2.ZERO:
		var width := 1920.0
		var place := get_parent()
		while place and not ("width" in place and "place_id" in place):
			place = place.get_parent()
		if place:
			width = float(place.width)
		rect = Rect2(-400.0 - position.x, -200.0 - position.y, width + 800.0, 1480.0)
	apply()
	set_process(breathe > 0.0)
	_t = randf() * breathe_period


## 값을 셰이더에 넣는다(바꾼 뒤 다시 부른다).
func apply() -> void:
	if _mat == null:
		return
	var n := mini(lights.size(), MAX_LIGHTS)
	var ls: Array[Vector4] = []
	var an: Array[float] = []
	var gn: Array[float] = []
	for i in MAX_LIGHTS:
		ls.append(lights[i] if i < n else Vector4.ZERO)
		an.append(angles[i] if i < angles.size() else 0.0)
		gn.append(gains[i] if i < gains.size() else 1.0)
	_mat.set_shader_parameter("lights", ls)
	_mat.set_shader_parameter("angles", an)
	_mat.set_shader_parameter("gains", gn)
	_mat.set_shader_parameter("light_count", n)
	_mat.set_shader_parameter("color", color)
	_mat.set_shader_parameter("strength", strength)
	_mat.set_shader_parameter("ramp", ramp)
	_mat.set_shader_parameter("ramp_power", ramp_power)
	_mat.set_shader_parameter("grain", grain)
	_mat.set_shader_parameter("grain_scale", grain_scale)
	_mat.set_shader_parameter("area", Vector4(rect.position.x, rect.position.y, rect.size.x, rect.size.y))
	_mat.set_shader_parameter("edge_fade", edge_fade)
	if mode == Mode.SHADE:
		_mat.set_shader_parameter("shade_inside", shade_inside)
	queue_redraw()


func _process(delta: float) -> void:
	_t += delta
	_mat.set_shader_parameter("pulse", 1.0 + breathe * sin(_t * TAU / maxf(breathe_period, 0.1)))


func _draw() -> void:
	draw_rect(rect, Color.WHITE)
