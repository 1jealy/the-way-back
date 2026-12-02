class_name ScreenGrade
extends ColorRect
## 화면 색 보정(#159). main.tscn `Overlay/Grade`(Overlay 맨 앞 — 장소 이름·대사·지도는 이 뒤에 그려져 안 걸린다).
## 장소마다 SETTINGS의 값으로 shaders/grade.gdshader를 맞추고, 장소를 옮기면 BLEND_SECONDS에 걸쳐 바뀐다.
## `strength`가 전체 세기(0이면 끔). 담당: B(월드·연출).

const BLEND_SECONDS := 2.5
const KEYS := ["bloom", "bloom_threshold", "tone", "saturation", "lift", "paper"]
const COLOR_KEYS := ["bloom_tint", "shadow_tone", "light_tone", "lift_color"]

## 기본값 + 장소별로 다른 것만
const BASE := {
	"bloom": 0.5, "bloom_threshold": 0.6, "tone": 0.25, "saturation": 0.95, "lift": 0.06, "paper": 0.07,
	"bloom_tint": Color(1.0, 0.86, 0.66), "shadow_tone": Color(0.38, 0.40, 0.62),
	"light_tone": Color(1.0, 0.9, 0.74), "lift_color": Color(0.3, 0.26, 0.34),
}
const SETTINGS := {
	&"house": {"bloom": 0.45, "shadow_tone": Color(0.46, 0.38, 0.50), "light_tone": Color(1.0, 0.88, 0.70)},
	&"field": {"bloom": 0.55, "bloom_threshold": 0.66, "shadow_tone": Color(0.42, 0.38, 0.58), "light_tone": Color(1.0, 0.86, 0.62)},
	&"station": {"bloom": 0.6, "shadow_tone": Color(0.40, 0.32, 0.56), "light_tone": Color(1.0, 0.82, 0.66), "lift_color": Color(0.36, 0.26, 0.36)},
	&"forest": {"bloom": 0.6, "shadow_tone": Color(0.30, 0.44, 0.52), "light_tone": Color(1.0, 0.94, 0.74), "lift_color": Color(0.24, 0.32, 0.30)},
	&"riverside": {"bloom": 0.7, "bloom_threshold": 0.5, "shadow_tone": Color(0.34, 0.38, 0.70), "light_tone": Color(1.0, 0.88, 0.70), "lift_color": Color(0.22, 0.24, 0.38)},
	&"bridge": {"bloom": 0.7, "bloom_threshold": 0.5, "shadow_tone": Color(0.40, 0.34, 0.62), "light_tone": Color(1.0, 0.84, 0.66), "lift_color": Color(0.28, 0.24, 0.38)},
	&"ferry": {"bloom": 0.5, "bloom_threshold": 0.75, "tone": 0.18, "shadow_tone": Color(0.50, 0.56, 0.72), "light_tone": Color(1.0, 0.94, 0.82), "lift": 0.08, "lift_color": Color(0.5, 0.5, 0.56)},
	&"crossing": {"bloom": 0.5, "bloom_threshold": 0.78, "tone": 0.15, "shadow_tone": Color(0.56, 0.60, 0.74), "light_tone": Color(1.0, 0.95, 0.85), "lift": 0.1, "lift_color": Color(0.56, 0.54, 0.58)},
}

@export_range(0.0, 2.0) var strength := 1.0

var place_id: StringName = &""
var _from := {}
var _to := {}
var _t := 1.0


static func values_for(pid: StringName) -> Dictionary:
	var v := BASE.duplicate()
	v.merge(SETTINGS.get(pid, {}), true)
	return v


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_to = values_for(&"")
	_apply(_to)


func _process(delta: float) -> void:
	var gs := get_node_or_null("/root/GameState")
	var pid: StringName = gs.current_place if gs else &""
	if pid != place_id:
		place_id = pid
		_from = _current()
		_to = values_for(pid)
		_t = 0.0 if not _from.is_empty() else 1.0
	if _t < 1.0:
		_t = minf(_t + delta / BLEND_SECONDS, 1.0)
		var k := smoothstep(0.0, 1.0, _t)
		var v := {}
		for key in _to:
			v[key] = lerp(_from[key], _to[key], k) if _from.has(key) else _to[key]
		_apply(v)
	(material as ShaderMaterial).set_shader_parameter("amount", clampf(strength, 0.0, 1.0))


func _current() -> Dictionary:
	var v := {}
	var mat := material as ShaderMaterial
	if mat == null:
		return v
	for key in KEYS + COLOR_KEYS:
		v[key] = mat.get_shader_parameter(key)
	return v


func _apply(v: Dictionary) -> void:
	var mat := material as ShaderMaterial
	if mat == null:
		return
	var s := maxf(strength, 1.0)
	for key in v:
		var val = v[key]
		if s > 1.0 and key in ["bloom", "tone", "lift", "paper"]:
			val = float(val) * s
		mat.set_shader_parameter(key, val)
