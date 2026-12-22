class_name DogRig
extends Node2D
## 하늘이 컷아웃 움직임(#101). 그림 담당의 PSB(한글 레이어 12장)를 Cutout이 붙이면 여기서 관절을 돌린다.
## 하윤(HayunRig)과 같은 방식이다:
## - 조각은 Cutout 아래 한 층에 그대로 두고 관절은 계산으로 잇는다(배 위 물그림자가 Visual을 복사해 맞춘다).
## - 먼 쪽 다리는 가까운 쪽 조각을 복사해 그늘 색으로 맨 뒤에 깐다(화면 쪽 한 쌍만 그렸다).
## - 다리는 발 자리를 먼저 정하고 거기에 맞춘다(#170, Limb.solve). 디딘 발은 땅에 붙어 있고 앉을 때도 앞발이 뜨지 않는다.
## - 걷기는 걸은 거리로 굴린다. 빠르기에 따라 걸음이 바뀐다(GAITS): 걷기(네 발이 차례로) → 속보(대각선 다리가 같이) → 달리기.
## - 꼬리는 늘 흔든다(세 마디가 조금씩 늦게 따라간다). 걸을 때 더 크게.
## - 앉으면(sit) 몸 뒤쪽이 앞다리 어깨를 축으로 내려가고 뒷다리를 접는다. 머리는 그대로 든다.
## 관절 자리(JOINTS)는 char_dog.json 캔버스 px(그림 2배 크기, 오른쪽을 본다, 원점 왼쪽 위)다.
## 담당: A(하늘이).

const CHARACTER := "dog"
const ART_SCALE := 0.5

## 관절 → [부모 관절, 축(캔버스 px)]. 부모가 ""면 몸(root).
## rear: 앉을 때 앞다리 어깨를 축으로 내려가는 몸 뒤쪽(몸통·뒷다리·꼬리).
const JOINTS := {
	"root": ["", Vector2(215, 346)],
	"rear": ["root", Vector2(300, 165)],
	# 목: 가슴 앞 아래를 축으로 머리를 통째로 내린다(물어 오기·냄새). 목줄도 같이 간다.
	"neck": ["root", Vector2(318, 178)],
	"head": ["neck", Vector2(300, 112)],
	"ear": ["head", Vector2(320, 34)],
	"shoulder": ["root", Vector2(300, 160)],
	"wrist": ["shoulder", Vector2(295, 236)],
	# 발목 축은 앞쪽 끝에 둔다: 가운데에 두면 발을 앞으로 디딜 때 발등에 틈이 벌어졌다.
	"front_paw": ["wrist", Vector2(314, 317)],
	"hip": ["rear", Vector2(125, 160)],
	"hock": ["hip", Vector2(76, 262)],
	"hind_paw": ["hock", Vector2(68, 322)],
	"tail1": ["rear", Vector2(96, 130)],
	"tail2": ["tail1", Vector2(38, 100)],
	"tail3": ["tail2", Vector2(36, 64)],
}
const PART_JOINT := {
	"body": "rear", "head": "head", "face": "head", "ear": "ear", "collar": "neck",
	"front_upper": "shoulder", "front_lower": "wrist", "front_paw": "front_paw",
	"hind_upper": "hip", "hind_lower": "hock", "hind_paw": "hind_paw",
	"tail1": "tail1", "tail2": "tail2", "tail3": "tail3",
}
const FAR_COPIES := ["front_upper", "front_lower", "front_paw", "hind_upper", "hind_lower", "hind_paw"]
## 아랫다리 그림에서 발을 떼어 낸다(#170: 발목이 없어 앉거나 디딜 때 발끝이 들렸다). 캔버스 y가 이보다 아래면 발이다.
const PAW_CUT := {"front_lower": ["front_paw", 312], "hind_lower": ["hind_paw", 316]}
const PAW_OVERLAP := 8
const FAR_TINT := Color(0.84, 0.79, 0.74)
## 먼 쪽 다리는 몸 뒤로 조금 비킨다(캔버스 px).
const FAR_SHIFT := Vector2(-10, -3)

## 걸음 종류: [빠르기(px/초), 한 바퀴 거리(게임 px), 땅에 붙은 몫, 발 드는 높이(캔버스 px),
##   네 발이 딛는 때(0~1: 가까운 뒷발, 먼 뒷발, 가까운 앞발, 먼 앞발)]. 사이 빠르기는 이어서 섞는다.
const GAITS := [
	[110.0, 112.0, 0.6, 14.0, [0.0, 0.5, 0.25, 0.75]],
	[210.0, 150.0, 0.45, 22.0, [0.0, 0.5, 0.5, 1.0]],
	[370.0, 186.0, 0.38, 28.0, [0.0, 0.5, 0.5, 1.0]],
	[460.0, 290.0, 0.25, 38.0, [0.0, 0.12, 0.52, 0.64]],
]
## 뛸 때(gallop) 몸이 앞뒤로 흔들리는 각도(도)와 떠오르는 높이(캔버스 px).
const GALLOP_ROCK := 6.0
const GALLOP_RISE := 20.0
## 걸을 때 몸을 조금 낮추고(다리가 다 펴지지 않게), 다리가 닿도록 더 낮출 수 있는 한도(캔버스 px).
const WALK_DROP := 1.5
const REACH_DROP := 10.0
## 몸 전체가 앞뒤로 기울 때의 축(등 가운데).
const BODY_PIVOT := Vector2(212, 170)
## 발목에서 본 발뒤꿈치·발끝(캔버스 px).
const FRONT_HEEL := Vector2(-40, 29)
const FRONT_TOE := Vector2(16, 29)
const HIND_HEEL := Vector2(-18, 24)
const HIND_TOE := Vector2(28, 24)
## 디딜 때 발끝, 차고 나갈 때 뒤꿈치를 드는 각도(도).
const STRIKE_PITCH := -8.0
const PUSH_PITCH := 24.0
const HEAD_BOB := 2.0
const TAIL_WAG := Vector3(5.0, 8.0, 11.0)  # 마디마다 흔드는 크기(도)

## 자세: 관절 → 각도(도), 걷기 각도에 더해진다. 앞(오른쪽)으로 드는 쪽이 음수.
## 다리는 발을 땅에 둔 채 몸을 움직여 굽힌다(#170, 캔버스 px): drop 몸을 낮춤 / shift 몸을 앞으로 / tilt 몸을 앞으로 숙임(도) /
## front·hind 앞발·뒷발을 앞뒤로 옮김 / front_lift·hind_lift 발을 듦. hind_fk 1이면 뒷다리는 hip·hock·hind_paw 각도로 접는다(앉기).
const POSES := {
	&"stand": {},
	# 앉기: 몸 뒤쪽을 내려 엉덩이를 땅에 대고(어깨 축으로 시계 반대), 무릎을 앞으로 접어 뒷발을 앞다리 바로 뒤에 놓는다.
	# 앞발은 그대로 땅에 있다. 꼬리는 땅에 내려놓고, 머리는 들어 앞을 본다.
	&"sit": {"rear": -42.0, "hind_fk": 1.0, "hip": -78.0, "hock": 146.0, "hind_paw": -26.0, "drop": 2.0,
			"head": -8.0, "tail1": -20.0, "tail2": -15.0, "tail3": -10.0},
	# 물어 오기(가져와): 앞몸을 숙이고 앞다리를 굽혀 입을 땅에 댄다. 엉덩이와 꼬리는 든 채.
	&"fetch": {"tilt": 19.0, "drop": 30.0, "shift": -10.0, "front": 20.0, "neck": 56.0, "head": 0.0, "ear": 8.0, "tail1": 8.0},
	# 냄새 맡기: 앞몸을 조금 숙이고 코를 땅 가까이, 귀는 앞으로. 맡는 동안 머리가 잘게 움직인다(_angles).
	&"sniff": {"tilt": 11.0, "drop": 18.0, "front": 16.0, "neck": 52.0, "head": 0.0, "ear": 8.0},
	# 냄새를 따라 걸어가기: 목을 내리고 걷는다.
	&"sniff_walk": {"tilt": 4.0, "drop": 5.0, "neck": 40.0, "head": 2.0, "ear": 6.0},
	# 버티기(물레방아 밧줄): 앞발을 앞으로 뻗고 엉덩이를 뒤로 빼서 버틴다. 고개는 숙여 힘을 준다.
	&"hold": {"front": 40.0, "hind": -10.0, "shift": -22.0, "drop": 20.0, "tilt": 3.0,
			"neck": 14.0, "head": 4.0, "ear": -6.0, "tail1": -14.0, "tail2": -8.0},
}
## 관절마다 용수철 진동수(#114). 클수록 빨리 따라간다.
const POSE_OMEGA := {
	"drop": 12.0, "shift": 11.0, "tilt": 11.0, "front": 13.0, "hind": 13.0, "hind_fk": 11.0, "rear": 11.0, "hip": 12.0, "hock": 12.0, "shoulder": 12.0, "wrist": 12.0,
	"neck": 9.0, "head": 8.5, "ear": 7.0, "tail1": 7.0, "tail2": 6.5, "tail3": 6.0,
}
const POSE_DAMPING := 0.7
## 관성(#170): 갑자기 달려 나가거나 멈출 때 몸이 앞뒤로 쏠렸다 돌아온다. 속도 1px/초마다 도/초.
const KICK_TILT := 0.10
const KICK_EAR := 0.5
const SECONDARY := {"tilt": [10.0, 0.4], "ear": [9.0, 0.3], "drop": [12.0, 0.5]}
## 짖기: 고개를 위로 젖혔다 돌아온다(초).
const BARK_SECONDS := 0.35
const BARK_HEAD := -24.0

var cutout: Cutout
var pose: StringName = &"stand"
var _bones: Array = []
var _phase: float = 0.0
var _walk: float = 0.0
var _time: float = 0.0
var _pose_vel: Dictionary = {}
var _ear_left: float = 4.0
var _ear_t: float = -1.0
var _pose_cur: Dictionary = {}
var _bark_t: float = -1.0
var _speed: float = 0.0
var _prev_speed: float = 0.0
var _sec: Dictionary = {}
## 뛰어넘는 중(Dog.hopping): 0~1. 다리를 앞뒤로 뻗고 몸이 나아가는 쪽으로 기운다.
var _air: float = 0.0
var _air_tilt: float = 0.0
var _prev_y: float = 0.0
## 신나서 꼬리를 크게·빨리 흔드는 정도(0~1). Dog.wag()가 정한다(4-3 빈터).
var excited: float = 0.0
var _excited_target: float = 0.0
## 귀를 쫑긋 세우고 고개를 드는 정도(1 → 0, perk()로 튀긴다. #120 미니게임 반응).
var _perk: float = 0.0
## 하윤을 올려다보는 정도(0~1, set_look_up()으로 천천히).
var look_up: float = 0.0
var _look_up_target: float = 0.0


func _ready() -> void:
	cutout = Cutout.new()
	cutout.name = "Cutout"
	cutout.character = CHARACTER
	cutout.art_scale = ART_SCALE
	cutout.blink = false
	add_child(cutout)
	_setup()


static func available() -> bool:
	return Cutout.has_art(CHARACTER)


func set_pose(p: StringName) -> void:
	pose = p if POSES.has(p) else &"stand"


## 한 번 짖는다(고개를 젖혔다 돌아온다). 소리는 dog.gd가 낸다.
## 꼬리를 신나게 흔든다 / 그친다. 천천히 바뀐다.
func set_excited(on: bool) -> void:
	_excited_target = 1.0 if on else 0.0


func bark() -> void:
	_bark_t = 0.0


## 소리·움직임에 반응해 귀를 쫑긋 세우고 고개를 살짝 든다(#120). amount 0~1.
func perk(amount: float = 1.0) -> void:
	_perk = maxf(_perk, amount)


## 하윤을 올려다본다 / 그친다(#120, 멈춰 서 있을 때·쓰다듬을 때). 천천히 바뀐다.
func set_look_up(on: bool) -> void:
	_look_up_target = 1.0 if on else 0.0


## 지금 얼마나 앉아 있나(0 = 섰다, 1 = 다 앉았다).
func sit_amount() -> float:
	return clampf(float(_pose_cur.get("hind_fk", 0.0)), 0.0, 1.0)


func walk_amount() -> float:
	return _walk


func joint_angles() -> Dictionary:
	return _angles()


func _setup() -> void:
	if cutout.parts.is_empty():
		return
	_split_paws()
	var far: Array = []
	var order := FAR_COPIES.duplicate()
	order.sort_custom(func(a, b): return cutout.parts.has(a) and cutout.parts.has(b) \
			and (cutout.parts[a] as Node).get_index() < (cutout.parts[b] as Node).get_index())
	for name: String in order:
		var src := cutout.parts.get(name) as Sprite2D
		if src == null:
			continue
		var copy := src.duplicate(0) as Sprite2D
		copy.name = "far_" + name
		copy.modulate = FAR_TINT
		copy.position += FAR_SHIFT * ART_SCALE
		far.append(copy)
	for i in far.size():
		cutout.add_child(far[i])
		cutout.move_child(far[i], i)
		cutout.parts[far[i].name] = far[i]
	for name: String in cutout.parts:
		var s := cutout.parts[name] as Sprite2D
		var joint: String = PART_JOINT.get(name.trim_prefix("far_"), "root")
		if name.begins_with("far_"):
			joint = "far_" + joint
		_bones.append([s, joint, s.transform])
	_apply()


## 아랫다리 그림을 발목에서 둘로 나눈다(겹치는 띠를 조금 남겨 틈이 안 보이게).
func _split_paws() -> void:
	for name: String in PAW_CUT:
		var leg := cutout.parts.get(name) as Sprite2D
		if leg == null or leg.texture == null:
			continue
		var at := int(PAW_CUT[name][1]) - int(round(leg.position.y / ART_SCALE + cutout.canvas.y))
		var size := leg.texture.get_size()
		var paw := leg.duplicate(0) as Sprite2D
		paw.name = PAW_CUT[name][0]
		paw.region_enabled = true
		paw.region_rect = Rect2(0, at, size.x, size.y - at)
		paw.position += Vector2(0.0, at) * ART_SCALE
		leg.region_enabled = true
		leg.region_rect = Rect2(0, 0, size.x, at + PAW_OVERLAP)
		cutout.add_child(paw)
		cutout.move_child(paw, leg.get_index())  # 다리가 발 위에 겹친다
		cutout.parts[String(paw.name)] = paw


func _process(delta: float) -> void:
	if _bones.is_empty():
		return
	_time += delta
	excited = move_toward(excited, _excited_target, delta * 1.5)
	_perk = move_toward(_perk, 0.0, delta * 1.4)
	look_up = move_toward(look_up, _look_up_target, delta * 2.5)
	var dog := get_parent().get_parent() as CharacterBody2D
	var speed := absf(dog.velocity.x) if dog else 0.0
	var walking := speed > 10.0
	_walk = move_toward(_walk, 1.0 if walking else 0.0, delta * 4.0)
	_speed = lerpf(_speed, speed, 1.0 - exp(-10.0 * delta)) if walking and _walk > 0.3 else (speed if walking else _speed)
	if walking:
		var side := signf(dog.velocity.x * get_parent().scale.x)
		_phase = fposmod(_phase + side * speed * delta / float(_gait()[1]) * TAU, TAU)
	elif _walk <= 0.0:
		_phase = 0.0
	_tick_air(delta, dog)
	_tick_secondary(delta, speed)
	if _bark_t >= 0.0:
		_bark_t += delta
		if _bark_t > BARK_SECONDS:
			_bark_t = -1.0
	_tick_pose(delta)
	_ear_left -= delta
	if _ear_left <= 0.0:
		_ear_left = randf_range(3.0, 7.0)
		_ear_t = 0.0
	if _ear_t >= 0.0:
		_ear_t += delta
		if _ear_t > 0.35:
			_ear_t = -1.0
	_apply()


## 자세 옮기기는 관절마다 용수철로(#114): 다리·몸이 먼저, 머리·귀·꼬리는 조금 늦게 따라와 살짝 넘쳤다 돌아온다.
func _tick_pose(delta: float) -> void:
	var target: Dictionary = POSES[pose]
	var keys := {}
	for j in _pose_cur:
		keys[j] = true
	for j in target:
		keys[j] = true
	var dt := minf(delta, 1.0 / 30.0)
	for j: String in keys:
		var goal := float(target.get(j, 0.0))
		var x := float(_pose_cur.get(j, 0.0))
		var v := float(_pose_vel.get(j, 0.0))
		var om: float = POSE_OMEGA.get(j, POSE_OMEGA.get(j.trim_prefix("far_"), 11.0))
		v += (om * om * (goal - x) - 2.0 * POSE_DAMPING * om * v) * dt
		x += v * dt
		if absf(x) < 0.05 and absf(v) < 0.05 and not target.has(j):
			_pose_cur.erase(j)
			_pose_vel.erase(j)
		else:
			_pose_cur[j] = x
			_pose_vel[j] = v


## 지금 빠르기의 걸음(GAITS 두 줄 사이를 섞는다): [빠르기, 한 바퀴, 땅에 붙은 몫, 드는 높이, 딛는 때, 달리는 정도 0~1].
func _gait() -> Array:
	var v := _speed if _speed > 0.0 else 250.0
	var a: Array = GAITS[0]
	var b: Array = GAITS[0]
	for row: Array in GAITS:
		b = row
		if v <= float(row[0]):
			break
		a = row
	var k := 0.0 if a == b else smoothstep(float(a[0]), float(b[0]), v)
	var when: Array = []
	for i in 4:
		when.append(lerpf(a[4][i], b[4][i], k))
	var run := k if b == GAITS[-1] and a != b else (1.0 if a == GAITS[-1] else 0.0)
	return [v, lerpf(a[1], b[1], k), lerpf(a[2], b[2], k), lerpf(a[3], b[3], k), when, run]


## 뛰어넘기: 떠 있는 동안 다리를 뻗고, 오를 때는 고개 쪽이 들리고 내릴 때는 숙는다. 내려서면 몸이 눌렸다 펴진다.
func _tick_air(delta: float, dog: Node2D) -> void:
	var up: bool = dog != null and dog.get("hopping") == true and absf(dog.global_position.y - _prev_y) > 0.2
	var vy := (dog.global_position.y - _prev_y) / maxf(delta, 0.001) if dog else 0.0
	if dog:
		_prev_y = dog.global_position.y
	var was := _air
	_air = move_toward(_air, 1.0 if up else 0.0, delta * (9.0 if up else 11.0))
	if was >= 0.9 and _air < 0.9 and not up:
		_kick("drop", 150.0)
	_air_tilt = lerpf(_air_tilt, clampf(vy * 0.045, -20.0, 18.0) if up else 0.0, 1.0 - exp(-14.0 * delta))


func _kick(joint: String, dv: float) -> void:
	var q: Array = _sec.get(joint, [0.0, 0.0])
	q[1] += dv
	_sec[joint] = q


func _tick_secondary(delta: float, speed: float) -> void:
	var dv := speed - _prev_speed
	_prev_speed = speed
	if absf(dv) > 1.0:
		_kick("tilt", -dv * KICK_TILT)  # 멈추면 앞으로 쏠린다(+), 달려 나가면 뒤로
		_kick("ear", clampf(dv, -300.0, 300.0) * KICK_EAR)
	var dt := minf(delta, 1.0 / 30.0)
	for j: String in _sec.keys():
		var q: Array = _sec[j]
		var om: float = SECONDARY[j][0]
		q[1] += (-om * om * q[0] - 2.0 * float(SECONDARY[j][1]) * om * q[1]) * dt
		q[0] = clampf(q[0] + q[1] * dt, -14.0, 14.0)
		if absf(q[0]) < 0.02 and absf(q[1]) < 0.05:
			_sec.erase(j)
		else:
			_sec[j] = q


func _angles() -> Dictionary:
	var w := _walk
	var gait := _gait()
	var run: float = float(gait[5]) * w
	var wag_speed := 7.0 + 5.0 * w + 7.0 * excited
	var wag_amp := 1.0 + 0.6 * w + 1.2 * excited
	var out := {
		"head": sin(_phase * 2.0) * HEAD_BOB * w * (1.0 - run) + sin(_time * 1.1) * 1.0,
		"ear": sin(_phase * 2.0 + 1.2) * 4.0 * w + sin(_time * 1.7) * 1.5,
		"tail1": sin(_time * wag_speed) * TAIL_WAG.x * wag_amp - 24.0 * run,
		"tail2": sin(_time * wag_speed - 0.7) * TAIL_WAG.y * wag_amp,
		"tail3": sin(_time * wag_speed - 1.4) * TAIL_WAG.z * wag_amp,
	}
	# 숨쉬기(가만히 있을 때 목이 아주 조금 오르내린다)와 가끔 귀를 털 듯 움찔(#114)
	out["neck"] = float(out.get("neck", 0.0)) + sin(_time * TAU * 0.35) * 1.4 * (1.0 - w)
	if _ear_t >= 0.0:
		out["ear"] = float(out["ear"]) + sin(_ear_t / 0.35 * TAU) * 9.0
	for j: String in _pose_cur:
		out[j] = float(out.get(j, 0.0)) + float(_pose_cur[j])
	if pose == &"sniff" or pose == &"sniff_walk":
		out["head"] = float(out["head"]) + sin(_time * 22.0) * 2.5  # 킁킁
	# 쫑긋(perk): 귀를 세우고 고개를 든다. 올려다보기: 목과 고개를 위로(하윤 쪽).
	var ease_perk := _perk * _perk * (3.0 - 2.0 * _perk)
	out["ear"] = float(out["ear"]) - 18.0 * ease_perk
	out["head"] = float(out["head"]) - 9.0 * ease_perk - 14.0 * look_up
	out["neck"] = float(out["neck"]) - 10.0 * look_up
	if _bark_t >= 0.0:
		out["head"] = float(out["head"]) + BARK_HEAD * sin(clampf(_bark_t / BARK_SECONDS, 0.0, 1.0) * PI)
	for j: String in _sec:
		out[j] = float(out.get(j, 0.0)) + float(_sec[j][0])
	# 달리기: 뒷발로 찰 때 앞이 들리고 앞발로 디딜 때 숙는다. 네 발이 다 뜨는 동안 몸이 떠오른다.
	var beat := sin(_phase - 0.9)
	out["tilt"] = float(out.get("tilt", 0.0)) - beat * GALLOP_ROCK * run + _air_tilt
	out["neck"] = float(out["neck"]) + beat * GALLOP_ROCK * 0.7 * run - _air_tilt * 0.5
	out["drop"] = float(out.get("drop", 0.0)) + WALK_DROP * w - sin(_phase * 2.0 + 0.6) * 2.5 * w * (1.0 - run) \
			- maxf(0.0, sin(_phase - 4.4)) * GALLOP_RISE * run
	out["ear"] = float(out["ear"]) + 10.0 * _air + sin(_phase + 1.0) * 9.0 * run
	_solve_legs(out, gait, w)
	return out


## 발 자리에서 다리 각도와 몸 높이(root_x·root_y, 캔버스 px)를 구한다.
func _solve_legs(out: Dictionary, gait: Array, w: float) -> void:
	var turn := _phase / TAU
	var stance: float = gait[2]
	var reach := float(gait[1]) / ART_SCALE * stance
	var legs := [
		["", "hip", "hock", "hind_paw", HIND_HEEL, HIND_TOE, -1.0, "hind"], ["far_", "hip", "hock", "hind_paw", HIND_HEEL, HIND_TOE, -1.0, "hind"],
		["", "shoulder", "wrist", "front_paw", FRONT_HEEL, FRONT_TOE, -1.0, "front"], ["far_", "shoulder", "wrist", "front_paw", FRONT_HEEL, FRONT_TOE, -1.0, "front"],
	]
	var fk := clampf(float(out.get("hind_fk", 0.0)), 0.0, 1.0)
	out["root_x"] = float(out.get("shift", 0.0))
	out["root_y"] = 0.0
	var need := -INF
	var tops: Array = []
	var goals: Array = []
	var rolls: Array = []
	for i in 4:
		var leg: Array = legs[i]
		var hind := i < 2
		var p := fposmod(turn - float(gait[4][i]), 1.0)
		var step := _step(p, stance, reach, gait[3])
		var x := step.x * w + float(out.get(leg[7], 0.0))
		var up := step.y * w
		var pitch := step.z * w
		# 떠 있는 동안: 앞발은 앞으로, 뒷발은 뒤로 뻗는다
		x = lerpf(x, -62.0 if hind else 58.0, _air)
		up = lerpf(up, 26.0 if hind else 44.0, _air)
		pitch = lerpf(pitch, 50.0 if hind else 30.0, _air)
		var far := FAR_SHIFT if leg[0] == "far_" else Vector2.ZERO
		var paw: Vector2 = JOINTS[leg[3]][1]
		var goal := paw + far + Vector2(x, -up) + Limb.roll(pitch, leg[4], leg[5])
		var top := _canvas_pt(leg[0] + leg[1], out)
		goals.append(goal)
		rolls.append(pitch)
		tops.append(top)
		var full: float = ((JOINTS[leg[2]][1] - JOINTS[leg[1]][1]) as Vector2).length() + ((JOINTS[leg[3]][1] - JOINTS[leg[2]][1]) as Vector2).length()
		full *= 0.9995
		if hind and fk > 0.5:
			continue
		var dx := goal.x - top.x
		var reach_y := goal.y - sqrt(maxf(full * full - dx * dx, 400.0)) - top.y
		need = reach_y if need == -INF else Limb.soft_max(need, reach_y, 3.0)
	out["root_y"] = -Limb.soft_max(-need, -REACH_DROP, 4.0) + float(out.get("drop", 0.0))
	for i in 4:
		var leg: Array = legs[i]
		var j0: String = leg[0] + leg[1]
		var j1: String = leg[0] + leg[2]
		var j2: String = leg[0] + leg[3]
		var upper: Vector2 = JOINTS[leg[2]][1] - JOINTS[leg[1]][1]
		var lower: Vector2 = JOINTS[leg[3]][1] - JOINTS[leg[2]][1]
		var base := float(out.get("tilt", 0.0)) + (float(out.get("rear", 0.0)) if i < 2 else 0.0)
		var top: Vector2 = tops[i] + Vector2(0.0, out["root_y"])
		var a := Limb.solve(top, goals[i], upper, lower, leg[6])
		var k := 1.0 - fk if i < 2 else 1.0
		var own: String = leg[1] if i < 2 else j0  # 뒷다리 자세 각도는 두 다리가 같이 쓴다
		var add0 := float(_pose_cur.get(own, 0.0)) if i < 2 else 0.0
		var add1 := float(_pose_cur.get(leg[2], 0.0)) if i < 2 else 0.0
		var add2 := float(_pose_cur.get(leg[3], 0.0)) if i < 2 else 0.0
		out[j0] = (a.x - base) * k + add0
		out[j1] = (a.y - a.x) * k + add1
		out[j2] = (float(rolls[i]) - a.y) * k + add2 - float(out.get("tilt", 0.0)) * (1.0 - k)
	# 앉는 도중: 무릎이 뒤에서 앞으로 넘어가며 다리가 펴져 땅속으로 들어간다. 접히는 다리처럼 세로로 줄여 땅에 둔다.
	if fk > 0.0:
		for side: String in ["", "far_"]:
			var hip_y: float = (_canvas_pt(side + "hip", out)).y - cutout.canvas.y
			var paw: Vector2 = JOINTS["hind_paw"][1] + (FAR_SHIFT if side == "far_" else Vector2.ZERO) - Vector2(cutout.canvas.x * 0.5, cutout.canvas.y)
			var xf := _joint_xf(side + "hind_paw", out, {})
			var low := maxf((xf * ((paw + HIND_HEEL) * ART_SCALE)).y, (xf * ((paw + HIND_TOE) * ART_SCALE)).y) / ART_SCALE
			if low > 0.0:
				out[side + "hip_fold"] = clampf(-hip_y / (low - hip_y), 0.35, 1.0)


## 걸음 자리 p(0 = 딛는 순간)에서 발의 [앞뒤, 든 높이, 뒤꿈치 든 각도](캔버스 px·도). 붙어 있는 동안은 땅과 같은 빠르기로 뒤로 간다.
static func _step(p: float, stance: float, reach: float, lift: float) -> Vector3:
	if p < stance:
		var q := p / stance
		return Vector3(reach * (0.5 - q), 0.0, STRIKE_PITCH * (1.0 - smoothstep(0.0, 0.25, q)) + PUSH_PITCH * smoothstep(0.6, 1.0, q))
	var u := (p - stance) / (1.0 - stance)
	return Vector3(lerpf(-0.5, 0.5, u - sin(TAU * u) * 0.1) * reach, lift * sin(PI * u),
			lerpf(PUSH_PITCH, STRIKE_PITCH, smoothstep(0.25, 0.95, u)) + 16.0 * sin(PI * u))


## 관절 축의 지금 자리(캔버스 px). 다리 각도를 정하기 전에 몸통 쪽만 계산한다.
func _canvas_pt(joint: String, ang: Dictionary) -> Vector2:
	var base := joint.trim_prefix("far_")
	var off := Vector2(cutout.canvas.x * 0.5, cutout.canvas.y)
	var at: Vector2 = JOINTS[base][1] + (FAR_SHIFT if joint.begins_with("far_") else Vector2.ZERO)
	return _joint_xf(JOINTS[base][0], ang, {}) * ((at - off) * ART_SCALE) / ART_SCALE + off


func _apply() -> void:
	var ang := _angles()
	var cache := {}
	for bone in _bones:
		var s := bone[0] as Sprite2D
		s.transform = _joint_xf(bone[1], ang, cache) * (bone[2] as Transform2D)


func _joint_xf(joint: String, ang: Dictionary, cache: Dictionary) -> Transform2D:
	if cache.has(joint):
		return cache[joint]
	var far := joint.begins_with("far_")
	var base := joint.trim_prefix("far_")
	var def: Array = JOINTS[base]
	var parent: String = def[0]
	var parent_xf := Transform2D.IDENTITY
	if base == "root":
		# 몸 전체: 옮기고(root_x·root_y) 등 가운데를 축으로 기울인다(tilt)
		var c := (BODY_PIVOT - Vector2(cutout.canvas.x * 0.5, cutout.canvas.y)) * ART_SCALE
		var move := Vector2(float(ang.get("root_x", 0.0)), float(ang.get("root_y", 0.0))) * ART_SCALE
		parent_xf = Transform2D(0.0, move + c) * Transform2D(deg_to_rad(float(ang.get("tilt", 0.0))), Vector2.ZERO) * Transform2D(0.0, -c)
	elif not parent.is_empty():
		var pj := parent
		if far and parent != "root" and parent != "rear":
			pj = "far_" + parent
		parent_xf = _joint_xf(pj, ang, cache)
	var pivot: Vector2 = (def[1] - Vector2(cutout.canvas.x * 0.5, cutout.canvas.y)) * ART_SCALE
	if far:
		pivot += FAR_SHIFT * ART_SCALE
	var a := deg_to_rad(float(ang.get(joint, 0.0)))
	var turn := Transform2D(a, Vector2.ZERO)
	var fold := float(ang.get(joint + "_fold", 1.0))
	if fold < 1.0:
		# 화면 세로 방향으로만 줄인다(부모가 돌아 있어도)
		var tip := parent_xf.get_rotation()
		turn = Transform2D(-tip, Vector2.ZERO) * Transform2D(Vector2(1, 0), Vector2(0, fold), Vector2.ZERO) * Transform2D(tip, Vector2.ZERO) * turn
	var xf := parent_xf * Transform2D(0.0, pivot) * turn * Transform2D(0.0, -pivot)
	cache[joint] = xf
	return xf
