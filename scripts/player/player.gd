class_name Player
extends CharacterBody2D
## 하윤. 좌우로만 걷는다. 원점은 발밑이다.
## 담당: A(게임플레이).

## 걷는 속도(px/초). 화면 하나(1920px)를 약 6.4초에 지난다. 장소 폭은 200 기준으로 잡았다(#29, 2026-11-21에 300).
@export var walk_speed: float = 300.0
@export var gravity: float = 2400.0

## 조작을 막고 있는 이유들. 하나라도 있으면 걷지 않는다.
## 여러 곳(장소 전환, 하늘이 부탁, 대사 상자)이 각자 걸고 각자 푼다 — 서로 덮어쓰지 않게.
var _locks: Dictionary = {}
var controls_enabled: bool:
	get:
		return _locks.is_empty()
## 1 = 오른쪽, -1 = 왼쪽.
var facing: int = 1
## 돌아서는 데 걸리는 시간(초). 걸으며 방향을 바꿀 때만(연출용 face()는 바로 돈다).
const TURN_SECONDS := 0.14
## 돌아설 때 가장 얇은 순간의 폭(#161). 0까지 줄이면 한가운데에서 세로 줄 하나가 되어 종이 인형이 도는 것 같았다.
## 이 폭에서 곧바로 뒤집힌다.
const TURN_MIN_WIDTH := 0.6
var _turn: float = 1.0
var _idle_acts: int = 0
## 지금 자세(#98): stand / crouch(쪼그려 앉기) / sit(벤치) / sit_floor(바닥).
var pose: StringName = &"stand"
## 서 있지 않으면 참(쪼그리기·앉기 모두).
var crouching: bool:
	get:
		return pose != &"stand"

## 이만큼 걸을 때마다 발소리 하나(px). 300px/초면 약 0.37초.
const STEP_DISTANCE := 110.0

var _step_left: float = STEP_DISTANCE * 0.5
## 연출용 자동 걷기(auto_move_to). 조작 잠금과 상관없이 이 x까지 간다.
var _auto_x: float = NAN
var _auto_speed: float = 0.0

## 손목 만지기(대기 동작, 장면표 "손목 만지기"): 이만큼 가만히 서 있으면 처음 나오고,
## 그 뒤로는 WRIST_AGAIN 사이 어느 때에 또 나온다. 벤치에 앉아 있을 때도 나온다(2-5, 3-3).
const WRIST_AFTER := 5.0
const WRIST_AGAIN := Vector2(9.0, 15.0)
## 손목 만지기를 막지 않는 잠금 이유(벤치에 앉아 있는 동안).
const WRIST_OK_LOCKS := [&"sit"]
var _still: float = 0.0
var _wrist_next: float = WRIST_AFTER

## auto_move_to로 보낸 곳에 닿았을 때.
signal auto_arrived
## 손목 만지기 대기 동작을 시작했을 때.
signal wrist_touched
var _steps: AudioStreamPlayer
## 지금 미끄러지는 비탈(#167). Slide가 begin_slide로 태우고, 평지에서 느려지면 스스로 내린다.
var _slide: Slide
var _slide_speed: float = 0.0
var sliding: bool:
	get:
		return _slide != null
## 걷기 시작·멈추기가 한 프레임에 끝나지 않게 빠르기를 옮긴다(px/초², #170). 멈출 때 약 20px 더 간다.
const START_ACCEL := 2600.0
const STOP_ACCEL := 2200.0
var _slope: float = 0.0
## 승강대에 실려 가는 중(#167). 중력·걷기 없이 태운 쪽이 자리를 정한다.
var carried: bool = false

@onready var _visual: Node2D = $Visual


func _ready() -> void:
	add_to_group("player")
	_steps = AudioStreamPlayer.new()
	_steps.name = "Steps"
	_steps.bus = SoundBank.BUS_SFX
	_steps.volume_db = -4.0
	add_child(_steps)
	floor_snap_length = 26.0      # 비탈을 내려갈 때 떠서 통통 튀지 않게
	floor_constant_speed = true
	var rig := _rig()
	if rig and "ground_at" in rig:
		rig.ground_at = _ground_ahead


## reason 이름으로 조작을 막는다. 같은 reason으로 unlock해야 풀린다.
func lock(reason: StringName) -> void:
	_locks[reason] = true
	velocity.x = 0.0


func unlock(reason: StringName) -> void:
	_locks.erase(reason)


func is_locked_by(reason: StringName) -> bool:
	return _locks.has(reason)


## 자세를 바꾼다(stand / crouch / sit / sit_floor). 하윤 컷아웃이 있으면 관절로 앉고,
## 없으면(그림이 없을 때) 키를 줄여 보여 준다. 원점이 발밑이라 발은 그대로다.
func set_pose(p: StringName) -> void:
	pose = p
	var rig := _rig()
	if rig:
		rig.set_pose(p)
		_visual.scale.y = 1.0
	else:
		_visual.scale.y = 1.0 if p == &"stand" else 0.62


## 쪼그려 앉기 / 일어서기.
func set_crouching(on: bool) -> void:
	set_pose(&"crouch" if on else &"stand")


## 돌 던지기 팔 동작(5-4). 손을 놓는 순간에 돌아온다. 컷아웃이 없으면 바로 돌아온다.
func play_throw() -> void:
	var rig := _rig()
	if rig:
		await rig.play_throw()


## 줍기 동작(#114): 무릎을 굽혀 허리를 숙이고 집은 뒤 일어난다. 손이 땅에 닿는 때에 돌아온다.
## 그동안 잠금(pickup)이고 일어나면 풀린다. 컷아웃이 없으면 바로 돌아온다.
func play_pickup() -> void:
	var rig := _rig()
	if rig == null or not rig.has_method("play_pickup"):
		return
	lock(&"pickup")
	await rig.play_pickup()
	_unlock_after_pickup()


func _unlock_after_pickup() -> void:
	await get_tree().create_timer(0.55, false).timeout
	unlock(&"pickup")


## 장면이 매 프레임 자세 위에 얹는 움직임(관절: 도). 비우면 자세 그대로(#114).
func set_motion(m: Dictionary) -> void:
	var rig := _rig()
	if rig and "motion" in rig:
		rig.motion = m


## 던진 물건이 출발할 손 자리(전역 좌표).
func hand_point() -> Vector2:
	var rig := _rig()
	if rig:
		return rig.hand_point()
	return global_position + Vector2(36.0 * facing, -120.0)


func _rig() -> Node:
	var rig := _visual.get_node_or_null("Rig")
	return rig if rig and rig.has_method("set_pose") else null


## 연출용: 그 쪽을 본다(1 = 오른쪽, -1 = 왼쪽).
func face(dir: int) -> void:
	facing = 1 if dir >= 0 else -1
	_turn = facing
	_visual.scale.x = facing


## 연출용: 조작과 상관없이 x까지 speed로 걸어(달려) 간다. 닿으면 auto_arrived.
func auto_move_to(x: float, speed: float = 0.0) -> void:
	_auto_x = x
	_auto_speed = speed if speed > 0.0 else walk_speed


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("interact") or not controls_enabled:
		return
	var target := Interactable.nearest_available(get_tree(), global_position)
	if target:
		get_viewport().set_input_as_handled()
		target.interact()


## 비탈을 타기 시작한다(Slide가 부른다). 조작은 잠기고(slide) 다 내려가 느려지면 풀린다.
func begin_slide(slide: Slide) -> void:
	if _slide:
		return
	lock(&"slide")
	_slide = slide
	_slide_speed = maxf(walk_speed * 0.8, 1.0)
	face(1)
	set_pose(&"slide")


func _tick_slide(delta: float) -> float:
	var on_slope := global_position.x < _slide.end_x()
	if on_slope:
		_slide_speed = move_toward(_slide_speed, _slide.top_speed, _slide.accel * delta)
	else:
		_slide_speed = move_toward(_slide_speed, 0.0, _slide.brake * delta)
		if _slide_speed <= 60.0:
			var done := _slide
			_slide = null
			set_pose(&"stand")
			unlock(&"slide")
			done.finish()
			return 0.0
	return _slide_speed


## 비탈에 맞춰 선다: 미끄러질 때만 몸째 눕는다.
func _update_slope(delta: float) -> void:
	var place := get_tree().get_first_node_in_group("place") as Place
	var a := place.ground_angle(global_position.x - place.global_position.x) if place and is_on_floor() else 0.0
	_slope = lerpf(_slope, a, 1.0 - exp(-14.0 * delta))
	if absf(_slope) < 0.001:
		_slope = 0.0
	if sliding:
		_visual.rotation = _slope
		_visual.skew = 0.0
	else:
		# 몸은 곧게 서고, 두 발이 저마다 제 자리의 땅을 딛는다(HayunRig.ground_at, #170. 예전에는 그림을 비틀었다)
		_visual.rotation = 0.0


## 발밑에서 보는 쪽으로 dx만큼 간 곳의 땅이 얼마나 아래인가(px). 수직 벽 너머는 평평한 것으로 친다.
func _ground_ahead(dx: float) -> float:
	var place := get_tree().get_first_node_in_group("place") as Place
	if place == null or place.terrain.is_empty() or not is_on_floor() or sliding:
		return 0.0
	var side := signf(_visual.scale.x) if _visual.scale.x != 0.0 else 1.0
	var x := global_position.x - place.global_position.x
	var gap := place.ground_y(x + dx * side) - place.ground_y(x)
	return gap if absf(gap) < maxf(absf(dx), 24.0) * 1.2 else 0.0


func _physics_process(delta: float) -> void:
	if carried:
		velocity = Vector2.ZERO
		_update_slope(delta)
		return
	var direction := 0.0
	var speed := walk_speed
	if not is_nan(_auto_x):
		var gap := _auto_x - global_position.x
		if absf(gap) <= _auto_speed * delta:
			global_position.x = _auto_x
			_auto_x = NAN
			auto_arrived.emit()
		else:
			direction = signf(gap)
			speed = _auto_speed
	elif controls_enabled:
		direction = Input.get_axis("move_left", "move_right")
	if _slide:
		direction = 1.0
		speed = _tick_slide(delta)
	var want := direction * speed
	if _slide or not is_nan(_auto_x) or not controls_enabled:
		velocity.x = want  # 연출은 정한 자리에 딱 서야 한다
	else:
		velocity.x = move_toward(velocity.x, want, (START_ACCEL if want != 0.0 else STOP_ACCEL) * delta)
	if not is_on_floor():
		velocity.y += gravity * delta
	move_and_slide()
	if direction != 0.0:
		facing = 1 if direction > 0.0 else -1
	# 돌아설 때 한 번에 뒤집지 않고 TURN_SECONDS에 걸쳐 돈다(#120 모션 손질: 순간이동처럼 튀었다)
	_turn = move_toward(_turn, facing, delta * 2.0 / TURN_SECONDS)
	var side := signf(_turn) if _turn != 0.0 else float(facing)
	_visual.scale.x = side * lerpf(TURN_MIN_WIDTH, 1.0, absf(_turn))
	_update_slope(delta)
	_update_steps(delta)
	_update_idle(delta)


## 가만히 서(앉아) 있으면 가끔 손목을 만진다.
func _update_idle(delta: float) -> void:
	var rig := _rig()
	var calm := absf(velocity.x) < 1.0 and is_nan(_auto_x) and (pose == &"stand" or pose == &"sit")
	for reason in _locks:
		if reason not in WRIST_OK_LOCKS:
			calm = false
	if not calm or rig == null or not rig.has_method("play_wrist_touch"):
		_still = 0.0
		_wrist_next = WRIST_AFTER
		_idle_acts = 0
		return
	_still += delta
	if _still >= _wrist_next and not rig.is_gesturing():
		_wrist_next = _still + randf_range(WRIST_AGAIN.x, WRIST_AGAIN.y)
		# 첫 번째는 늘 손목(팔찌 복선), 그 뒤로는 서 있으면 가끔 고개를 들어 둘러본다(#161)
		_idle_acts += 1
		if _idle_acts > 1 and pose == &"stand" and rig.has_method("play_glance") and randf() < 0.5:
			rig.play_glance()
			return
		rig.play_wrist_touch()
		wrist_touched.emit()


func _update_steps(delta: float) -> void:
	if not is_on_floor() or absf(velocity.x) < 1.0 or sliding:
		_step_left = STEP_DISTANCE * 0.5  # 다시 걸으면 반 걸음 만에 첫 소리
		return
	_step_left -= absf(velocity.x) * delta
	if _step_left > 0.0:
		return
	_step_left += STEP_DISTANCE
	var place := get_tree().get_first_node_in_group("place") as Place
	var surface := place.surface_at(global_position.x) if place else &"dirt"
	var stream := SoundBank.pick("step_%s_" % surface)
	if stream:
		_steps.stream = stream
		_steps.pitch_scale = randf_range(0.94, 1.06)
		_steps.play()
