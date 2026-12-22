class_name Spin
extends Sprite2D
## 그림을 가운데를 축으로 천천히 돌린다(큰 풍차 날개, #167). 바람이 세졌다 약해지는 만큼 빠르기가 조금 변한다.
## 하윤이 지나가도 멈추지 않는다. 이름은 Fx_<무엇>. 담당: B(연출).

## 한 바퀴 도는 시간(초). 음수면 반대로.
@export var period: float = 16.0
## 빠르기가 변하는 폭(0 = 고르게).
@export_range(0.0, 1.0) var gust: float = 0.35

var _t: float = 0.0


func _process(delta: float) -> void:
	_t += delta
	var k := 1.0 + gust * (0.6 * sin(_t * 0.43) + 0.4 * sin(_t * 0.97 + 1.3))
	rotation += TAU / period * k * delta
