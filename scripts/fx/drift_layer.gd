class_name DriftLayer
extends Node2D
## 천천히 흘러가는 그림 띠(#158): 구름, 안개 띠. 층(Parallax2D) 바로 아래에 둔다.
## 그림(가로로 이어지는 fx_<장소>_<이름>.png)을 층 폭만큼 되풀이해 깔고 `speed`로 민다.
## 화면이 그 층을 스크롤하는 것과 따로 움직이므로 하윤이 서 있어도 구름이 흐른다.
## 담당: B(월드·연출).

@export var texture: Texture2D
@export var speed := -8.0          ## px/초. 음수면 왼쪽으로(바람은 오른쪽 → 왼쪽)
@export var y := 0.0               ## 그림 위 끝
@export var tint := Color.WHITE
@export var bob := 0.0             ## 위아래로 천천히 오르내리는 폭(안개 띠)
@export var bob_seconds := 14.0

var offset := 0.0
var _span := 0.0
var _t := 0.0


func _ready() -> void:
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_span = _layer_span()


func _layer_span() -> float:
	var place := get_parent()
	while place and place.get("width") == null:
		place = place.get_parent()
	var width: float = place.get("width") if place else 1920.0
	var scroll := 1.0
	if get_parent() is Parallax2D:
		scroll = (get_parent() as Parallax2D).scroll_scale.x
	return 1920.0 + maxf(width - 1920.0, 0.0) * scroll + 400.0


func _process(delta: float) -> void:
	if texture == null:
		return
	_t += delta
	offset = fposmod(offset + speed * delta, float(texture.get_width()))
	queue_redraw()


func _draw() -> void:
	if texture == null:
		return
	var tw := float(texture.get_width())
	var dy := sin(_t / bob_seconds * TAU) * bob if bob > 0.0 else 0.0
	var x := offset - tw - 200.0
	while x < _span:
		draw_texture(texture, Vector2(x, y + dy), tint)
		x += tw
