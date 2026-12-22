class_name Grandpa
extends Node2D
## 할아버지(장면표 7-3~7-6). 나루터 씬에 B가 놓는다. 원점은 발밑.
## 기획서: 서 있기·팔찌 풀기(컷신)·카메라 들기만, 걷지 않는다. 그림은 세 장(서기·카메라 들기·배 위에 앉기)을 바꿔 보인다.
## 지금 그림은 임시다(tools/story_art, #168). 그림 담당의 할아버지가 오면 ART의 같은 이름을 assets/art/char/에 두면 그것이 보인다.
## appears_on_flag가 서면 천천히 나타난다(7-2 다섯째 동그라미 뒤).
## 담당: A(게임플레이). (A 세션이 쉬는 동안 B 세션이 만듦, 엔딩)

@export var appears_on_flag: StringName = &"map_circle_5"
@export var appear_seconds: float = 2.0

const ART := {"stand": "grandpa_stand", "camera": "grandpa_camera", "sit": "grandpa_sit"}
## 발밑에서 모자 꼭대기까지(px).
const HEIGHT := 446.0

@onready var _stand: Sprite2D = $Visual/Stand
@onready var _camera: Sprite2D = $Visual/Camera
@onready var _sit: Sprite2D = $Visual/Sit


func _ready() -> void:
	add_to_group("grandpa")
	for pair in [[_stand, ART.stand], [_camera, ART.camera], [_sit, ART.sit]]:
		var path := CutscenePlayer.find_art(pair[1])
		if path.is_empty():
			continue
		var s: Sprite2D = pair[0]
		s.texture = load(path)
		var h := float(s.texture.get_height())
		s.offset = Vector2(0.0, -h * 0.5)
		s.scale = Vector2(-1.0, 1.0) * HEIGHT / h  # 오른쪽을 보고 그렸다. 하윤은 왼쪽에서 온다
	set_pose(&"stand")
	if appears_on_flag.is_empty() or GameState.has_flag(appears_on_flag):
		visible = true
	else:
		visible = false
		GameState.flag_changed.connect(_on_flag_changed)


func _on_flag_changed(flag: StringName) -> void:
	if flag == appears_on_flag and not visible:
		appear()


func appear() -> void:
	modulate.a = 0.0
	visible = true
	create_tween().tween_property(self, "modulate:a", 1.0, appear_seconds)


## 7-5: 카메라를 든다.
func raise_camera() -> void:
	set_pose(&"camera")


func lower_camera() -> void:
	set_pose(&"stand")


## stand / camera / sit(배 위 7-6).
func set_pose(pose: StringName) -> void:
	_stand.visible = pose == &"stand"
	_camera.visible = pose == &"camera"
	_sit.visible = pose == &"sit"


## 바라보는 쪽(1 오른쪽, -1 왼쪽). 나루터에서는 왼쪽(하윤이 오는 쪽)을 본다.
func face(dir: int) -> void:
	for s: Sprite2D in [_stand, _camera, _sit]:
		s.scale.x = absf(s.scale.x) * signf(dir)
