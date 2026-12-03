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

## 스침(#165): 하윤이 지나가는 자리의 풀·갈대가 걷는 쪽으로 눕는다(그림 px). 0이면 반응하지 않는다.
@export var push := 22.0
@export var push_width := 70.0

var materials: Array[ShaderMaterial] = []
var _sprites: Array[Sprite2D] = []
var _push := 0.0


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
		mat.set_shader_parameter("push_w", push_width)
		(sprite as Sprite2D).material = mat
		materials.append(mat)
		_sprites.append(sprite as Sprite2D)


func _process(delta: float) -> void:
	if push <= 0.0 or materials.is_empty():
		return
	var pl := get_tree().get_first_node_in_group("player") as CharacterBody2D
	if pl == null:
		return
	# 걸을 때만 눕힌다(멈추면 천천히 일어난다)
	var want := signf(pl.velocity.x) * push * clampf(absf(pl.velocity.x) / 300.0, 0.0, 1.0)
	_push = move_toward(_push, want, delta * push * (6.0 if absf(want) > absf(_push) else 2.0))
	for i in materials.size():
		var spr := _sprites[i]
		var lx := spr.to_local(pl.global_position).x
		materials[i].set_shader_parameter("push_x", lx)
		materials[i].set_shader_parameter("push_amount", _push)
