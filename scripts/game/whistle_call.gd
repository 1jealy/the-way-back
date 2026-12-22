class_name WhistleCall
extends Node2D
## 장면표 1-6 "부르는 소리"(#168): 지도를 가진 하윤이 대문 앞에 서면, 문 너머 먼 곳에서 할아버지 휘파람 한 소절이 들린다.
## 하윤이 집을 나서는 까닭이고, 그 뒤 장소마다 휘파람은 늘 길 앞쪽(오른쪽)에서 조금씩 가깝게 들린다(PhraseGame.ECHO_DB).
## 음마다 빛 알갱이 하나가 그 높이에 떠서 하윤 쪽으로 흘러온다 — "높이가 다른 세 음"을 말없이 먼저 보여 준다.
## 하윤은 듣는 동안만 멈춰 고개를 든다. 대사 없음. 한 번만(done_flag, 이어하기 뒤에도 다시 안 나온다).
## 집 씬에 B가 놓는다(Call_1-6, 대문 앞 땅 위). 담당: A(게임플레이). (A 대신 B 세션이 만듦)

signal called

const LOCK := &"whistle_call"
## 알갱이 높이(원점 기준 y): 낮은 음 · 가운데 · 높은 음.
const LEVEL_Y := [-250.0, -310.0, -370.0]

@export var requires_flag: StringName = &"has_map"
@export var done_flag: StringName = &"whistle_called"
@export var phrase_id: StringName = &"field"
## 소리와 빛이 오는 곳(원점 기준 x).
@export var from_x: float = 420.0
## 처음 알아챘을 때 이만큼보다 멀리 지나쳐 있으면 울리지 않는다(대문을 나서는 하윤을 붙잡지 않는다).
@export var trigger_window: float = 150.0
## 가장 먼 휘파람이라 들판의 메아리보다 작다.
@export var volume_db: float = -12.0
@export var ambience_duck_db: float = -9.0

var playing: bool = false
## 띄운 알갱이 수(검사용).
var motes: int = 0
var _player: Player
var _tilt: float = 0.0


func _process(_delta: float) -> void:
	if playing:
		if _player:
			_player.set_motion({"head": -13.0 * _tilt, "torso": -2.0 * _tilt})
		return
	if GameState.has_flag(done_flag) or not GameState.has_flag(requires_flag):
		return
	_player = get_tree().get_first_node_in_group("player") as Player
	if _player == null or not _player.controls_enabled or _player.global_position.x < global_position.x:
		return
	if _player.global_position.x > global_position.x + trigger_window:
		GameState.set_flag(done_flag)
	else:
		_call()


func _call() -> void:
	playing = true
	_player.lock(LOCK)
	_player.face(1)
	var place := get_tree().get_first_node_in_group("place") as Node
	var amb := place.get_node_or_null("Sound/Ambience") as AudioStreamPlayer if place else null
	var amb_db := amb.volume_db if amb else 0.0
	if amb:
		create_tween().tween_property(amb, "volume_db", amb_db + ambience_duck_db, 0.6)
	var voice := AudioStreamPlayer2D.new()
	voice.name = "Voice"
	voice.bus = SoundBank.BUS_SFX
	voice.max_distance = 3000.0
	voice.volume_db = volume_db
	add_child(voice)
	voice.position = Vector2(from_x, -300.0)
	var tones: Array[AudioStream] = []
	for level in 3:
		tones.append(PhraseGame.make_whistle(WhistleTune.level_hz(phrase_id, level), 0.6))
	await _wait(0.5)
	create_tween().tween_property(self, "_tilt", 1.0, 0.5).set_trans(Tween.TRANS_SINE)
	var levels := WhistleTune.levels(phrase_id)
	var beats := WhistleTune.notes(phrase_id)
	for i in levels.size():
		voice.stream = tones[levels[i]]
		voice.play()
		_float_mote(i, levels[i])
		await _wait(float(beats[i][1]) * 1.05)
	GameState.set_flag(done_flag)
	await create_tween().tween_property(self, "_tilt", 0.0, 0.5).finished
	_player.set_motion({})
	_player.unlock(LOCK)
	playing = false
	if amb and is_instance_valid(amb):
		create_tween().tween_property(amb, "volume_db", amb_db, 2.5)
	called.emit()


## 문 너머에서 떠올라 하윤 머리 위를 지나 사그라드는 빛 하나.
func _float_mote(i: int, level: int) -> void:
	var path := CutscenePlayer.find_art("fx_light_mote")
	if path.is_empty():
		return
	motes += 1
	var s := Sprite2D.new()
	s.name = "Mote%d" % i
	s.texture = load(path)
	s.z_index = 5
	s.z_as_relative = false
	s.modulate = Color(1.0, 0.95, 0.75, 0.0)
	s.scale = Vector2.ONE * 2.2
	s.position = Vector2(from_x - 60.0 + i * 46.0, LEVEL_Y[level])
	add_child(s)
	var t := create_tween().set_parallel()
	t.tween_property(s, "modulate:a", 1.0, 0.35)
	t.tween_property(s, "position", Vector2(-120.0 + i * 46.0, LEVEL_Y[level] + 30.0), 5.0).set_trans(Tween.TRANS_SINE).set_delay(0.5)
	t.tween_property(s, "modulate:a", 0.0, 1.6).set_delay(3.8)
	t.chain().tween_callback(s.queue_free)


func _wait(seconds: float) -> Signal:
	return get_tree().create_timer(seconds, false).timeout
