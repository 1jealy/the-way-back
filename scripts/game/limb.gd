class_name Limb
extends RefCounted
## 두 마디 다리 풀기(역운동학, #170). 발이 있을 자리를 먼저 정하고, 거기에 닿게 위·아래 마디를 돌린다.
## 하윤(HayunRig)과 하늘이(DogRig)가 같이 쓴다. 각도는 도, y는 아래가 +.


## hip에서 foot까지 닿게 하는 [위 마디 회전, 아래 마디 회전](둘 다 화면 기준, 그림 그대로가 0).
## upper·lower는 그림에서의 마디 벡터. bend 1 = 무릎이 앞(오른쪽)으로, -1 = 뒤로 굽는다.
static func solve(hip: Vector2, foot: Vector2, upper: Vector2, lower: Vector2, bend: float) -> Vector2:
	var a := upper.length()
	var b := lower.length()
	var to := foot - hip
	var d := clampf(to.length(), absf(a - b) + 1.0, (a + b) * 0.9995)
	var open := acos(clampf((a * a + d * d - b * b) / (2.0 * a * d), -1.0, 1.0))
	var dir := to.angle() - open * bend
	var knee := Vector2.from_angle(dir) * a
	var shin := to.normalized() * d - knee
	return Vector2(rad_to_deg(wrapf(dir - upper.angle(), -PI, PI)), rad_to_deg(wrapf(shin.angle() - lower.angle(), -PI, PI)))


## 발을 pitch도 기울였을 때(+ = 뒤꿈치를 듦) 발목이 옮겨 가는 만큼. 발끝(toe)이나 뒤꿈치(heel)로 땅을 딛고 돈다.
## toe·heel은 발목에서 본 자리(그림 px).
static func roll(pitch: float, heel: Vector2, toe: Vector2) -> Vector2:
	var p := toe if pitch > 0.0 else heel
	return p - p.rotated(deg_to_rad(pitch))


## 여러 값 중 큰 쪽을 부드럽게(모서리가 지지 않게) 고른다.
static func soft_max(a: float, b: float, k: float) -> float:
	var h := clampf(0.5 + 0.5 * (a - b) / k, 0.0, 1.0)
	return lerpf(b, a, h) + k * h * (1.0 - h)
