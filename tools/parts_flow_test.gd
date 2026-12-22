extends SceneTree
## 장소에 놓은 부품을 실제로 써 본다: 간이역 하늘이 만남 → 열쇠 가져와 → 대합실 문,
## 숲·강가·철교의 부탁 자리. 하윤을 걸리고 E·F를 눌러서, 세워져야 할 플래그를 본다.
## godot --headless --path . --script res://tools/parts_flow_test.gd   # 종료 코드 0이면 통과 (약 6분)
## 장소 하나만 보려면 뒤에 이름을 붙인다: ... parts_flow_test.gd -- station bridge
## (앞 장소에서 세웠을 플래그만 미리 세우고 그 장소부터 걷는다. PR 전에는 인자 없이 전부 돌린다.)
##
## 부품 자리·속성만 보는 빠른 검사는 smoke_test.gd에 있다. 이건 A의 동작이 바뀌어도
## B가 놓은 자리가 여전히 풀리는지를 본다.

const PARTS: Array[StringName] = [&"house", &"field", &"station", &"forest", &"riverside", &"bridge", &"ferry"]
## 장소 하나만 돌릴 때, 앞 장소들에서 이미 서 있을 플래그
const BEFORE := {
	&"field": [&"has_map"],
	&"station": [&"has_map", &"map_caught"],
	&"ferry": [&"has_map", &"item_whistle"],
}

var _failures := 0
var _state: Node
var _main: Node
var _player: CharacterBody2D
var _dog: CharacterBody2D


func _initialize() -> void:
	_run()


func _check(ok: bool, what: String) -> void:
	print("  ok    " if ok else "  FAIL  ", what)
	if not ok:
		_failures += 1


func _wait(s: float) -> void:
	await create_timer(s).timeout


func _press(action: StringName) -> void:
	var down := InputEventAction.new()
	down.action = action
	down.pressed = true
	Input.parse_input_event(down)
	await process_frame
	await process_frame
	var up := InputEventAction.new()
	up.action = action
	up.pressed = false
	Input.parse_input_event(up)
	await process_frame


## 하윤을 걸려서 x까지 간다(최대 40초).
func _walk_to(x: float) -> void:
	var act := &"move_right" if x > _player.global_position.x else &"move_left"
	Input.action_press(act)
	for i in 2400:
		await physics_frame
		if absf(_player.global_position.x - x) < 12.0:
			break
	Input.action_release(act)


## 대사 상자가 열려 있으면 E로 끝까지 넘긴다.
func _close_dialogue() -> void:
	var box: Node = _main.dialogue_box()
	for i in 12:
		await _wait(0.5)
		if not box.visible:
			return
		await _press(&"interact")


func _wait_flag(flag: StringName, seconds: float) -> bool:
	for i in int(seconds / 0.25):
		if _state.has_flag(flag):
			return true
		await _wait(0.25)
	return _state.has_flag(flag)


func _wait_until(cond: Callable, seconds: float) -> bool:
	for i in int(seconds * 20.0):
		if cond.call():
			return true
		await _wait(0.05)
	return cond.call()


func _go(place_id: String) -> Node:
	_main.go_to("res://scenes/places/%s.tscn" % place_id)
	await _wait(2.0)
	return _main.current_place()


func _run() -> void:
	print("부품 흐름 검사 시작")
	_main = load("res://scenes/main.tscn").instantiate()
	root.add_child(_main)
	await _wait(1.0)
	_state = root.get_node("GameState")
	_player = _main.get_node("World/Player")
	_dog = _main.get_node("World/Dog")

	var only := OS.get_cmdline_user_args()
	for arg in only:
		_check(StringName(arg) in PARTS, "장소 이름 %s" % arg)
	for part in PARTS:
		if only.is_empty():
			await call("_flow_" + part)
		elif String(part) in only:
			for flag in BEFORE.get(part, []):
				_state.set_flag(flag)
			if PARTS.find(part) > PARTS.find(&"station") and not _dog.is_joined():
				_dog.join(_player)
			await call("_flow_" + part)
	_finish()


## 비탈(#167): top까지 올라갔다가 slide로 미끄러져 내려와 평지에 선다.
func _slide_hill(place: Node, slide_name: String, top: float, top_y: float, what: String) -> void:
	var slide: Node2D = place.get_node(slide_name)
	var slid: Array = [0]
	slide.started.connect(func(): slid[0] += 1)
	await _walk_to(top)
	_check(_player.global_position.y < top_y, "%s: 언덕 위로 오른다(y %d)" % [what, _player.global_position.y])
	await _walk_to(slide.end_x() + 200.0)
	await _wait_until(func(): return _player.controls_enabled, 6.0)
	_check(slid[0] == 1 and absf(_player.global_position.y - 810.0) < 6.0, "%s: 비탈을 미끄러져 평지에 내려온다" % what)


func _flow_house() -> void:
	# 집: 잠긴 서랍(덜컹) → 액자 뒤 열쇠 → 서랍에서 지도. 지도 없이는 대문에서 막힌다.
	var house: Node = _main.current_place()
	var gate: Node2D = house.get_node("Gate_1-6")
	await _walk_to(gate.global_position.x + 200.0)
	_check(_player.global_position.x < gate.global_position.x, "집: 지도 없이는 대문(Gate_1-6)에서 막힌다")
	var drawer: Node = house.get_node("Look_1-5_Drawer")
	var rattled := [false]
	drawer.locked.connect(func(): rattled[0] = true)
	await _walk_to(drawer.global_position.x)
	await _press(&"interact")
	await _wait(0.3)
	_check(rattled[0] and not _state.has_flag(&"has_map"), "집: 열쇠 없이 서랍을 열면 덜컹(잠김)")
	await _walk_to(house.get_node("Look_1-4_Frame").global_position.x)
	await _press(&"interact")
	await _walk_to(drawer.global_position.x)
	await _press(&"interact")
	# 1-5: 서랍을 열면 지도 컷신(#135) 위로 대사가 뜬다. 대사를 넘기고 컷신이 걷힐 때까지 기다린다.
	for i in 40:
		await _wait(0.5)
		if _main.dialogue_box().visible:
			await _press(&"interact")
		elif _player.controls_enabled:
			break
	_check(_state.has_flag(&"has_map"), "집: 서랍에서 지도를 얻는다")
	var hint: Label = _main.get_node("Overlay/MapHint")
	_check(hint.visible, "집: 지도를 얻으면 [M] 지도 안내가 뜬다")
	await _walk_to(gate.global_position.x + 200.0)
	_check(_player.global_position.x > gate.global_position.x and _player.global_position.y < 600.0,
			"집: 지도를 얻으면 꽃 계단밭을 올라 언덕 위 대문을 지나간다")


func _flow_field() -> void:
	# 들판: 2-3 날아간 지도(#111). 지나가면 바람 → 지도가 억새 속으로 사라진다 → 방패연을 줍고 띄운다 →
	# 높이 올린 연에서 지도가 보인다 → 줍는다. 그 전에는 Gate_2-3.
	var field: Node = await _go("field")
	var chase: Node2D = field.get_node("MapChase_2-3")
	var field_gate: Node2D = field.get_node("Gate_2-3")
	var kite_item: Node2D = field.get_node("Keepsake_2-3_Kite")
	var kite_game: Node2D = field.get_node("KiteFly_2-3")
	await _slide_hill(field, "Slide_2-2", 2803.0, 575.0, "들판")
	await _walk_to(chase.global_position.x + 60.0)
	await _wait(0.5)
	_check(chase.state == 1 and _main.dialogue_box().visible, "들판: 지나가면 바람에 지도가 날아가고 대사가 뜬다")
	await _close_dialogue()
	await _wait(3.0)
	_check(chase.buried and not _state.has_flag(&"map_caught"), "들판: 지도가 억새 속으로 사라진다")
	await _walk_to(chase.stop_position(0).x)
	await _press(&"interact")
	_check(not _state.has_flag(&"map_caught"), "들판: 연을 띄우기 전에는 지도를 못 줍는다")
	await _walk_to(field_gate.global_position.x + 200.0)
	_check(_player.global_position.x < field_gate.global_position.x, "들판: 줍기 전에는 Gate_2-3에서 막힌다")
	await _walk_to(kite_item.global_position.x)
	await _press(&"interact")
	_check(await _wait_flag(&"item_kite", 2.0), "들판: 방패연을 줍는다(item_kite)")
	kite_game.echo_gap = 0.25
	var autoplay_script: Script = load("res://scripts/game/minigame.gd")
	autoplay_script.autoplay = true
	await _wait_until(func(): return _player.controls_enabled, 4.0)
	await _wait(0.3)
	await _press(&"interact")
	_check(await _wait_until(func(): return kite_game.running, 4.0), "들판: 연을 주우고 [E] 연 띄우기로 그 자리에서 띄운다")
	_check(not _player.controls_enabled, "들판: 연을 날리는 동안 하윤은 걷지 않는다")
	_check(await _wait_flag(&"kite_flown", 20.0), "들판: 휘파람 세 음을 연으로 따라 하면 연이 높이 오른다(kite_flown)")
	_check(not chase.buried, "들판: 연이 오르면 지도가 다시 보인다")
	_check(await _wait_until(func(): return _player.controls_enabled, 8.0), "들판: 연을 거두면 다시 걷는다")
	autoplay_script.autoplay = false
	await _walk_to(chase.stop_position(0).x)
	await _press(&"interact")
	_check(await _wait_flag(&"map_caught", 2.0), "들판: 보인 지도를 E로 줍는다(map_caught)")
	await _walk_to(field_gate.global_position.x + 200.0)
	_check(_player.global_position.x > field_gate.global_position.x, "들판: 지도를 주우면 지나간다")
	# 들판: 2-4 경운기. 다가오면 비켜서서 인사하고, 지나간 뒤에 다시 걷는다.
	var tractor: Node2D = field.get_node("Tractor_2-4")
	await _walk_to(tractor.global_position.x)
	await _wait(1.0)
	_check(tractor.running and not _player.controls_enabled, "들판: 경운기가 다가오면 하윤이 멈춘다")
	for i in 40:
		await _wait(0.5)
		if _main.dialogue_box().visible:
			break
	_check(_main.dialogue_box().visible, "들판: 경운기가 가까이 오면 인사한다")
	await _close_dialogue()
	_check(await _wait_flag(&"tractor_passed", 15.0), "들판: 경운기가 지나가면 끝난다(tractor_passed)")
	await _wait(0.3)
	_check(_player.controls_enabled, "들판: 경운기가 지나간 뒤 다시 걷는다")


func _flow_station() -> void:
	# 간이역: 만남(3-4)
	var station: Node = await _go("station")
	var meeting: Node2D = station.get_node("DogMeeting_3-4")
	_check(not _dog.visible, "간이역: 3-3 벤치에 앉기 전에는 하늘이가 보이지 않는다")
	var bench: Node2D = station.get_node("Sit_3-3")
	await _walk_to(bench.global_position.x - 250.0)
	Input.action_press(&"move_right")  # 벤치 쪽으로 몇 걸음
	await _wait(1.0)
	Input.action_release(&"move_right")
	_check(bench.sitting and not _player.controls_enabled, "간이역: 3-3 벤치에 닿으면 저절로 앉는다")
	_check(await _wait_flag(&"station_sat", 9.0), "간이역: 6초 앉아 있다가 일어난다(station_sat)")
	await _wait(0.5)
	_check(_player.controls_enabled and _dog.visible, "간이역: 일어나면 하늘이가 나타난다")
	_check(is_equal_approx(_dog.global_position.x, meeting.global_position.x), "간이역: 하늘이가 3-4 자리에 앉아 있다")
	for k in 6:
		await _walk_to(_dog.global_position.x - 300.0)
		await _wait(1.5)
		if station.get_node_or_null("DogMeeting_3-4/Crouch") != null:
			break
	_check(station.get_node_or_null("DogMeeting_3-4/Crouch") != null, "간이역: 두 번 물러난 뒤 쪼그려 앉기가 뜬다")
	await _press(&"interact")
	for i in 8:  # 다가오기 + 대사 넘기기
		await _wait(0.7)
		await _press(&"interact")
	_check(await _wait_flag(&"dog_joined", 3.0), "간이역: 하늘이가 합류한다")

	# 간이역: 열쇠 가져와(3-5) → 대합실 문(3-6)
	await _walk_to(station.get_node("AskSpot_3-5").global_position.x)
	await _wait(2.5)
	await _press(&"ask_dog")
	_check(await _wait_flag(&"station_key", 20.0), "간이역: 하늘이가 벤치 밑 열쇠를 물어 온다(station_key)")
	var box: Node = _main.dialogue_box()
	var thanked := false
	for i in 60:  # 돌아올 때까지
		await _wait(0.25)
		if box.visible:
			thanked = true
			break
	_check(thanked, "간이역: 하늘이가 돌아오면 \"하윤: 고마워.\"")
	await _close_dialogue()
	# 3-6 앞(#167): 철 계단 → 기관차 위 육교 → 짐 미끄럼틀
	var chute: Node2D = station.get_node("Slide_3-6")
	var slid: Array = [0]
	chute.started.connect(func(): slid[0] += 1)
	await _walk_to(5700.0)
	_check(_player.global_position.y < 500.0, "간이역: 철 계단으로 육교에 올라선다(y %d)" % _player.global_position.y)
	await _walk_to(chute.end_x() + 300.0)
	await _wait_until(func(): return _player.controls_enabled, 6.0)
	_check(slid[0] == 1 and absf(_player.global_position.y - 810.0) < 6.0, "간이역: 짐 미끄럼틀로 뒤 승강장에 내려온다")
	var door_gate: Node2D = station.get_node("Gate_3-6")
	await _walk_to(door_gate.global_position.x + 200.0)
	_check(_player.global_position.x < door_gate.global_position.x, "간이역: 문을 열기 전에는 대합실 문에서 막힌다")
	await _walk_to(station.get_node("Look_3-6_Door").global_position.x)
	await _wait(0.4)
	await _press(&"interact")
	_check(await _wait_flag(&"station_door_open", 2.0), "간이역: 열쇠로 대합실 문을 연다")
	await _walk_to(door_gate.global_position.x + 200.0)
	_check(_player.global_position.x > door_gate.global_position.x, "간이역: 문을 열면 대합실로 지나간다")


func _flow_forest() -> void:
	# 숲 4-2: 빛 갈림길 두 번. 첫째는 냄새 → 틀린 빛(이끼 바위 앞으로) → 맞는 빛(다음으로).
	# 둘째(#111)는 버들피리를 줍고 메아리를 따라 불어야 맞는 빛이 다음으로 이어진다.
	var forest: Node = await _go("forest")
	var ask: Node2D = forest.get_node("AskSpot_4-2_1")
	var fork_gate: Node2D = forest.get_node("Gate_4-2_1")
	await _slide_hill(forest, "Slide_4-1", 1000.0, 625.0, "숲 입구")
	await _walk_to(fork_gate.global_position.x + 200.0)
	_check(_player.global_position.x < fork_gate.global_position.x, "숲: 갈림길 1은 걸어서는 못 지나간다")
	await _walk_to(ask.global_position.x)
	await _wait(1.0)
	await _press(&"ask_dog")
	_check(await _wait_flag(ask.grants_flag, 20.0), "숲: 갈림길 1에서 냄새 → 맞는 빛 쪽으로 짖는다")
	await _wait(6.0)
	var right_x: float = ask.global_position.x + ask.target_offset.x
	var wrong: Node2D = null
	var right: Node2D = null
	for i in 3:
		var light: Node2D = forest.get_node("Look_4-2_Light1%d" % (i + 1))
		if is_equal_approx(light.global_position.x, right_x):
			right = light
		elif wrong == null:
			wrong = light
	await _walk_to(wrong.global_position.x)
	await _press(&"interact")
	await _wait(2.0)
	_check(absf(_player.global_position.x - wrong.to_x) < 5.0 and _player.global_position.x < ask.global_position.x,
			"숲: 갈림길 1 틀린 빛을 따라가면 이끼 바위 앞으로 돌아온다")
	await _walk_to(right.global_position.x)
	await _press(&"interact")
	await _wait(2.0)
	_check(_player.global_position.x > fork_gate.global_position.x, "숲: 갈림길 1 맞는 빛을 따라가면 지나간다")

	var flute_item: Node2D = forest.get_node("Keepsake_4-2_Flute")
	var flute_game: Node2D = forest.get_node("FluteEcho_4-2")
	var gate2: Node2D = forest.get_node("Gate_4-2_2")
	var right2: Node2D = forest.get_node("Look_4-2_Light23")
	await _walk_to(right2.global_position.x)
	await _press(&"interact")
	await _wait(2.0)
	_check(_player.global_position.x < gate2.global_position.x and not flute_game.running,
			"숲: 피리 없이는 맞는 빛도 이끼 바위 앞으로 돌아온다")
	await _walk_to(flute_item.global_position.x)
	await _press(&"interact")
	_check(await _wait_flag(&"item_willow_flute", 2.0), "숲: 버들피리를 줍는다(item_willow_flute)")
	flute_game.echo_gap = 0.25
	var auto: Script = load("res://scripts/game/minigame.gd")
	auto.autoplay = true
	await _walk_to(flute_game.global_position.x)
	await _press(&"interact")
	_check(await _wait_until(func(): return flute_game.running or flute_game.done, 3.0), "숲: [E] 피리 불기로 메아리가 들린다")
	_check(await _wait_flag(&"flute_echo_done", 15.0), "숲: 메아리를 따라 불면 flute_echo_done")
	auto.autoplay = false
	_check(await _wait_until(func(): return _player.controls_enabled, 6.0), "숲: 따라 불고 나면 다시 걷는다")
	await _walk_to(right2.global_position.x)
	await _press(&"interact")
	await _wait(2.0)
	_check(_player.global_position.x > gate2.global_position.x, "숲: 따라 분 뒤에는 맞는 빛을 따라가면 지나간다")
	await _slide_hill(forest, "Slide_4-4", 7760.0, 603.0, "숲 끝 돌다리")


func _flow_riverside() -> void:
	await _flow_water("riverside")


func _flow_bridge() -> void:
	await _flow_water("bridge")


## 강가 5-1~5-3(#167): 풀 비탈 미끄럼 → 하늘이가 밧줄을 붙들면 물레방아 승강대 → 데크 → 물길 미끄럼틀
func _flow_mill(place: Node, spot: Node) -> void:
	var grass: Node2D = place.get_node("Slide_5-1")
	var chute: Node2D = place.get_node("Slide_5-3")
	var lift: Node2D = place.get_node("Lift_5-3")
	var slid: Array = [0]
	grass.started.connect(func(): slid[0] += 1)
	chute.started.connect(func(): slid[0] += 1)
	await _walk_to(grass.global_position.x - 40.0)
	await _walk_to(grass.end_x() + 500.0)
	await _wait_until(func(): return _player.controls_enabled, 6.0)
	_check(slid[0] == 1 and not _player.sliding and _player.global_position.x > grass.end_x(), "강가: 풀 비탈에서 미끄러져 내려와 일어난다")
	await _walk_to(lift.global_position.x)
	await _wait(1.5)
	_check(not lift.moving and not lift.up, "강가: 하늘이가 밧줄을 붙들기 전에는 승강대가 움직이지 않는다")
	await _walk_to(lift.global_position.x + 400.0)
	_check(_player.global_position.x < lift.global_position.x + 125.0, "강가: 승강대 오른쪽은 방앗간 돌벽이라 걸어서 못 지나간다")
	await _walk_to(spot.global_position.x)
	await _wait(3.0)
	await _press(&"ask_dog")
	_check(await _wait_flag(spot.grants_flag, 20.0), "강가: 하늘이가 밧줄을 붙든다(%s)" % spot.grants_flag)
	await _walk_to(lift.global_position.x)
	_check(await _wait_flag(lift.done_flag, 12.0), "강가: 물레방아가 돌고 승강대가 올라간다(%s)" % lift.done_flag)
	_check(absf(_player.global_position.y - (lift.global_position.y - lift.rise)) < 6.0, "강가: 하윤이 방앗간 데크 높이에 섰다")
	await _wait_until(func(): return _player.controls_enabled, 4.0)
	await _walk_to(4600.0)
	await _wait_until(func(): return absf(_dog.global_position.y - place.ground_y(_dog.global_position.x)) < 6.0 and _dog.global_position.x > 4060.0, 12.0)
	_check(_dog.global_position.x > 4060.0 and _dog.global_position.y < 500.0, "강가: 하늘이가 궤짝을 딛고 데크로 뛰어 따라온다")
	await _walk_to(chute.end_x() + 400.0)
	await _wait_until(func(): return _player.controls_enabled, 6.0)
	_check(slid[0] == 2 and _player.global_position.x > chute.end_x() and absf(_player.global_position.y - 810.0) < 6.0, "강가: 물길을 타고 조약돌 물가로 내려온다")
	await _wait_until(func(): return absf(_dog.global_position.x - _player.global_position.x) < 250.0, 10.0)
	_check(absf(_dog.global_position.x - _player.global_position.x) < 250.0, "강가: 하늘이도 물길을 타고 내려와 곁에 선다")


## 강가 5-4: 조약돌 부탁(#148, 선택) → 동그라미 4 → 기억 장면 4 → 물수제비 미니게임
func _flow_shallows(place: Node) -> void:
	var pebble: Node2D = place.get_node("AskSpot_5-4_Pebble")
	var shallows: Node2D = place.get_node("Look_5-4_Shallows")
	var memory: Node = place.get_node("Memory_5-4")
	await _walk_to(pebble.global_position.x)
	await _wait(3.0)
	await _press(&"ask_dog")
	_check(await _wait_flag(&"item_flat_stone", 20.0), "강가: 하늘이에게 가져와 → 물가에서 납작한 조약돌을 물어 온다(item_flat_stone)")
	await _wait_until(func(): return _player.controls_enabled, 8.0)
	await _wait(1.0)
	await _walk_to(shallows.global_position.x)
	await _press(&"interact")
	await _wait(2.5)
	await _press(&"open_map")  # 지도 접기
	await _wait(1.0)
	_check(memory.playing and not _main.dialogue_box().visible, "강가: 동그라미 4를 접으면 기억 장면 4가 겹쳐 뜬다")
	await memory.ended
	var skip: Node = place.get_node("Skip_5-4")
	await _wait(0.3)
	_check(skip.playing and skip.running and not _main.dialogue_box().visible,
			"강가: 기억 장면 뒤 조약돌로 물수제비(휘파람 따라 하기)를 한다")
	skip.echo_gap = 0.25
	var auto_skip: Script = load("res://scripts/game/minigame.gd")
	auto_skip.autoplay = true
	await skip.finished
	auto_skip.autoplay = false
	await _wait(0.8)
	_check(skip.best >= 5 and _state.has_flag(&"skip_five") and not _main.dialogue_box().visible,
			"강가: 강가 소절을 다 따라 하면 skip_five, \"다섯 번은 어렵다\" 글은 안 나온다")
	_check(_player.controls_enabled, "강가: 물수제비가 끝나면 다시 걷는다")


## 강가·철교의 부탁 자리
func _flow_water(pid: String) -> void:
	var place: Node = await _go(pid)
	for spot in place.get_children():
		if not String(spot.name).begins_with("AskSpot_") or spot.optional:
			continue  # 5-4 조약돌(선택)은 아래 강가 순서에서 본다
		if pid == "bridge":  # 호루라기를 주우면 냄새 부탁 자리는 닫힌다(#147). 주운 뒤에 본다(아래)
			_check(not spot.used, "철교: 호루라기를 줍기 전에는 냄새 부탁(AskSpot_6-3)이 열려 있다")
			continue
		if pid == "riverside":
			await _flow_mill(place, spot)
			await _flow_shallows(place)
			continue
		await _walk_to(spot.global_position.x)
		await _wait(3.0)
		await _press(&"ask_dog")
		_check(await _wait_flag(spot.grants_flag, 20.0), "%s: %s 부탁이 된다(%s)" % [pid, spot.name, spot.grants_flag])
		if spot.action == 2:  # 기다려: 하윤이 건너가면 따라온다
			await _walk_to(spot.global_position.x + spot.target_offset.x + spot.release_offset + 300.0)
			await _wait(3.0)
			_check(absf(_dog.global_position.x - _player.global_position.x) < 250.0, "%s: 건너간 뒤 하늘이가 따라온다" % pid)
		await _wait(6.0)
	if pid == "bridge":
		var basket: Node2D = place.get_node("Look_6-3_Basket")
		var edge: Node2D = place.get_node("Gate_6-2")
		var whistle_item: Node2D = place.get_node("Keepsake_6-2_Whistle")
		var game: Node = place.get_node("BridgeWhistle_6-3")
		await _walk_to(whistle_item.global_position.x)
		await _press(&"interact")
		_check(await _wait_flag(&"item_whistle", 3.0), "철교: 끊긴 끝 앞에서 호루라기를 줍는다(item_whistle)")
		_check(place.get_node("AskSpot_6-3").used, "철교: 호루라기를 주우면 냄새 부탁(AskSpot_6-3)은 닫힌다")
		await _wait_until(func(): return _player.controls_enabled, 4.0)
		game.echo_gap = 0.25
		var auto_whistle: Script = load("res://scripts/game/minigame.gd")
		auto_whistle.autoplay = true
		await _walk_to(edge.global_position.x + 200.0)
		_check(_player.global_position.x < edge.global_position.x, "철교: 끊긴 끝(Gate_6-2)에서 막힌다")
		await _press(&"interact")
		_check(await _wait_until(func(): return game.running or game.done, 3.0), "철교: 끊긴 끝에서 [E] 호루라기 불기")
		_check(await _wait_flag(&"bridge_bank_path", 25.0), "철교: 휘파람 다섯 음을 호루라기로 따라 하면 하늘이가 디딤돌을 건넌다(bridge_bank_path)")
		auto_whistle.autoplay = false
		_check(await _wait_until(func(): return _player.controls_enabled, 8.0), "철교: 다 건너면 다시 걷는다")
		_check(absf(_dog.global_position.x - game.bank_x) < 10.0 and absf(_dog.global_position.y - 810.0) < 4.0 and not _dog.get("hopping"),
				"철교: 하늘이가 강둑에 올라 기다린다 (%.0f, %.0f)" % [_dog.global_position.x, _dog.global_position.y])
		_check(await _wait_until(func(): return basket.at_near, 5.0), "철교: 하늘이가 줄을 당기면 바구니가 온다(#167)")
		await _walk_to(basket.global_position.x)
		await _press(&"interact")
		await _wait(3.0)
		_check(basket.riding and _player.carried and _player.global_position.x > edge.global_position.x, "철교: 바구니를 타고 강 위를 건넌다")
		_check(await _wait_until(func(): return not basket.riding, 8.0) and _player.controls_enabled
				and absf(_player.global_position.x - basket.global_position.x - basket.land_x) < 5.0,
				"철교: 바구니가 강둑에 내려 준다 (%.0f)" % _player.global_position.x)
		Input.action_press(&"move_left")
		await _wait(1.5)
		Input.action_release(&"move_left")
		_check(_player.global_position.x > 4212.0, "철교: 강둑에서 강 위로 되돌아가지 못한다")
		var hill: Node2D = place.get_node("Slide_6-3")
		await _walk_to(5900.0)
		_check(_player.global_position.y < 570.0, "철교: 언덕 위 등대까지 오른다(y %d)" % _player.global_position.y)
		await _walk_to(hill.end_x() + 200.0)
		await _wait_until(func(): return _player.controls_enabled, 6.0)
		_check(absf(_player.global_position.y - 810.0) < 6.0
				and await _wait_until(func(): return absf(_dog.global_position.x - _player.global_position.x) < 900.0, 2.0),
				"철교: 언덕을 미끄러져 내려오고 하늘이가 따라온다")


func _flow_ferry() -> void:
	# 나루터 엔딩(7-2 ~ 7-5, 지금은 사진 뒤 바로 제목)
	var ferry: Node = await _go("ferry")
	var ending: Node = ferry.get_node("Ending_7-3")
	_check(not _main.music_playing(), "나루터: 들어서면 음악 없이 물소리뿐이다(7-1, #168)")
	var grandpa: Node2D = ferry.get_node("Grandpa_7-3")
	var end_gate: Node2D = ferry.get_node("Gate_7-3")
	_check(not grandpa.visible, "나루터: 다섯째 동그라미 전에는 할아버지가 안 보인다")
	await _walk_to(end_gate.global_position.x + 200.0)
	_check(_player.global_position.x < end_gate.global_position.x, "나루터: 다섯째 동그라미 전에는 할아버지 쪽으로 못 간다")
	await _walk_to(ferry.get_node("Look_7-2_Map").global_position.x)
	await _press(&"interact")
	await _wait(2.5)
	await _press(&"open_map")  # 지도 접기
	await _wait(1.0)
	_check(_state.has_flag(&"map_circle_5") and not grandpa.visible, "나루터: 다섯째 동그라미만으로는 아직 할아버지가 안 보인다(#147)")
	var call: Node = ferry.get_node("FerryCall_7-3")
	call.echo_gap = 0.25
	await _walk_to(call.global_position.x)
	var auto_call: Script = load("res://scripts/game/minigame.gd")
	auto_call.autoplay = true
	await _press(&"interact")
	_check(await _wait_until(func(): return call.running or call.done, 3.0), "나루터: 강가에서 [E] 호루라기 불기")
	_check(await _wait_flag(&"grandpa_called", 20.0), "나루터: 철교 소절을 불면 할아버지가 휘파람으로 대답한다(grandpa_called)")
	auto_call.autoplay = false
	await _wait(2.5)
	_check(grandpa.visible and grandpa.modulate.a > 0.9, "나루터: 대답한 할아버지가 나룻배 옆에 나타난다")
	await _wait_until(func(): return _player.controls_enabled, 6.0)
	await _walk_to(end_gate.global_position.x + 150.0)
	await _wait(0.5)
	_check(ending.started and not _player.controls_enabled, "나루터: 할아버지에게 다가가면 엔딩이 시작되고 조작이 멈춘다")
	var greeted := false
	for i in 40:
		await _wait(0.25)
		if _main.dialogue_box().visible:
			greeted = true
			break
	_check(greeted and absf(_dog.global_position.x - (grandpa.global_position.x - 80.0)) < 10.0,
			"나루터: 하늘이가 먼저 할아버지에게 가고 \"왔니.\"")
	await _close_dialogue()
	var cut_seen := false
	for i in 80:  # 컷신이 끝나고 대사가 나올 때까지
		await _wait(0.25)
		for c in ending.get_children():
			if c is CanvasLayer and c.get_child_count() > 0:
				cut_seen = true
		if _main.dialogue_box().visible:
			break
	_check(cut_seen, "나루터: 팔찌 컷신이 나온다")
	await _close_dialogue()
	_check(await _wait_flag(&"ending_photo", 15.0), "나루터: 마지막 사진(셔터)")
	# 7-6 강 위: 배가 저절로 흘러간다(검사는 4배 빠르게)
	for i in 40:
		await _wait(0.25)
		if _state.current_place == &"crossing":
			break
	_check(_state.current_place == &"crossing", "강 위: 사진 뒤 셋이 배를 타고 강 위 구간으로")
	await _wait(0.5)
	var ride: Node = _main.current_place().get_node("BoatRide_7-6")
	ride.return_to_title = false
	_check(not _player.controls_enabled and _main.music_playing(), "강 위: 조작 없이 휘파람 선율이 흐른다")
	_check(ride.get_node_or_null("Boat/Reflections") != null and ride.get_node("Boat/Reflections").get_child_count() >= 3,
			"강 위: 물에 비친 셋(하윤·할아버지·하늘이)과 배")
	var back := ride.get_node_or_null("Boat/Back") as Node2D
	var front := ride.get_node_or_null("Boat/Front") as Node2D
	_check(back != null and front != null and back.z_index < _player.z_index and front.z_index > _player.z_index,
			"강 위: 셋이 배 뒤판과 앞 뱃전 사이(배 안)에 앉는다")
	# 물에 비친 모습은 멈춘 그림이 아니라 진짜 모습을 따라간다
	var rig := _player.get_node("Visual") as Node2D
	var gap := INF
	for holder in ride.get_node("Boat/Reflections").get_children():
		var copy := holder.get_node_or_null("Visual") as Node2D
		if copy and is_equal_approx(holder.position.x, ride.SEAT_PLAYER):
			gap = _pose_gap(rig, copy)
	_check(gap < 8.0, "강 위: 물에 비친 하윤이 진짜 하윤을 따라 움직인다 (가장 많이 어긋난 조각 %.1f px)" % gap)
	var x0 := _player.global_position.x
	Engine.time_scale = 4.0
	var done := await _wait_flag(&"ending_seen", 120.0)  # 게임 시간(배 70초 + 컷신 2 + 제목)
	Engine.time_scale = 1.0
	_check(_player.global_position.x > x0 + 4000.0, "강 위: 배가 오른쪽으로 흘러갔다 (%.0f px)" % (_player.global_position.x - x0))
	_check(ride.ghosts_shown == 5, "강 위: 지나온 장소 다섯이 차례로 비쳤다 (%d)" % ride.ghosts_shown)
	_check(ride.touched, "강 위: 하윤이 물을 한 번 만진다")
	_check(done, "강 위: 컷신 2(빛 속으로) 뒤 하얀 화면에 제목으로 끝난다")
	_check(ride.portraits_revealed, "강 위: 제목 뒤 영정사진 두 개가 비치고 하윤 사진이 또렷해진다(7-8)")


## 두 모습에서 가장 많이 어긋난 조각의 거리(px). 조각 수가 다르면 INF.
func _pose_gap(a: Node, b: Node) -> float:
	if a.get_child_count() != b.get_child_count():
		return INF
	var gap := 0.0
	if a is Node2D and b is Node2D:
		gap = maxf((a as Node2D).position.distance_to((b as Node2D).position), absf(angle_difference((a as Node2D).rotation, (b as Node2D).rotation)) * 100.0)
	for i in a.get_child_count():
		gap = maxf(gap, _pose_gap(a.get_child(i), b.get_child(i)))
	return gap


func _finish() -> void:
	if _failures == 0:
		print("부품 흐름 검사 통과")
	else:
		print("부품 흐름 검사 실패 %d건" % _failures)
	quit(1 if _failures > 0 else 0)
