class_name HayunRig
extends Node2D
## 하윤 컷아웃 움직임(#94). Cutout이 조각을 PSD 모습 그대로 붙이면, 여기서 관절을 돌려 걷게 한다.
## - 조각은 Cutout 아래 한 층에 그대로 둔다(그림자·물그림자가 Visual을 복사해 자식 순서대로 맞추기 때문).
##   관절은 노드가 아니라 계산으로 잇는다: 관절 변환 = 부모 관절 변환 × (축을 중심으로 돌리기).
## - 먼 쪽 팔다리는 가까운 쪽 조각을 복사해 어둡게 해서 맨 뒤에 깐다(그림 담당과 정함: 한 세트만 그린다).
## - 다리는 각도를 정하지 않고 **발 자리를 먼저 정한 뒤 거기에 맞춘다**(#170, Limb.solve). 디딘 발은 땅에 붙어 있고,
##   자세가 바뀌어도(쪼그리기·줍기·던지기) 발이 미끄러지지 않는다. 앉는 자세(fk 1)만 각도로 정한다.
## - 걷기는 시간이 아니라 걸은 거리로 굴린다.
## - 꽁지머리는 걸을 때 뒤로 날리고 가만히 있어도 살랑인다. 눈은 가끔 깜빡인다.
## 관절 자리(PIVOTS)는 char_hayun.json 캔버스 px(그림 2배 크기, 원점 왼쪽 위)다. 그림이 바뀌면 다시 잡는다.
## 담당: A(하윤).

const CHARACTER := "hayun"
## 그림은 게임 크기의 2배로 들어온다.
const ART_SCALE := 0.5

## 관절 → [부모 관절, 축(캔버스 px)]. 부모가 ""면 몸(root).
const JOINTS := {
	"root": ["", Vector2(191, 645)],
	# 상체: 엉덩이를 축으로 앞뒤로 숙인다(몸통·머리·팔·바지). 다리는 root에 붙어 있어 같이 숙지 않는다.
	"torso": ["root", Vector2(190, 335)],
	"head": ["torso", Vector2(204, 165)],
	"ponytail": ["head", Vector2(152, 152)],
	"hip": ["root", Vector2(187, 336)],
	"skirt": ["torso", Vector2(208, 328)],
	"knee": ["hip", Vector2(183, 470)],
	"ankle": ["knee", Vector2(178, 548)],
	"shoulder": ["torso", Vector2(174, 198)],
	"elbow": ["shoulder", Vector2(165, 288)],
}
## 조각 → 관절. 여기 없는 조각은 몸(root)에 붙는다.
const PART_JOINT := {
	"body": "torso", "head": "head", "mouth_neutral": "head", "eye_open": "head", "eyelid": "head", "brow_neutral": "head",
	"hair_front": "head", "hair_tie": "head", "hat": "head", "ponytail": "ponytail",
	"skirt": "skirt", "leg_upper": "hip", "leg_lower": "knee", "foot": "ankle", "bandage": "hip",
	"arm_upper": "shoulder", "arm_lower": "elbow", "hand": "elbow", "bracelet": "elbow",
}
## 팔(어깨·팔꿈치와 거기 붙은 조각)을 원본 자리보다 앞으로 옮긴다(캔버스 px).
## 원본은 팔이 몸통 뒤쪽 끝에 붙어 있어 옆에서 걸을 때 등에 매달린 것처럼 보였다.
const ARM_SHIFT := Vector2(0, 0)
const ARM_JOINTS := ["shoulder", "elbow"]

## 먼 쪽에 복사할 조각(가까운 쪽 이름). 반창고·팔찌는 화면 쪽에만 있다.
## 그리는 순서는 원본 레이어 순서(z)를 따른다 — 정강이가 허벅지 위에 오면 무릎이 인형 관절처럼 보인다.
## 바지도 먼 쪽에 하나 더 깔아 먼 다리를 따라 흔든다(뒤쪽 바짓단이 보이게).
const FAR_COPIES := ["arm_upper", "arm_lower", "hand", "leg_upper", "leg_lower", "foot", "skirt"]
const FAR_TINT := Color(0.86, 0.81, 0.78)  # 회색이 아니라 같은 색을 살짝 그늘지게(진하면 따로 노는 물건처럼 보인다)
## 먼 쪽 팔다리는 몸 뒤로 조금 비킨다(캔버스 px).
const FAR_SHIFT := Vector2(-7, -2)

## 걸음 한 바퀴(두 걸음)의 거리(게임 px). 발소리 간격(110px)의 두 배.
const CYCLE := 220.0
## 한 발이 땅에 붙어 있는 몫(나머지는 앞으로 넘어온다). 붙어 있는 동안 발은 땅과 같은 빠르기로 뒤로 간다.
const STANCE := 0.56
## 넘어오는 발을 드는 높이(캔버스 px).
const FOOT_LIFT := 26.0
## 디딜 때 발끝을 드는 각도, 차고 나갈 때 뒤꿈치를 드는 각도(도).
const STRIKE_PITCH := -14.0
const PUSH_PITCH := 28.0
## 발목에서 본 뒤꿈치·발끝 자리(캔버스 px, char_hayun_foot 그림).
const HEEL := Vector2(-42, 97)
const TOE := Vector2(62, 97)
## 서 있을 때 두 발을 앞뒤로 조금 벌린다(겹치면 외다리로 서 있는 것 같았다).
const STAND_FOOT := -7.0
const STAND_FAR_FOOT := 21.0
## 걷기를 멈추면 앞서 있던 발·뒤처진 발이 이만큼 들려서 제자리로 온다(땅에 끌리지 않게).
const SETTLE_LIFT := 0.22
## 팔은 뒤보다 앞으로 더 흔든다(도).
const ARM_SWING_FRONT := 34.0
const ARM_SWING_BACK := 18.0
## 아래팔이 위팔보다 반 박자 늦게 따라온다(#161: 팔이 막대처럼 한 덩어리로 흔들렸다). 늦는 위상(라디안)과 몫.
const ARM_LAG_PHASE := 0.7
const ARM_LAG := 0.45
## 바지가 허벅지를 따라 도는 몫. 많이 굽히면 거의 다 따라간다(SKIRT_DEEP, _skirt).
## 바지는 모양 그대로 돌린다(기울이기로 밀면 늘어나 보인다). 축은 윗옷 밑단에 가려지는 높이라 허리선은 안 보인다.
const SKIRT_FOLLOW := 0.5
const FAR_SKIRT_FOLLOW := 0.6
const SKIRT_DEEP := 0.94
## 팔꿈치는 거의 굽히지 않는다: 소매가 통으로 그려져 있어 많이 굽히면 아래팔 소매 윗단이 꺾여 드러난다.
const ELBOW_BEND := 18.0
## 몸통 그림의 겨드랑이 그늘 색과, 그것을 바꿀 몸통 옆면 색. 그림 위쪽 이만큼 줄 안에서만 바꾼다.
const ARMPIT_SHADE := Color8(239, 146, 64)
const BODY_SIDE := Color8(255, 185, 131)
const ARMPIT_ROWS := 120

## 아래팔 소매 그림의 위쪽을 이만큼(그림 px) 잘라 낸다(팔꿈치 축 위의 둥근 윗단).
const FOREARM_CROP := 14
## 그 아래로 이만큼(그림 px)에 걸쳐 서서히 나타난다.
const FOREARM_FADE := 22
const HAIR_TRAIL := 7.0
const HAIR_SWAY := 3.0
## 꽁지머리는 이만큼의 마디로 나눈 띠(메시)로 그려 부드럽게 휜다(#170: 한 장이 통째로 돌아 판자 같았고, 앉으면 끝이 땅에 박혔다).
const HAIR_LINKS := 20
## 땅에 닿으면 이 반지름(캔버스 px)으로 휘어 땅 위에 눕는다.
const HAIR_CURL := 130.0

## 자세(#98): 관절 → 각도(도). 걷기 각도에 더해진다. 앞(오른쪽)으로 드는 쪽이 음수.
## 다리는 발을 땅에 둔 채 몸을 옮겨서 굽힌다(#170, 캔버스 px): drop 엉덩이를 낮춤 / shift 몸을 앞(+)뒤(-)로 /
## foot·far_foot 그 발을 앞뒤로 옮김 / lift·far_lift 발을 듦 / pitch·far_pitch 뒤꿈치를 듦(도).
## fk 1인 자세(앉기)만 hip·knee·ankle 각도를 쓰고, 땅에 닿는 높이는 발·바지로 맞춘다(_seat_height).
const POSES := {
	&"stand": {},
	# 쪼그려 앉기(하늘이 만남 3-4, 돌 줍기 5-4): 발은 그대로 두고 엉덩이를 뒤로 빼며 내려앉는다.
	&"crouch": {"drop": 136.0, "shift": -74.0, "pitch": 6.0, "far_pitch": 4.0, "far_foot": 14.0,
			"shoulder": -46.0, "elbow": -22.0, "far_shoulder": -40.0, "far_elbow": -26.0,
			"torso": 27.0, "head": -13.0, "ponytail": 6.0},
	# 벤치에 앉기(2-5, 3-3): 허벅지는 앞으로 눕고 종아리는 내린다. 손은 무릎 위에.
	&"sit": {"fk": 1.0, "torso": 4.0, "hip": -85.0, "knee": 85.0, "ankle": 0.0, "far_hip": -82.0, "far_knee": 80.0, "far_ankle": 2.0,
			"shoulder": -22.0, "elbow": -45.0, "far_shoulder": -18.0, "far_elbow": -45.0,
			"head": 3.0},
	# 연줄 잡기(들판 연 날리기 2-3, #111): 두 손을 앞으로 들어 줄을 잡고 연을 올려다본다.
	&"kite": {"shoulder": -62.0, "elbow": -28.0, "far_shoulder": -50.0, "far_elbow": -40.0, "head": -12.0,
			"torso": -3.0, "ponytail": -2.0},
	# 피리 불기(숲 4-2, #111): 두 손을 입 앞으로 모으고 고개를 살짝 숙인다.
	&"flute": {"shoulder": -58.0, "elbow": -118.0, "far_shoulder": -50.0, "far_elbow": -122.0, "head": 2.0,
			"torso": 2.0},
	# 손전등 비추기(철교 6-2, #116): 가까운 팔을 앞으로 뻗어 아래를 비추고, 먼 팔은 몸 옆에. 고개는 아래를 본다.
	&"flashlight": {"shoulder": -48.0, "elbow": -14.0, "far_shoulder": -14.0, "far_elbow": -24.0, "head": 9.0,
			"torso": 5.0, "ponytail": 3.0},
	# 비탈 미끄러지기(#167): 엉덩이로 타고 다리를 앞으로 뻗는다. 뒷손은 땅을 짚고 먼 팔은 번쩍 든다.
	&"slide": {"fk": 1.0, "hip": -78.0, "knee": 18.0, "ankle": -10.0, "far_hip": -88.0, "far_knee": 34.0, "far_ankle": -14.0,
			"shoulder": 34.0, "elbow": -22.0, "far_shoulder": -128.0, "far_elbow": -18.0,
			"torso": -20.0, "head": 12.0, "ponytail": 30.0},
	# 바닥에 앉기(오프닝 0-1 마루, 배 위 7-6): 다리를 앞으로 뻗는다.
	&"sit_floor": {"fk": 1.0, "hip": -108.0, "knee": 22.0, "ankle": 2.0, "far_hip": -114.0, "far_knee": 36.0, "far_ankle": 0.0,
			"shoulder": -30.0, "elbow": -30.0, "far_shoulder": -26.0, "far_elbow": -30.0,
			"head": 4.0},
}
## 자세 옮기기는 관절마다 용수철로 한다(#114). 모든 관절이 같은 빠르기로 같이 도착하면 꼭두각시처럼 보여서,
## 몸통·다리가 먼저 가고 팔·머리·꽁지머리가 조금씩 늦게 따라오며 살짝 넘쳤다 돌아온다(끌려오는 느낌).
## 값 = 고유 진동수(rad/s). 클수록 빨리 따라간다.
const POSE_OMEGA := {
	"torso": 13.0, "hip": 13.0, "knee": 13.0, "ankle": 13.0, "far_hip": 12.0, "far_knee": 12.0, "far_ankle": 12.0,
	"drop": 12.0, "shift": 12.0, "fk": 12.0, "head": 9.5, "shoulder": 9.0, "elbow": 8.0, "far_shoulder": 8.5,
	"far_elbow": 7.5, "ponytail": 6.0,
}
const POSE_DAMPING := 0.72  # 1보다 작으면 살짝 넘쳤다 돌아온다
## 숨쉬기(가만히 있을 때): 몸통·어깨가 아주 조금 오르내린다.
const BREATH_HZ := 0.28
const BREATH_TORSO := 0.9
const BREATH_SHOULDER := 1.4
## 걸을 때 몸이 앞으로 조금 기운다(밀고 나가는 힘), 고개는 반대로 조금 든다.
const WALK_LEAN := 3.5
## 돌 던지기(물수제비 5-4). 물수제비는 옆으로 낮게 던진다(사이드암): 무릎을 굽혀 몸을 낮추고,
## 던지는 팔 반대쪽 발(먼 발)을 앞으로 내딛고, 팔을 허리 높이로 뒤에서 앞으로 휘둘러
## 손이 몸 앞 허리 높이에 왔을 때 놓는다(돌이 물과 약 20도로 낮고 평평하게 날아가야 잘 튄다). 팔은 앞으로 마저 따라간다.
## 키: [초, {관절: 도}]. 사이는 부드럽게 잇는다. 걷기·자세 각도에 더해진다.
const THROW_KEYS := [
	[0.0, {}],
	# 준비: 무릎을 굽혀 몸을 낮추고, 무게를 뒤로 싣고, 팔을 허리 뒤로 낮게 당긴다
	[0.35, {"drop": 22.0, "shift": -16.0, "shoulder": 44.0, "elbow": -18.0, "far_shoulder": -22.0, "far_elbow": -20.0,
			"torso": 12.0, "head": -5.0, "ponytail": -3.0}],
	# 내딛기: 먼 발을 들어 앞으로 옮기는 중. 팔은 가장 뒤(허리 높이).
	[0.5, {"drop": 26.0, "shift": -4.0, "far_foot": 48.0, "far_lift": 22.0, "far_pitch": -8.0, "pitch": 6.0,
			"shoulder": 52.0, "elbow": -20.0, "far_shoulder": -34.0, "far_elbow": -24.0, "torso": 8.0, "head": -4.0, "ponytail": -5.0}],
	[0.62, {"drop": 34.0, "shift": 24.0, "far_foot": 84.0, "pitch": 16.0,
			"shoulder": 44.0, "elbow": -18.0, "far_shoulder": -24.0, "far_elbow": -24.0, "torso": 12.0, "head": -4.0, "ponytail": -5.0}],
	# 휘두르기 → 놓기: 손이 몸 앞 허리 높이(어깨 약 -30도), 무게는 앞발로
	[0.74, {"drop": 38.0, "shift": 40.0, "far_foot": 84.0, "pitch": 26.0,
			"shoulder": -30.0, "elbow": -6.0, "far_shoulder": 16.0, "far_elbow": -14.0, "torso": 20.0, "head": -9.0, "ponytail": 8.0}],
	# 따라가기: 팔이 앞으로 마저 나가고 몸은 낮게 남는다
	[0.95, {"drop": 36.0, "shift": 46.0, "far_foot": 84.0, "pitch": 30.0,
			"shoulder": -62.0, "elbow": -14.0, "far_shoulder": 20.0, "far_elbow": -14.0, "torso": 23.0, "head": -12.0, "ponytail": 10.0}],
	# 앞발을 들어 제자리로
	[1.25, {"drop": 16.0, "shift": 4.0, "far_foot": 34.0, "far_lift": 16.0, "shoulder": -20.0, "elbow": -10.0,
			"torso": 8.0, "head": -4.0}],
	[1.5, {}],
]
## 손을 놓는 때(초) = 휘두르기 키.
const THROW_RELEASE_AT := 0.74
## 손목 만지기(대기 동작, 장면표 "손목 만지기" — 팔찌 복선). 화면 쪽 손목을 몸 앞에 들고
## 먼 손이 와서 문지른다. 고개를 숙여 내려다본다. 서 있을 때 / 앉아 있을 때 키가 다르다(앉으면 손이 이미 무릎 위).
const WRIST_KEYS := [
	[0.0, {}],
	[0.55, {"shoulder": 6.0, "elbow": -86.0, "far_shoulder": -13.0, "far_elbow": -84.0, "head": 14.0, "torso": 4.0, "drop": 1.5}],
	[2.15, {"shoulder": 6.0, "elbow": -86.0, "far_shoulder": -13.0, "far_elbow": -84.0, "head": 15.0, "torso": 5.0, "drop": 1.5}],
	[2.8, {}],
]
const WRIST_SIT_KEYS := [
	[0.0, {}],
	[0.55, {"shoulder": -6.0, "elbow": -12.0, "far_shoulder": -18.0, "far_elbow": -6.0, "head": 10.0, "torso": 4.0}],
	[2.15, {"shoulder": -6.0, "elbow": -12.0, "far_shoulder": -18.0, "far_elbow": -6.0, "head": 11.0, "torso": 4.0}],
	[2.8, {}],
]
## 줍기(#114): 무릎을 굽히며 허리를 숙여 손을 땅 가까이 → 집고 → 일어난다. 집는 때 = PICKUP_GRAB_AT.
const PICKUP_KEYS := [
	[0.0, {}],
	# 쪼그리며 숙인다: 발은 그대로, 엉덩이를 뒤로 빼며 내려간다. 고개는 물건을 본다.
	[0.42, {"drop": 128.0, "shift": -66.0, "pitch": 8.0, "far_pitch": 5.0, "torso": 52.0, "shoulder": -58.0, "elbow": -10.0,
			"far_shoulder": -30.0, "far_elbow": -34.0, "head": -14.0, "ponytail": -12.0}],
	# 손이 땅의 물건까지 닿는다(#120 모션 손질: 손이 무릎께에서 멈춰 집는 것 같지 않았다. #170에서 발 붙이고 다시 맞춤)
	[0.62, {"drop": 134.0, "shift": -66.0, "pitch": 8.0, "far_pitch": 5.0, "torso": 60.0, "shoulder": -70.0, "elbow": -6.0,
			"far_shoulder": -36.0, "far_elbow": -40.0, "head": -16.0, "ponytail": -14.0}],
	[1.05, {"drop": 10.0, "shift": -4.0, "shoulder": -26.0, "elbow": -58.0, "head": 4.0, "torso": 6.0, "ponytail": -4.0}],
	[1.45, {}],
]
const PICKUP_GRAB_AT := 0.5
## 문지르기: 손목을 잡은 동안 먼 팔꿈치를 잘게 오간다(도, 초당 번).
const WRIST_RUB := 5.0
const WRIST_RUB_HZ := 2.2

## 관성(#161): 걸음이 갑자기 시작·멈추거나 돌아설 때 몸·머리·꽁지머리가 늦게 따라와 넘쳤다 돌아온다.
## 관절 → [고유 진동수(rad/s), 감쇠]. 자세·걷기 각도 위에 더해지는 덧각(0으로 돌아간다).
const SECONDARY := {
	"ponytail": [7.5, 0.32], "torso": [8.0, 0.42], "head": [9.0, 0.45],
	"drop": [11.0, 0.5],
}
## 속도가 1px/초 바뀔 때 관절에 주는 각속도(도/초). 부호: 몸통 +는 앞으로 숙임, 머리 +는 고개 숙임, 꽁지머리 +는 뒤로.
const KICK_PONYTAIL := 0.22
const KICK_TORSO_START := 0.12
const KICK_TORSO_STOP := 0.3
const KICK_HEAD := 0.12
## 멈출 때 무릎이 눌렸다 펴진다(엉덩이가 내려가는 px/초).
const KICK_DROP_STOP := 0.6
## 돌아설 때 꽁지머리가 휙 넘어가는 세기(도/초)
const KICK_TURN_PONYTAIL := 110.0
const KICK_TURN_TORSO := -40.0

## 가만히 둘러보기(#161): 고개를 들어 먼 데를 보고, 살짝 뒤도 본다.
const GLANCE_KEYS := [
	[0.0, {}],
	[0.5, {"head": -11.0, "torso": -2.0, "ponytail": 2.0}],
	[1.7, {"head": -12.0, "torso": -2.0, "ponytail": 2.0}],
	[2.2, {"head": 4.0, "torso": 1.0}],
	[2.9, {}],
]
## 무게 옮기기: 가만히 있으면 아주 천천히 앞발과 뒷발 사이로 무게를 옮긴다.
const SHIFT_HZ := 0.11
const SHIFT_BODY := 4.0

## 지금 자세.
var pose: StringName = &"stand"
var _pose_cur: Dictionary = {}
var _pose_vel: Dictionary = {}
## 장면이 매 프레임 얹는 움직임(연을 감는 손, 돌풍에 버티는 몸, 피리 숨). 자세 위에 더해지고 같은 용수철로 따라간다.
var motion: Dictionary = {}
var _throw_t: float = -1.0
var _gesture_keys: Array = []
var _gesture_t: float = -1.0

var cutout: Cutout
## 조각 이름 → [Sprite2D, 관절, 처음 변환]
var _bones: Array = []
var _phase: float = 0.0
var _walk_dir: float = 1.0
var _stopping: bool = false
## 땅 높이(발밑 원점에서 앞으로 dx만큼 간 곳이 얼마나 아래인가, 게임 px). Player가 넣어 준다. 비탈·계단에서 두 발이 따로 딛는다.
var ground_at: Callable
var _walk: float = 0.0  # 0 = 서 있음, 1 = 걷는 중(부드럽게 섞는다)
var _time: float = 0.0
var _blink_left: float = 3.0
var _blink_t: float = -1.0
## 관성 덧각: 관절 → [각, 각속도]
var _sec: Dictionary = {}
## 꽁지머리 띠: 마디 가운데(그림 px), 그림의 캔버스 자리·크기, 지금 휜 줄(발밑 원점, 캔버스 px)과 각도.
var _hair_pts: PackedVector2Array = []
var _hair_origin := Vector2.ZERO
var _hair_size := Vector2.ONE
var _hair_line: PackedVector2Array = []
var _hair_turn: PackedFloat32Array = []
var _hair_mesh: ImmediateMesh
## 꽁지머리가 마디마다 휘는 정도(도): 뿌리가 갑자기 돌면 끝이 남아 휜다.
var _hair_bend: float = 0.0
var _prev_speed: float = 0.0
var _prev_flip: float = 1.0


func _ready() -> void:
	cutout = Cutout.new()
	cutout.name = "Cutout"
	cutout.character = CHARACTER
	cutout.art_scale = ART_SCALE
	cutout.blink = false  # 눈알 하나뿐이라 여기서 눌러서 깜빡인다
	add_child(cutout)  # _ready에서 조각을 붙인다
	_setup()


## 그림이 들어와 있나(없으면 Player가 예전 한 장짜리 그림을 쓴다).
static func available() -> bool:
	return Cutout.has_art(CHARACTER)


func _setup() -> void:
	if cutout.parts.is_empty():
		return
	# 아래팔 소매의 둥근 윗단(팔꿈치 축 위)을 지운다: 팔꿈치를 굽히면 그 윗단이 윗소매 밖으로 튀어나왔다.
	# 딱 자르면 윤곽선이 끊긴 자리에 턱이 생겨서, 위에서부터 서서히 투명해지게 한다.
	# 지운 자리는 윗소매 안쪽이라 같은 소매 색 위에 놓여 보이지 않는다.
	var lower := cutout.parts.get("arm_lower") as Sprite2D
	if lower:
		lower.texture = _fade_top(lower.texture, FOREARM_CROP, FOREARM_FADE)
	# 몸통 그림에 팔이 붙는 자리(겨드랑이)를 진한 주황 그늘로 칠해 두었다. 팔을 흔들면 그 그늘이 드러나
	# 색이 튄다 — 몸통 옆면 색으로 바꿔 둔다(위쪽 ARMPIT_ROWS줄 안에서만).
	var body := cutout.parts.get("body") as Sprite2D
	if body:
		body.texture = _recolor(body.texture, ARMPIT_SHADE, BODY_SIDE, ARMPIT_ROWS)
	_link_hair()
	# 먼 쪽 팔다리: 복사해서 맨 뒤에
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
		var base := name.trim_prefix("far_")
		var joint: String = PART_JOINT.get(base, "root")
		if joint in ARM_JOINTS:
			s.position += ARM_SHIFT * ART_SCALE
		if name.begins_with("far_"):
			joint = "far_" + joint
		_bones.append([s, joint, s.transform])
	_apply(0.0)


func _process(delta: float) -> void:
	if _bones.is_empty():
		return
	_time += delta
	var player := get_parent().get_parent() as CharacterBody2D
	var speed := absf(player.velocity.x) if player else 0.0
	var walking: bool = speed > 10.0 and (player == null or (player.is_on_floor() and not player.get("sliding")))
	if _walk <= 0.0:
		_phase = TAU * 0.25  # 가까운 발로 딛고 먼 발부터 내딛는다(55px 뒤 첫 디딤 = 첫 발소리)
	_walk = move_toward(_walk, 1.0 if walking else 0.0, delta * (6.0 if walking else 4.0))
	_stopping = _walk > 0.0 and not walking
	_walk_dir = signf(player.velocity.x * get_parent().scale.x) if walking and _is_backing(player) else 1.0
	if walking:
		_phase = fposmod(_phase + _walk_dir * speed * delta / CYCLE * TAU, TAU)
	_tick_secondary(delta, speed if walking or speed < 10.0 else 0.0)
	_tick_pose(delta)
	_tick_gesture(delta)
	_tick_blink(delta)
	_apply(delta)


## 보는 쪽과 반대로 가고 있나(돌아서는 짧은 동안). 그때는 걸음을 거꾸로 굴려야 발이 땅에 붙는다.
func _is_backing(player: CharacterBody2D) -> bool:
	return player != null and player.velocity.x * get_parent().scale.x < 0.0


## 자세를 바꾼다(stand / crouch / sit / sit_floor). 관절이 약 0.3초에 걸쳐 옮겨 간다.
func set_pose(p: StringName) -> void:
	if not POSES.has(p):
		push_warning("HayunRig: unknown pose %s" % p)
		p = &"stand"
	if p != pose:
		if _gesture_keys != PICKUP_KEYS:
			_drop_gesture()
	pose = p


## 돌 던지기 팔 동작. 손을 놓는 순간에 돌아오고(돌을 그때 띄운다), 팔은 그 뒤로 마저 돌아간다.
func play_throw() -> void:
	var total: float = THROW_KEYS[-1][0]
	var t := create_tween()
	t.tween_method(func(v: float): _throw_t = v, 0.0, total, total)
	t.tween_callback(func(): _throw_t = -1.0)
	await get_tree().create_timer(THROW_RELEASE_AT, false).timeout


## 손목 만지기 한 번. 끝나면 돌아온다. 걷기 시작하면 서둘러 내린다(걸음이 섞이면 팔이 꼬인다).
func play_wrist_touch() -> void:
	_gesture_keys = WRIST_SIT_KEYS if pose == &"sit" else WRIST_KEYS
	_gesture_t = 0.0
	while _gesture_t >= 0.0:
		await get_tree().process_frame


## 줍기 한 번(#114). 손이 땅 가까이 닿는 때(PICKUP_GRAB_AT)에 돌아오고, 일어나는 동작은 마저 이어진다.
func play_pickup() -> void:
	_gesture_keys = PICKUP_KEYS
	_gesture_t = 0.0
	await get_tree().create_timer(PICKUP_GRAB_AT, false).timeout


## 가만히 둘러보기 한 번(#161). 끝나면 돌아온다.
func play_glance() -> void:
	_gesture_keys = GLANCE_KEYS
	_gesture_t = 0.0
	while _gesture_t >= 0.0:
		await get_tree().process_frame


func _kick(joint: String, dv: float) -> void:
	var q: Array = _sec.get(joint, [0.0, 0.0])
	q[1] += dv
	_sec[joint] = q


## 관성: 속도가 바뀐 만큼, 돌아선 순간에 관절을 걷어차고 용수철로 0에 돌아오게 한다.
func _tick_secondary(delta: float, speed: float) -> void:
	var dv := speed - _prev_speed
	_prev_speed = speed
	if absf(dv) > 1.0:
		_kick("ponytail", dv * KICK_PONYTAIL)
		_kick("torso", absf(dv) * (KICK_TORSO_START if dv > 0.0 else KICK_TORSO_STOP))
		_kick("head", -dv * KICK_HEAD)
		if dv < 0.0:
			_kick("drop", -dv * KICK_DROP_STOP)
	var flip := signf(get_parent().scale.x) if get_parent() is Node2D else 1.0
	if flip != 0.0 and flip != _prev_flip:
		_prev_flip = flip
		_kick("ponytail", KICK_TURN_PONYTAIL)
		_kick("torso", KICK_TURN_TORSO)
	var dt := minf(delta, 1.0 / 30.0)
	# 꽁지머리 끝은 뿌리가 도는 반대쪽에 남는다
	var tail: Array = _sec.get("ponytail", [0.0, 0.0])
	_hair_bend = lerpf(_hair_bend, clampf(-float(tail[1]) * 0.03, -2.2, 2.2), 1.0 - exp(-9.0 * dt))
	for j: String in _sec.keys():
		var q: Array = _sec[j]
		var c: Array = SECONDARY[j]
		var om: float = c[0]
		q[1] += (-om * om * q[0] - 2.0 * float(c[1]) * om * q[1]) * dt
		q[0] += q[1] * dt
		var lim := 14.0 if j == "ponytail" else 25.0
		q[0] = clampf(q[0], -lim, lim)
		if absf(q[0]) < 0.02 and absf(q[1]) < 0.05:
			_sec.erase(j)
		else:
			_sec[j] = q


## 지금 관성 덧각(검사용).
func secondary_angles() -> Dictionary:
	var out := {}
	for j in _sec:
		out[j] = _sec[j][0]
	return out


func is_gesturing() -> bool:
	return _gesture_t >= 0.0


## 하던 동작을 내리는 구간으로 건너뛰어 서둘러 내린다(지금 들린 만큼에서 이어지게): 걷기 시작할 때, 자세가 바뀔 때(#170 — 쓰다듬는 팔과 겹쳤다).
func _drop_gesture() -> void:
	if _gesture_t < 0.0:
		return
	var hold_end: float = _gesture_keys[-2][0]
	var rise: float = _gesture_keys[1][0]
	if _gesture_t < rise:
		_gesture_t = _gesture_keys[-1][0] - _gesture_t / rise * (float(_gesture_keys[-1][0]) - hold_end)
	elif _gesture_t < hold_end:
		_gesture_t = hold_end


func _tick_gesture(delta: float) -> void:
	if _gesture_t < 0.0:
		return
	if _walk > 0.0:
		_drop_gesture()
		delta *= 2.0
	_gesture_t += delta
	if _gesture_t >= _gesture_keys[-1][0]:
		_gesture_t = -1.0


## 화면 쪽 손의 자리(전역 좌표). 던진 돌이 여기서 출발한다.
func hand_point() -> Vector2:
	var hand := cutout.parts.get("hand") as Sprite2D if cutout else null
	if hand == null:
		return global_position
	return hand.get_global_transform() * hand.get_rect().get_center()


func _tick_pose(delta: float) -> void:
	var base: Dictionary = POSES[pose]
	var keys := {}
	for j in _pose_cur:
		keys[j] = true
	for j in base:
		keys[j] = true
	for j in motion:
		keys[j] = true
	var dt := minf(delta, 1.0 / 30.0)
	for j: String in keys:
		var target := float(base.get(j, 0.0)) + float(motion.get(j, 0.0))
		var x := float(_pose_cur.get(j, 0.0))
		var v := float(_pose_vel.get(j, 0.0))
		var om: float = POSE_OMEGA.get(j, POSE_OMEGA.get(j.trim_prefix("far_"), 10.0))
		v += (om * om * (target - x) - 2.0 * POSE_DAMPING * om * v) * dt
		x += v * dt
		if absf(x) < 0.05 and absf(v) < 0.05 and not base.has(j) and not motion.has(j):
			_pose_cur.erase(j)
			_pose_vel.erase(j)
		else:
			_pose_cur[j] = x
			_pose_vel[j] = v


func _throw_angles(t: float) -> Dictionary:
	return _key_angles(THROW_KEYS, t)


## 키 [초, {관절: 도}] 사이를 부드럽게 이은 각도.
func _key_angles(keys: Array, t: float) -> Dictionary:
	for i in range(1, keys.size()):
		var b: Array = keys[i]
		if t <= b[0]:
			var a: Array = keys[i - 1]
			var u := smoothstep(0.0, 1.0, (t - a[0]) / (b[0] - a[0]))
			var ka: Dictionary = a[1]
			var kb: Dictionary = b[1]
			var out := {}
			for j in ka:
				out[j] = true
			for j in kb:
				out[j] = true
			for j: String in out:
				out[j] = lerpf(float(ka.get(j, 0.0)), float(kb.get(j, 0.0)), u)
			return out
	return {}


func _tick_blink(delta: float) -> void:
	if _blink_t >= 0.0:
		_blink_t += delta
		if _blink_t > 0.16:
			_blink_t = -1.0
		return
	_blink_left -= delta
	if _blink_left <= 0.0:
		_blink_left = randf_range(2.5, 6.0)
		_blink_t = 0.0


## 관절 각도(도)를 정한다. 앞으로 내딛는 쪽이 음수(오른쪽을 볼 때 시계 반대).
func _angles() -> Dictionary:
	var w := _walk
	# 두 발의 걸음 자리(0 = 딛는 순간). 먼 발은 반 바퀴 뒤.
	var turn := _phase / TAU
	# 팔은 다리와 반대로: s 1 = 가까운 다리가 가장 앞. 앞(-)으로 크게, 뒤(+)로 작게.
	var s := cos(_phase)
	var near_arm := s * (ARM_SWING_BACK if s > 0.0 else ARM_SWING_FRONT) * w
	var far_arm := -s * (ARM_SWING_BACK if -s > 0.0 else ARM_SWING_FRONT) * w
	# 아래팔은 위팔보다 늦게: 늦은 위상의 흔들림과 지금 흔들림의 차만큼 팔꿈치를 더 돈다
	var sl := cos(_phase - ARM_LAG_PHASE)
	var near_lag := (sl * (ARM_SWING_BACK if sl > 0.0 else ARM_SWING_FRONT) * w - near_arm) * ARM_LAG
	var far_lag := (-sl * (ARM_SWING_BACK if -sl > 0.0 else ARM_SWING_FRONT) * w - far_arm) * ARM_LAG
	var breeze := sin(_time * 1.4) * 1.6 + sin(_time * 0.7 + 1.0) * 1.0
	var out := {
		"root": 0.0,
		"head": sin(_phase * 2.0) * 1.2 * w,
		"ponytail": HAIR_TRAIL * w + sin(_phase * 2.0 + 0.8) * HAIR_SWAY * w * 0.6 + breeze,
		# 팔꿈치는 팔이 앞으로 왔을 때만 조금 굽는다
		"shoulder": near_arm, "elbow": -ELBOW_BEND * maxf(0.0, -near_arm / ARM_SWING_FRONT) * w + minf(near_lag, 0.0),
		"far_shoulder": far_arm, "far_elbow": -ELBOW_BEND * maxf(0.0, -far_arm / ARM_SWING_FRONT) * w + minf(far_lag, 0.0),
	}
	# 숨쉬기(가만히 있을 때)와 걸을 때 몸이 조금 앞으로 기우는 것(#114)
	var still := 1.0 - w
	var breath := sin(_time * TAU * BREATH_HZ)
	out["torso"] = float(out.get("torso", 0.0)) + breath * BREATH_TORSO * still + WALK_LEAN * w
	out["head"] = float(out.get("head", 0.0)) - breath * BREATH_TORSO * 0.6 * still - WALK_LEAN * 0.6 * w
	out["shoulder"] = float(out.get("shoulder", 0.0)) + sin(_time * TAU * BREATH_HZ + 0.6) * BREATH_SHOULDER * still
	out["far_shoulder"] = float(out.get("far_shoulder", 0.0)) + sin(_time * TAU * BREATH_HZ + 0.9) * BREATH_SHOULDER * still
	# 무게 옮기기(가만히 서 있을 때만)
	if pose == &"stand":
		var sh := sin(_time * TAU * SHIFT_HZ)
		out["shift"] = sh * SHIFT_BODY * still
		out["drop"] = (1.0 - absf(sh)) * 0.4 * still
	for joint: String in _sec:
		out[joint] = float(out.get(joint, 0.0)) + float(_sec[joint][0])
	for joint: String in _pose_cur:
		out[joint] = float(out.get(joint, 0.0)) + float(_pose_cur[joint])
	if _throw_t >= 0.0:
		var t := _throw_angles(_throw_t)
		for joint: String in t:
			out[joint] = float(out.get(joint, 0.0)) + float(t[joint])
	if _gesture_t >= 0.0:
		var g := _key_angles(_gesture_keys, _gesture_t)
		# 잡고 있는 동안만 문지른다(들고 내릴 때는 안 한다)
		var hold := smoothstep(0.45, 0.7, _gesture_t) * (1.0 - smoothstep(2.0, 2.3, _gesture_t))
		if _gesture_keys != WRIST_KEYS and _gesture_keys != WRIST_SIT_KEYS:
			hold = 0.0
		g["far_elbow"] = float(g.get("far_elbow", 0.0)) + sin(_gesture_t * TAU * WRIST_RUB_HZ) * WRIST_RUB * hold
		for joint: String in g:
			out[joint] = float(out.get(joint, 0.0)) + float(g[joint])
	_solve_legs(out, turn, w)
	_solve_hair(out)
	return out


## 걸음 자리 p(0~1, 0 = 딛는 순간)에서 발의 [앞뒤, 든 높이, 뒤꿈치 든 각도]. 앞뒤는 발바닥이 납작할 때의 자리(캔버스 px).
static func gait(p: float) -> Vector3:
	var reach := CYCLE / ART_SCALE * STANCE
	p = fposmod(p, 1.0)
	if p < STANCE:
		var q := p / STANCE
		# 뒤꿈치로 딛고 → 납작 → 발끝으로 찬다. 발은 땅과 똑같은 빠르기로 뒤로 간다(미끄러지지 않는다).
		var tilt := STRIKE_PITCH * (1.0 - smoothstep(0.0, 0.2, q)) + PUSH_PITCH * smoothstep(0.55, 1.0, q)
		return Vector3(reach * (0.5 - q), 0.0, tilt)
	var u := (p - STANCE) / (1.0 - STANCE)
	var x := lerpf(-0.5, 0.5, u - sin(TAU * u) * 0.11) * reach
	var pitch := lerpf(PUSH_PITCH, STRIKE_PITCH, smoothstep(0.05, 0.95, u))
	return Vector3(x, FOOT_LIFT * pow(sin(PI * u), 1.3), pitch)


## 발 자리에서 엉덩이·무릎·발목 각도와 몸 높이(root_x·root_y, 캔버스 px)를 구한다.
func _solve_legs(out: Dictionary, turn: float, w: float) -> void:
	var fk := clampf(float(out.get("fk", 0.0)), 0.0, 1.0)
	var hip: Vector2 = JOINTS["hip"][1]
	var knee: Vector2 = JOINTS["knee"][1]
	var ankle: Vector2 = JOINTS["ankle"][1]
	var upper := knee - hip
	var lower := ankle - knee
	var full := (upper.length() + lower.length()) * 0.9985
	var shift := float(out.get("shift", 0.0)) * (1.0 - fk)
	var feet := {}
	var tilt := {}
	var need := -INF
	# 멈출 때는 제자리에서 더 먼 발 하나만 들어 옮긴다(둘 다 들면 몸이 뜬다)
	var settle := maxf(absf(gait(turn).x - STAND_FOOT), absf(gait(turn + 0.5).x - STAND_FAR_FOOT))
	for side: String in ["", "far_"]:
		var stand := STAND_FOOT if side == "" else STAND_FAR_FOOT
		var g := gait(turn + (0.0 if side == "" else 0.5))
		var x := lerpf(stand, g.x, w) + float(out.get(side + "foot", 0.0))
		var up := g.y * w + float(out.get(side + "lift", 0.0))
		if _stopping and absf(g.x - stand) >= settle:
			up += SETTLE_LIFT * settle * sin(PI * w)
		var pitch := g.z * w + float(out.get(side + "pitch", 0.0))
		var slope := _ground(x + ankle.x)
		pitch += slope.y * (1.0 - clampf(up / 20.0, 0.0, 0.6))
		var roll := Limb.roll(pitch - slope.y, HEEL, TOE)
		var at := ankle + Vector2(x, slope.x - up) + roll
		feet[side] = at
		tilt[side] = pitch
		# 이 발에 다리가 닿으려면 엉덩이가 얼마나 내려와야 하나
		var dx := at.x - (hip.x + shift)
		var reach := at.y - sqrt(maxf(full * full - dx * dx, 900.0)) - hip.y
		need = reach if need == -INF else Limb.soft_max(need, reach, 3.0)
	var root_y := need + float(out.get("drop", 0.0))
	# 앉는 자세: 각도로 정하고, 발이나 바지가 땅에 닿는 높이로
	if fk > 0.0:
		root_y = lerpf(root_y, _seat_height(out), fk)
	out["root_x"] = shift
	out["root_y"] = root_y
	for side: String in ["", "far_"]:
		var a := Limb.solve(hip + Vector2(shift, root_y), feet[side], upper, lower, 1.0) * (1.0 - fk)
		var k := float(out.get(side + "hip", 0.0)) + a.x
		out[side + "hip"] = k
		out[side + "knee"] = float(out.get(side + "knee", 0.0)) + a.y - a.x
		out[side + "ankle"] = float(out.get(side + "ankle", 0.0)) + float(tilt[side]) * (1.0 - fk) - a.y
		out[side + "skirt"] = _skirt(k, float(out.get("torso", 0.0)), SKIRT_FOLLOW if side == "" else FAR_SKIRT_FOLLOW)


## 바지 각도(몸통 기준): 조금 굽히면 절반쯤, 많이 굽히면(쪼그리기·앉기) 허벅지를 거의 다 따라간다.
static func _skirt(thigh: float, torso: float, follow: float) -> float:
	var deep := smoothstep(28.0, 85.0, absf(thigh))
	return thigh * lerpf(follow, SKIRT_DEEP, deep) - torso * lerpf(clampf(absf(torso) / 30.0, 0.0, 0.7), 1.0, deep)


## 앉는 자세의 몸 높이(캔버스 px): 발바닥이나 바지 아랫단 중 낮은 것이 땅에 닿게.
func _seat_height(out: Dictionary) -> float:
	var ang := {"torso": out.get("torso", 0.0)}
	for j in ["hip", "knee", "ankle", "far_hip", "far_knee", "far_ankle"]:
		ang[j] = out.get(j, 0.0)
	ang["skirt"] = _skirt(float(ang["hip"]), float(ang["torso"]), SKIRT_FOLLOW)
	var cache := {}
	var lowest := -INF
	for bone in _bones:
		var joint: String = bone[1]
		if joint != "ankle" and joint != "far_ankle" and joint != "skirt":
			continue
		var s := bone[0] as Sprite2D
		var xf: Transform2D = _joint_xf(joint, ang, cache) * (bone[2] as Transform2D)
		var r := s.get_rect()
		for fx in [0.02, 0.5, 0.92]:
			lowest = maxf(lowest, (xf * Vector2(r.position.x + r.size.x * fx, r.end.y)).y)
	return 0.0 if lowest == -INF else -lowest / ART_SCALE


## 캔버스 x 자리의 땅: [얼마나 아래인가(캔버스 px), 기울기(도)]. 하윤이 보는 쪽이 +x다.
func _ground(canvas_x: float) -> Vector2:
	if not ground_at.is_valid():
		return Vector2.ZERO
	var dx := (canvas_x - cutout.canvas.x * 0.5) * ART_SCALE
	var y: float = ground_at.call(dx)
	var ahead: float = ground_at.call(dx + 16.0)
	var behind: float = ground_at.call(dx - 16.0)
	return Vector2(clampf(y, -45.0, 45.0) / ART_SCALE, clampf(rad_to_deg(atan2(ahead - behind, 32.0)), -30.0, 30.0))


## 꽁지머리 그림을 띠 메시로 바꾼다. 원래 조각(ponytail)은 숨겨 둔다.
## 메시는 자원이라, 그림자·물그림자가 노드를 복사해도 같은 모양을 같이 쓴다.
func _link_hair() -> void:
	var src := cutout.parts.get("ponytail") as Sprite2D
	if src == null or src.texture == null:
		return
	var img := src.texture.get_image()
	if img.is_compressed():
		img.decompress()
	_hair_size = img.get_size()
	_hair_pts.clear()
	for i in HAIR_LINKS + 1:
		var y := clampi(int(i * _hair_size.y / HAIR_LINKS), 1, int(_hair_size.y) - 2)
		var sum := 0.0
		var n := 0.0
		for x in int(_hair_size.x):
			var a := img.get_pixel(x, y).a
			sum += x * a
			n += a
		var cx: float = sum / n if n > 0.0 else (_hair_pts[-1].x if not _hair_pts.is_empty() else _hair_size.x * 0.5)
		_hair_pts.append(Vector2(cx, i * _hair_size.y / HAIR_LINKS))
	_hair_origin = src.position / ART_SCALE + Vector2(cutout.canvas.x * 0.5, cutout.canvas.y)
	_hair_mesh = ImmediateMesh.new()
	var band := MeshInstance2D.new()
	band.name = "ponytail_band"
	band.mesh = _hair_mesh
	band.texture = src.texture
	band.texture_filter = src.texture_filter
	cutout.add_child(band)
	cutout.move_child(band, src.get_index() + 1)
	src.visible = false


## 꽁지머리 사슬: 뿌리의 흔들림이 끝으로 갈수록 늦게 전해지고, 땅에 닿으면 휘어 눕는다.
func _solve_hair(out: Dictionary) -> void:
	if _hair_pts.is_empty():
		return
	var root := _joint_xf("head", out, {})
	# 첫 마디 축은 머리끈 자리(JOINTS)
	var pivot: Vector2 = JOINTS["ponytail"][1]
	var turn := rad_to_deg(root.get_rotation()) + float(out.get("ponytail", 0.0))
	var at := root * _to_local_pt(pivot) / ART_SCALE + (_hair_pts[0] + _hair_origin - pivot).rotated(deg_to_rad(turn))
	var floor_y := _ground(at.x - 60.0 + cutout.canvas.x * 0.5).x - 32.0
	var wave := 0.35 + 0.65 * _walk
	_hair_line.clear()
	_hair_turn.clear()
	_hair_line.append(at)
	_hair_turn.append(turn)
	for i in HAIR_LINKS:
		var bone := _hair_pts[i + 1] - _hair_pts[i]
		if i > 0:
			turn += (sin(_phase * 2.0 + 0.8 - i * 0.3) * 0.9 * _walk + sin(_time * 1.4 - i * 0.25) * 0.45 * wave + _hair_bend) * 14.0 / HAIR_LINKS
		# 아래로 처진 정도(0 = 곧장 아래, 90 = 뒤로 눕는다)
		var lean := rad_to_deg(bone.angle()) - 90.0 + turn
		var room := floor_y - at.y
		if lean < 90.0 and room < HAIR_CURL * (1.0 - sin(deg_to_rad(clampf(lean, -20.0, 90.0)))):
			turn += minf(rad_to_deg(bone.length() / HAIR_CURL) * 1.2, 90.0 - lean)
		elif lean > 90.0 and room < 30.0:
			turn += maxf(90.0 - lean, -12.0)
		at += bone.rotated(deg_to_rad(turn))
		_hair_line.append(at)
		_hair_turn.append(turn)


func _apply(_delta: float) -> void:
	var ang := _angles()
	var cache := {}
	for bone in _bones:
		var s := bone[0] as Sprite2D
		s.transform = _joint_xf(bone[1], ang, cache) * (bone[2] as Transform2D)
	_draw_hair()
	_blink_pose()


## 꽁지머리 띠를 다시 짠다: 마디마다 그림의 왼쪽 끝·오른쪽 끝을 휜 각도로 놓는다.
func _draw_hair() -> void:
	if _hair_mesh == null or _hair_line.size() != _hair_pts.size():
		return
	_hair_mesh.clear_surfaces()
	_hair_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in _hair_pts.size():
		var a := deg_to_rad((_hair_turn[i] + _hair_turn[mini(i + 1, _hair_turn.size() - 1)]) * 0.5)
		var row := _hair_pts[i]
		for x: float in [0.0, _hair_size.x]:
			var pt := (_hair_line[i] + Vector2(x - row.x, 0.0).rotated(a)) * ART_SCALE
			_hair_mesh.surface_set_uv(Vector2(x, row.y) / _hair_size)
			_hair_mesh.surface_add_vertex_2d(pt)
	_hair_mesh.surface_end()



## `from`에 가까운 색을 `to` 쪽으로 옮긴 사본(가까울수록 많이). 위쪽 `rows`줄만. 윤곽선·다른 색은 그대로.
static func _recolor(tex: Texture2D, from: Color, to: Color, rows: int) -> Texture2D:
	var img := tex.get_image()
	if img == null:
		return tex
	img = img.duplicate()
	if img.is_compressed():
		img.decompress()
	img.convert(Image.FORMAT_RGBA8)
	var shift := Color(to.r - from.r, to.g - from.g, to.b - from.b, 0.0)
	for y in mini(rows, img.get_height()):
		for x in img.get_width():
			var c := img.get_pixel(x, y)
			if c.a < 0.02:
				continue
			var d := Vector3(c.r - from.r, c.g - from.g, c.b - from.b).length()
			var w := clampf(1.0 - d / 0.3, 0.0, 1.0)
			if w > 0.0:
				img.set_pixel(x, y, Color(c.r + shift.r * w, c.g + shift.g * w, c.b + shift.b * w, c.a))
	return ImageTexture.create_from_image(img)


## 그림 위쪽 `cut`줄은 지우고, 그 아래 `fade`줄에 걸쳐 서서히 나타나게 한 사본.
static func _fade_top(tex: Texture2D, cut: int, fade: int) -> Texture2D:
	var img := tex.get_image()
	if img == null:
		return tex
	img = img.duplicate()
	if img.is_compressed():
		img.decompress()
	img.convert(Image.FORMAT_RGBA8)
	for y in mini(cut + fade, img.get_height()):
		var k := clampf(float(y - cut) / float(fade), 0.0, 1.0)
		k = k * k * (3.0 - 2.0 * k)
		for x in img.get_width():
			var c := img.get_pixel(x, y)
			c.a *= k
			img.set_pixel(x, y, c)
	return ImageTexture.create_from_image(img)


## 관절의 변환(Cutout 좌표). 축은 캔버스 px → Cutout 좌표(발밑 원점, ART_SCALE).
func _joint_xf(joint: String, ang: Dictionary, cache: Dictionary) -> Transform2D:
	if cache.has(joint):
		return cache[joint]
	var far := joint.begins_with("far_")
	var base := joint.trim_prefix("far_")
	var def: Array = JOINTS[base]
	var parent: String = def[0]
	var parent_xf := Transform2D.IDENTITY
	if base == "root":
		parent_xf = Transform2D(0.0, Vector2(float(ang.get("root_x", 0.0)), float(ang.get("root_y", 0.0))) * ART_SCALE)
	elif not parent.is_empty():
		var pj := parent
		if far and parent != "root" and parent != "torso":
			pj = "far_" + parent
		parent_xf = _joint_xf(pj, ang, cache)
	var pivot := _to_local_pt(def[1])
	if far:
		pivot += FAR_SHIFT * ART_SCALE
	if base in ARM_JOINTS:
		pivot += ARM_SHIFT * ART_SCALE
	var a := deg_to_rad(float(ang.get(joint, 0.0)))
	var local := Transform2D(0.0, pivot) * Transform2D(a, Vector2.ZERO) * Transform2D(0.0, -pivot)
	var xf := parent_xf * local
	cache[joint] = xf
	return xf


func _to_local_pt(canvas_px: Vector2) -> Vector2:
	return (canvas_px - Vector2(cutout.canvas.x * 0.5, cutout.canvas.y)) * ART_SCALE


## 깜빡임: 눈알을 가운데로 눌렀다 편다(감은 눈 그림이 따로 없어서).
func _blink_pose() -> void:
	var eye := cutout.parts.get("eye_open") as Sprite2D
	if eye == null or _blink_t < 0.0:
		return
	var k := 1.0 - sin(clampf(_blink_t / 0.16, 0.0, 1.0) * PI) * 0.92
	var tex_h := eye.texture.get_height() * eye.scale.y
	var center_y := eye.position.y + tex_h * 0.5
	eye.scale.y *= k
	eye.position.y = center_y - tex_h * k * 0.5


## 검사용: 지금 관절 각도(도).
func joint_angles() -> Dictionary:
	return _angles()


func walk_amount() -> float:
	return _walk
