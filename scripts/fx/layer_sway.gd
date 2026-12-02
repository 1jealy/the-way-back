class_name LayerSway
extends Node
## 층 그림을 바람에 흔든다(#158). 층(Parallax2D) 바로 아래에 두면, 그림 가져오기 도구가 만든
## 형제 `Art`의 조각(Sprite2D)마다 shaders/sway.gdshader를 건다. Art는 도구가 다시 만들므로
## 재질을 씬에 굽지 않고 실행할 때 건다.
## 담당: B(월드·연출).

const SHADER := preload("res://shaders/sway.gdshader")

@export var amp := 6.0
@export var speed := 1.3
@export var wavelength := 260.0
@export var root_y := 1080.0
@export var reach := 420.0
@export var lean := 0.35

var materials: Array[ShaderMaterial] = []


func _ready() -> void:
	var art := get_parent().get_node_or_null("Art")
	if art == null:
		return
	for sprite in art.get_children():
		if not sprite is Sprite2D:
			continue
		var mat := ShaderMaterial.new()
		mat.shader = SHADER
		for key in ["amp", "speed", "wavelength", "root_y", "reach", "lean"]:
			mat.set_shader_parameter(key, get(key))
		mat.set_shader_parameter("x_offset", (sprite as Sprite2D).position.x)
		(sprite as Sprite2D).material = mat
		materials.append(mat)
