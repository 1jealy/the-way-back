class_name HayunBackdrop
extends SceneLight
## 하윤 바로 뒤 그늘(#164): 노란 옷이 따뜻한 배경(집·들판·간이역)에 묻히지 않게, 하윤 둘레 배경만 한 단 어둡고 차갑게.
## main.tscn `World/Player/Backdrop`(하윤 자식, z -1 — 하윤 뒤, 장소 그림·소품 앞). 장소마다 SETTINGS, 옮기면 천천히 바뀐다.
## 하늘이(z 0)와 하윤에는 안 걸린다. 담당: B.

const BLEND_SECONDS := 2.0
## 장소 → [세기, 색]. 없는 장소(강 위 등)는 끈다.
const SETTINGS := {
	&"house": [0.2, Color(0.62, 0.6, 0.72)],
	&"field": [0.22, Color(0.6, 0.6, 0.74)],
	&"station": [0.2, Color(0.6, 0.56, 0.72)],
	&"forest": [0.12, Color(0.62, 0.66, 0.72)],
	&"riverside": [0.1, Color(0.62, 0.62, 0.78)],
	&"bridge": [0.12, Color(0.62, 0.6, 0.76)],
	&"ferry": [0.08, Color(0.7, 0.72, 0.82)],
}

var place_id: StringName = &"-"
var _goal := 0.0
var _goal_color := Color.WHITE


func _ready() -> void:
	mode = Mode.SHADE
	shade_inside = true
	rect = Rect2(-420.0, -760.0, 840.0, 900.0)
	lights = PackedVector4Array([Vector4(0.0, -170.0, 250.0, 330.0)])
	strength = 0.0
	super._ready()
	set_process(true)


func _process(delta: float) -> void:
	var gs := get_node_or_null("/root/GameState")
	var pid: StringName = gs.current_place if gs else &""
	if pid != place_id:
		place_id = pid
		var s: Array = SETTINGS.get(pid, [0.0, color])
		_goal = s[0]
		_goal_color = s[1]
		if strength == 0.0:
			color = _goal_color
	var k := clampf(delta / BLEND_SECONDS, 0.0, 1.0)
	var s2 := move_toward(strength, _goal, delta / BLEND_SECONDS * 0.3)
	var c2 := color.lerp(_goal_color, k)
	if s2 != strength or c2 != color:
		strength = s2
		color = c2
		apply()
