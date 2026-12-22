class_name CableRide
extends Interactable
## 강을 건너는 줄 바구니(철교 6-3, #167). 끊긴 철교 끝과 강둑을 잇는 굵은 줄에 바구니가 매달려 있다.
## 바구니는 강둑 쪽에 있다가 requires_flag가 서면(하늘이가 강둑에 건너가면) 하늘이가 줄을 당겨 하윤 앞으로 온다.
## "[E] 바구니 타기" → 하윤이 올라타고, 바구니가 안개 낀 강 위를 미끄러져 강둑에 내려 준다.
## 장소 씬에 B가 놓는다(Look_6-3_Basket). 원점은 타는 자리 땅 위. 아래 자리는 모두 원점 기준이다.
## 담당: A(게임플레이). (A 세션이 쉬는 동안 B 세션이 만듦)

signal basket_ready
signal ride_started
signal ride_ended

## 줄을 맨 두 끝(기둥 꼭대기).
@export var cable_from: Vector2 = Vector2(0.0, -450.0)
@export var cable_to: Vector2 = Vector2(820.0, -480.0)
## 줄이 가운데서 처지는 만큼(px)과, 줄에서 바구니 바닥까지의 길이.
@export var sag: float = 120.0
@export var hang: float = 383.0
## 바구니가 멈추는 두 자리(x)와 내려서는 자리(땅 위 x).
@export var near_x: float = 160.0
@export var far_x: float = 615.0
@export var land_x: float = 730.0
@export var ride_seconds: float = 5.4
@export var fetch_seconds: float = 2.6
## 바구니 그림: 하윤 뒤(줄·안쪽) / 하윤 앞(앞쪽 벽). 그림에서 바닥 가운데가 있는 자리.
@export var back_art: Texture2D
@export var front_art: Texture2D
@export var art_origin: Vector2 = Vector2(150.0, 410.0)
## 하늘이가 아직 이쪽에 있으면(호루라기 없이 냄새로 길을 찾았을 때) 먼저 밟고 건너는 돌 자리(원점 기준).
@export var stones: PackedVector2Array = PackedVector2Array([
	Vector2(125, 190), Vector2(230, 176), Vector2(335, 190), Vector2(440, 176), Vector2(545, 190)])

const LOCK := &"cable"

var at_near: bool = false
var riding: bool = false
var _back: Node2D
var _front: Node2D
var _cable: Line2D
var _audio: AudioStreamPlayer
var _bx: float = 0.0
var _tilt: float = 0.0
var _t: float = 0.0


func _ready() -> void:
	super._ready()
	add_to_group("lift")
	_cable = Line2D.new()
	_cable.name = "Cable"
	_cable.width = 5.0
	_cable.default_color = Color(0.2, 0.16, 0.22)
	_cable.z_index = -2
	add_child(_cable)
	_back = _make_part(back_art, -1)
	_front = _make_part(front_art, 1)
	_audio = AudioStreamPlayer.new()
	_audio.bus = SoundBank.BUS_SFX
	add_child(_audio)
	at_near = requires_flag.is_empty() or GameState.has_flag(requires_flag)
	_bx = near_x if at_near else far_x
	_place_basket()
	GameState.flag_changed.connect(_on_flag)


func _make_part(tex: Texture2D, z: int) -> Node2D:
	var n := Node2D.new()
	n.z_index = z
	add_child(n)
	if tex:
		var s := Sprite2D.new()
		s.texture = tex
		s.centered = false
		s.position = Vector2(-art_origin.x, hang - art_origin.y)  # 노드 원점은 줄에 걸린 도르래
		n.add_child(s)
	return n


## x(원점 기준)에서 줄의 높이. 바구니가 걸린 자리는 조금 더 처진다.
func cable_y(x: float) -> float:
	var u := clampf((x - cable_from.x) / (cable_to.x - cable_from.x), 0.0, 1.0)
	return lerpf(cable_from.y, cable_to.y, u) + sag * 4.0 * u * (1.0 - u)


## 지금 바구니 바닥(원점 기준).
func floor_point() -> Vector2:
	return Vector2(_bx, cable_y(_bx)) + Vector2(0.0, hang).rotated(_tilt)


func is_available() -> bool:
	return at_near and not riding and super.is_available()


func _process(delta: float) -> void:
	_t += delta
	if not riding:
		_tilt = lerpf(_tilt, sin(_t * 1.1) * 0.012, minf(1.0, delta * 2.0))
	_place_basket()


func _place_basket() -> void:
	var at := Vector2(_bx, cable_y(_bx))
	for n: Node2D in [_back, _front]:
		n.position = at
		n.rotation = _tilt
	var pts := PackedVector2Array()
	for i in 41:
		var x := lerpf(cable_from.x, cable_to.x, i / 40.0)
		pts.append(Vector2(x, cable_y(x)))
	_cable.points = pts


func _on_flag(flag: StringName) -> void:
	if flag == requires_flag and GameState.has_flag(flag) and not at_near:
		_fetch()


## 하늘이가 강둑에서 줄을 당겨 바구니를 보내 준다.
func _fetch() -> void:
	await _dog_cross()
	if not is_inside_tree():
		return
	await _glide(near_x, fetch_seconds)
	at_near = true
	basket_ready.emit()


## 하늘이가 아직 이쪽에 있으면 돌을 밟고 강둑으로 건너가 짖는다(호루라기로 이미 건너갔으면 그대로).
func _dog_cross() -> void:
	var dog := get_tree().get_first_node_in_group("dog") as Dog
	if dog == null or not dog.is_joined() or dog.global_position.x > global_position.x + far_x:
		return
	while dog.is_busy():
		await get_tree().physics_frame
		if not is_inside_tree():
			return
	for p in stones:
		await dog.hop_to(global_position + p, 0.42, 70.0)
	var bank := global_position.x + land_x
	await dog.hop_to(Vector2(bank - 30.0, _ground(bank)), 0.6, 140.0)
	dog.land_hops()
	dog.look(-1)
	dog.bark()


func _ground(x: float) -> float:
	var main := get_tree().get_first_node_in_group("main")
	var place: Node = main.current_place() if main and main.has_method("current_place") else null
	return place.ground_y(x) if place and place.has_method("ground_y") else global_position.y


func _glide(to_x: float, seconds: float, player: Player = null) -> void:
	var stream := SoundBank.pick("sfx_lift_")
	if stream:
		_audio.stream = stream
		_audio.play()
	var from := _bx
	var t := create_tween()
	t.tween_method(func(k: float) -> void:
		var u := k * k * (3.0 - 2.0 * k)
		_bx = lerpf(from, to_x, u)
		# 떠날 때는 뒤로, 멈출 때는 앞으로 흔들린다
		_tilt = signf(to_x - from) * 0.075 * sin(k * PI * 2.0) * (1.0 - 0.25 * k) + 0.012 * sin(_t * 3.0)
		_place_basket()
		if player:
			player.global_position = global_position + floor_point(), 0.0, 1.0, seconds)
	await t.finished
	create_tween().tween_property(_audio, "volume_db", -40.0, 0.4)
	await get_tree().create_timer(0.4, false).timeout
	_audio.stop()
	_audio.volume_db = 0.0


func interact() -> void:
	if not is_available():
		return
	await super.interact()
	var player := get_tree().get_first_node_in_group("player") as Player
	if player:
		await _ride(player)


func _ride(player: Player) -> void:
	riding = true
	player.lock(LOCK)
	player.carried = true
	player.face(1)
	ride_started.emit()
	_dog_cross()  # 이어하기로 다시 왔으면 하늘이는 옆에서 돌을 밟고 건넌다
	await _step(player, global_position + floor_point(), 0.5, 46.0)
	player.set_pose(&"kite")  # 두 손으로 바구니 줄을 잡는다
	await get_tree().create_timer(0.35, false).timeout
	await _glide(far_x, ride_seconds, player)
	player.set_pose(&"stand")
	var x := global_position.x + land_x
	await _step(player, Vector2(x, _ground(x) - 1.0), 0.5, 46.0)
	riding = false
	at_near = false
	player.carried = false
	player.unlock(LOCK)
	var dog := get_tree().get_first_node_in_group("dog") as Dog
	if dog and dog.state == Dog.State.SCRIPTED and not dog.hopping:
		dog.release_script()
	ride_ended.emit()


## 바구니에 올라타기·내리기: 낮게 뛴다.
func _step(player: Player, to: Vector2, seconds: float, height: float) -> void:
	var from := player.global_position
	var t := create_tween()
	t.tween_method(func(u: float) -> void:
		player.global_position = from.lerp(to, u) + Vector2(0.0, -sin(u * PI) * height), 0.0, 1.0, seconds)
	await t.finished


func _exit_tree() -> void:
	var player := get_tree().get_first_node_in_group("player") as Player if get_tree() else null
	if player and riding:
		player.carried = false
		player.unlock(LOCK)
