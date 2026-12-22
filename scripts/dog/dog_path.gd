class_name DogPath
extends Node2D
## 하늘이가 높은 턱을 뛰어오르내리는 길(#167). 하윤이 승강대·미끄럼으로 턱을 넘으면 하늘이는 이 점들을 차례로 뛴다.
## 장소 씬에 B가 놓는다. 이름은 DogPath_<장면>. 점은 이 노드 기준, 왼쪽(또는 아래) 땅 → 돌·궤짝 위 → 오른쪽 땅.
## 담당: A(하늘이). (A 세션이 쉬는 동안 B 세션이 만듦)

@export var points: PackedVector2Array = PackedVector2Array()
## 턱(수직 벽)의 x(이 노드 기준). 하늘이와 갈 곳이 이 선의 서로 다른 쪽에 있을 때만 이 길을 쓴다.
@export var split: float = 0.0


func _ready() -> void:
	add_to_group("dog_path")


func needed(from_x: float, goal_x: float) -> bool:
	var line := global_position.x + split
	return points.size() >= 2 and (from_x < line) != (goal_x < line)


## from_x 쪽에서 시작하는 전역 좌표 점들.
func way(from_x: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	for p in points:
		out.append(global_position + p)
	if from_x >= global_position.x + split:
		out.reverse()
	return out
