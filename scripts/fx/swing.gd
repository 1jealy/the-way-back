class_name Swing
extends Node2D
## 바람에 흔들리는 매달린 것(#163): 간판, 등불, 빨랫줄의 옷, 풍경, 나뭇가지 끝. 이 노드의 자식(그림)을
## 이 노드 자리(매단 점)를 축으로 흔든다. 바람이 가끔 세게 불면(gust) 더 크게 흔들렸다 잦아든다.
## 담당: B(월드·연출).

@export var amp := 6.0              ## 흔들리는 각(도)
@export var period := 2.6           ## 한 번 흔들리는 시간(초)
@export var lean := -2.0            ## 바람 쪽(왼쪽)으로 늘 기운 각(도)
@export var gust := 0.5             ## 가끔 세게 부는 바람의 세기(0~1)
@export var seed := 13
## 하윤이 이만큼 안으로 지나가면 크게 흔들린다(스치는 빨래·간판, 고양이 꼬리, #164). 0이면 반응하지 않는다.
@export var excite_radius := 0.0
@export var excite := 1.2

var _t := 0.0
var _g := 0.0
var _gw := 3.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = seed
	_t = _rng.randf() * period


func _process(delta: float) -> void:
	_t += delta
	_gw -= delta
	if _gw <= 0.0:
		_gw = _rng.randf_range(4.0, 9.0)
		_g = gust
	if excite_radius > 0.0:
		var pl := get_tree().get_first_node_in_group("player") as CharacterBody2D
		if pl and absf(pl.velocity.x) > 10.0 and absf(to_local(pl.global_position).x) < excite_radius:
			_g = maxf(_g, excite)
	_g = move_toward(_g, 0.0, delta * 0.25)
	var a := lean + amp * (1.0 + _g * 1.5) * (sin(_t / period * TAU) * 0.8 + sin(_t / period * TAU * 2.3 + 1.1) * 0.2)
	rotation = deg_to_rad(a)
