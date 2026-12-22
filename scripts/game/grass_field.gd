class_name GrassField
extends Node2D
## 바람에 흔들리는 풀(#142). 장면표 2 "하윤이 지나가면 들풀이 갈라진다".
## 억새: 잎을 한 장씩 MultiMesh로 그리고 shaders/grass.gdshader가 흔든다. 잎은 포기(다발)로 모아 부채꼴로 벌어지고
## 끝이 활처럼 휘어 늘어진다(droop). 잎보다 높이 솟은 줄기 끝에 은빛 털 이삭(plume)이 바람 쪽으로 흩날린다.
## 하윤이 지나가면 가까운 풀이 하윤에게서 비켜 눕고, 지나간 뒤에는 출렁이며 돌아온다(구멍이 뚫리지 않게 휘기만).
## 뒤 겹(back_z, 하윤 뒤)과 앞 겹(front_z, 하윤 앞, 어둡고 성긴 실루엣) 두 겹이라 키 큰 풀숲에서는 하윤이 파묻힌다.
## 2-3 날아간 지도(MapChase)가 날아갈 때 풀이 크게 눕는다.
## 장소 씬에 B가 놓는다(Grass_<장면>_<이름>). 원점은 풀숲 왼쪽 끝 땅 위(y = 810). 담당: B(연출, 바람 셰이더).

## 풀숲 길이(px, 원점에서 오른쪽으로).
@export var length: float = 2000.0
## 100px에 풀잎 몇 장(이삭 줄기는 따로 stalk_ratio만큼 더).
@export var density: float = 60.0
## 앞 겹 비율(0 = 모두 하윤 뒤).
@export_range(0.0, 1.0) var front_ratio: float = 0.0
@export var back_z: int = -4
@export var front_z: int = 3
## 뿌리 높이(원점 기준 y, 아래가 +). 뒤 겹과 앞 겹 따로.
@export var back_root: Vector2 = Vector2(-22.0, -14.0)
@export var front_root: Vector2 = Vector2(22.0, 60.0)
## 풀잎 키·폭(px).
@export var height: Vector2 = Vector2(30.0, 80.0)
@export var blade_width: Vector2 = Vector2(4.0, 7.0)
## 한 포기의 풀잎 수.
@export var clump: Vector2i = Vector2i(5, 11)
## 잎 수에 대한 이삭 비율.
@export var stalk_ratio: float = 0.1
## 잎이 휘어 늘어지는 정도(0 = 곧음).
@export var droop: Vector2 = Vector2(0.15, 0.6)
## 이삭 색(은빛 ~ 연한 금빛).
@export var plume_colors: PackedColorArray = PackedColorArray([
	Color(0.93, 0.87, 0.78), Color(0.88, 0.8, 0.68), Color(0.97, 0.92, 0.84), Color(0.84, 0.74, 0.6)])
## 양 끝에서 키를 줄이는 구간(px). 풀숲이 갑자기 끝나 보이지 않게.
@export var taper: float = 300.0
## 풀잎 색(뿌리는 어둡고 끝은 밝게 칠한다). 하나씩 골라 조금씩 흔든다. 배경 가까운 밭(near)의 들풀 색과 같은 계열.
@export var colors: PackedColorArray = PackedColorArray([
	Color(0.85, 0.6, 0.27), Color(0.92, 0.68, 0.33), Color(0.7, 0.57, 0.26), Color(0.97, 0.78, 0.44)])
## 앞 겹 색에 곱한다(가까워서 어두운 실루엣. 배경의 흐린 앞 층 들풀과 같게).
@export var front_tint: Color = Color(0.66, 0.52, 0.42)
## 앞 겹 밀도에 곱한다(성기게 — 사이로 하윤이 보이게).
@export var front_sparse: float = 0.85
## 앞 겹을 비우는 자리(전역 x)와 반폭. 땅에 놓인 물건(연)이 가려지지 않게.
@export var clear_spots: PackedFloat32Array = PackedFloat32Array()
@export var clear_half: float = 90.0
## 풀이 낮고 성긴 구간(전역 x 처음, 끝). 언덕 위처럼 길과 발이 드러나야 하는 곳(#167). 양 끝 low_soft px에 걸쳐 변한다.
@export var low_range: Vector2 = Vector2.ZERO
@export var low_soft: float = 260.0
@export_range(0.05, 1.0) var low_height: float = 0.3
@export_range(0.0, 1.0) var low_density: float = 0.3
@export var sway_px: float = 9.0
@export var push_radius: float = 120.0
@export var push_px: float = 40.0
## 앞 겹이 헤쳐지는 정도(push_px에 곱한다). 작게 두면 하윤 발과 길이 드러나지 않는다.
@export var front_push: float = 0.3
@export var seed_text: String = "grass"
## 앞 겹 아래에 까는 풀빛 띠(원점 기준 y 위·아래, 위쪽은 흐리게). 풀잎 사이로 길이 비치지 않게(#142).
## (0, 0)이면 깔지 않는다.
@export var cover_band: Vector2 = Vector2.ZERO
@export var cover_color: Color = Color(0.71, 0.49, 0.22)

var back: MultiMeshInstance2D
var front: MultiMeshInstance2D
var back_stalks: MultiMeshInstance2D
var front_stalks: MultiMeshInstance2D
var gust: float = 0.0
var _mat: ShaderMaterial
var _mat_front: ShaderMaterial
var _gust_tween: Tween
var _player_vel: float = 0.0
var _last_player_x: float = NAN


## 땅 높이가 달라지는 장소(#167)에서 풀이 땅을 따라 오르내린다: x(노드 기준)에서 땅이 원점보다 얼마나 아래인지(px).
func ground_offset(x: float) -> float:
	var place := get_parent()
	if place == null or not place.has_method("ground_y"):
		return 0.0
	return place.ground_y(global_position.x + x) - global_position.y


## 0 = 보통 풀, 1 = 낮은 풀 구간 안(전역 x).
func lowness(gx: float) -> float:
	if low_range.y <= low_range.x:
		return 0.0
	return smoothstep(low_range.x, low_range.x + low_soft, gx) * (1.0 - smoothstep(low_range.y - low_soft, low_range.y, gx))


func _ready() -> void:
	add_to_group("grass_field")
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/grass.gdshader")
	_mat.set_shader_parameter("sway_px", sway_px)
	_mat.set_shader_parameter("push_radius", push_radius)
	_mat.set_shader_parameter("push_px", push_px)
	_mat_front = _mat.duplicate()
	_mat_front.set_shader_parameter("push_px", push_px * front_push)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(seed_text)
	var total := int(length / 100.0 * density)
	var n_front := int(total * front_ratio)
	var n_back := total - n_front
	back = _build("Back", _blade_mesh(), n_back, back_z, back_root, Color.WHITE, rng, false, 1.0)
	front = _build("Front", _blade_mesh(), n_front, front_z, front_root, front_tint, rng, true, 1.0)
	back_stalks = _build("BackStalks", _plume_mesh(), int(n_back * stalk_ratio), back_z, back_root, Color.WHITE, rng, false, 1.3)
	front_stalks = _build("FrontStalks", _plume_mesh(), int(n_front * stalk_ratio), front_z, front_root, front_tint, rng, true, 1.3)
	if cover_band != Vector2.ZERO:
		_build_cover()
	_connect_wind.call_deferred()


## 2-3 날아간 지도: 지도가 날아갈 때 풀이 크게 눕는다.
func _connect_wind() -> void:
	for mc in get_tree().get_nodes_in_group("map_chase"):
		if mc.has_signal("blown_away") and not mc.blown_away.is_connected(blow):
			mc.blown_away.connect(blow)


## count장을 포기로 모아 심는다. 포기 가운데가 키가 크고, 바깥 잎일수록 부채꼴로 벌어진다.
func _build(node_name: String, mesh: Mesh, count: int, z: int, root: Vector2, tint: Color,
		rng: RandomNumberGenerator, is_front: bool, tall: float) -> MultiMeshInstance2D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_2D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = mesh
	var want := count
	if is_front:
		want = int(count * front_sparse)
	var blades: Array = []  # [x, y, h, wd, lean]
	var guard := 0
	while blades.size() < want and guard < want * 4:
		guard += 1
		var cx := rng.randf() * length
		if is_front and _cleared(global_position.x + cx):
			continue
		var low := lowness(global_position.x + cx)
		if low > 0.0 and rng.randf() < low * (1.0 - low_density):
			want -= int((clump.x + clump.y) * 0.5)  # 솎은 만큼 다른 곳이 빽빽해지지 않게
			continue
		var edge := clampf(minf(cx, length - cx) / maxf(taper, 1.0), 0.0, 1.0)
		var tallest := rng.randf_range(height.x, height.y) * lerpf(0.35, 1.0, edge) * tall * lerpf(1.0, low_height, low)
		var cy := rng.randf_range(root.x, root.y)
		if is_front:  # 앞 겹은 뿌리가 아래(화면 앞)에 있을수록 길게 — 끝이 하윤 허리께에 고르게 모이도록
			tallest += (cy - root.x) * lerpf(1.0, low_height, low)
		var n := rng.randi_range(clump.x, clump.y)
		for k in n:
			if blades.size() >= want:
				break
			var u := rng.randf_range(-1.0, 1.0)  # -1 왼쪽 바깥 잎 … 1 오른쪽 바깥 잎
			var x := cx + u * 12.0 + rng.randf_range(-3.0, 3.0)
			if is_front and _cleared(global_position.x + x):
				continue
			var h := tallest * lerpf(1.0, 0.55, absf(u)) * rng.randf_range(0.85, 1.05)
			var is_plume := node_name.ends_with("Stalks")
			var lean := u * h * (rng.randf_range(0.05, 0.15) if is_plume else rng.randf_range(0.2, 0.4))  # 부채꼴로 벌어진다
			var wd := rng.randf_range(blade_width.x, blade_width.y) * (1.6 if is_plume else 1.0)
			var dr := 0.0 if is_plume else rng.randf_range(droop.x, droop.y)
			# 늘어지는 쪽: 벌어진 쪽으로(0~0.49 왼쪽, 0.5~0.99 오른쪽)
			var dr_code := dr * 0.49 + (0.5 if u > 0.0 else 0.0)
			blades.append([x, cy + ground_offset(x) + rng.randf_range(-3.0, 3.0), h, wd, lean, dr_code])
	mm.instance_count = blades.size()
	for i in blades.size():
		var b: Array = blades[i]
		var x: float = b[0]
		var y: float = b[1]
		var h: float = b[2]
		var wd: float = b[3]
		var lean: float = b[4]
		var dr_code: float = b[5]
		# 풀잎 메시는 키 1(위가 -y), 폭 1. y축에 기울기(-lean)를 넣으면 끝이 lean만큼 옆으로 간다.
		mm.set_instance_transform_2d(i, Transform2D(Vector2(wd, 0.0), Vector2(-lean, h), Vector2(x, y)))
		var palette := plume_colors if node_name.ends_with("Stalks") else colors
		var c: Color = palette[rng.randi() % palette.size()]
		c = c.lightened(rng.randf_range(-0.06, 0.08)) * tint
		c.a = 1.0
		mm.set_instance_color(i, c)
		mm.set_instance_custom_data(i, Color(x, floorf(wd * 10.0) + rng.randf() * 0.999, floorf(h) + dr_code, y))
	var inst := MultiMeshInstance2D.new()
	inst.name = node_name
	inst.multimesh = mm
	inst.material = _mat_front if is_front else _mat
	inst.z_index = z
	inst.z_as_relative = false
	add_child(inst)
	return inst


## 길을 덮는 띠: 앞 겹 바로 뒤(front_z - 1). 위쪽 가장자리와 양 끝은 흐리게 사라진다.
func _build_cover() -> void:
	var poly := Polygon2D.new()
	poly.name = "Cover"
	var top := cover_band.x
	var soft := top + (cover_band.y - top) * 0.35
	var fade := minf(taper, length * 0.5)
	var xs: Array[float] = [0.0, fade]
	while xs[-1] + 180.0 < length - fade:  # 땅을 따라가게 잘게 나눈다
		xs.append(xs[-1] + 120.0)
	xs.append_array([length - fade, length])
	var n := xs.size()
	var ys := [top, soft, top + (cover_band.y - top) * 0.7, cover_band.y]
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	for r in 4:  # 위아래 끝은 흐리게(아래 끝이 가로선으로 보였다, #166)
		for c in n:
			pts.append(Vector2(xs[c], ys[r] + ground_offset(xs[c])))
			var a := 0.0 if r == 0 or r == 3 or c == 0 or c == n - 1 else 0.85 * (1.0 - lowness(global_position.x + xs[c]))
			cols.append(Color(cover_color, a))
	poly.polygon = pts
	poly.vertex_colors = cols
	var polys := []
	for r in 3:
		for c in n - 1:
			var i := r * n + c
			polys.append(PackedInt32Array([i, i + 1, i + n + 1, i + n]))
	poly.polygons = polys
	poly.z_index = front_z - 1
	poly.z_as_relative = false
	add_child(poly)


func _cleared(gx: float) -> bool:
	for s in clear_spots:
		if absf(gx - s) < clear_half:
			return true
	return false


## 풀잎 한 장: 키 1, 폭 1. 뿌리(0,0)에서 위(-y)로 가늘어지며 살짝 휜다.
## 색: 뿌리는 어둡고 투명하게(땅에 녹게), 위로 갈수록 밝고, 끝은 해빛에 더 밝다.
static func _blade_mesh() -> ArrayMesh:
	return _strip_mesh(func(t: float) -> float: return 0.5 * (1.0 - t * 0.97) * (1.0 - 0.3 * t), 9)


## 억새 이삭: 가는 줄기(키의 80%) 끝에서 털 가닥 일곱이 바람 쪽(왼쪽)으로 흩날린다. 폭 1은 이삭 너비.
## 줄기는 어둡고, 털은 끝으로 갈수록 밝고 옅다.
static func _plume_mesh() -> ArrayMesh:
	var verts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	var stem_top := 0.8
	# 줄기(가는 띠)
	var seg := 6
	for i in seg + 1:
		var t := float(i) / seg * stem_top
		for side in [-1.0, 1.0]:
			verts.append(Vector2(side * 0.03, -t))
			uvs.append(Vector2(0.5, 1.0 - t))
			var sh := lerpf(0.45, 0.8, t / stem_top)
			cols.append(Color(sh * 0.8, sh * 0.7, sh * 0.55, smoothstep(0.0, 0.25, t)))
	for i in seg:
		var a := i * 2
		idx.append_array([a, a + 1, a + 2, a + 1, a + 3, a + 2])
	# 털 가닥: 줄기 위쪽에서 나와 왼쪽(바람 쪽)으로 흩날린다. 길이·처짐·굵기가 가닥마다 다르다(고정 난수).
	var r := RandomNumberGenerator.new()
	r.seed = 7
	for k in 13:
		var f := float(k) / 12.0
		var root_t := lerpf(stem_top + 0.17, stem_top - 0.1, f) + r.randf_range(-0.02, 0.02)
		var ln := lerpf(0.1, 0.22, f) * r.randf_range(0.75, 1.2)
		var sag := r.randf_range(0.0, 0.5) * f + 0.05
		var curl := r.randf_range(-0.6, 0.6)
		var base := verts.size()
		var pts := 5
		for j in pts + 1:
			var s := float(j) / pts
			# x는 폭 단위(이삭 폭 ≈ 10px)라 길게 곱한다
			var px := -ln * s * 7.0 + curl * s * s
			var py := -root_t + ln * s * sag + 0.03 * s * s
			var half := r.randf_range(0.02, 0.035) * (1.0 - s * 0.9)
			for side in [-1.0, 1.0]:
				verts.append(Vector2(px, py + side * half))
				uvs.append(Vector2(0.5, clampf(1.0 + py, 0.0, 1.0)))
				cols.append(Color(1.0, 1.0, 1.0, lerpf(0.7, 0.12, s)))
		for j in pts:
			var a := base + j * 2
			idx.append_array([a, a + 1, a + 2, a + 1, a + 3, a + 2])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_COLOR] = cols
	arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


static func _strip_mesh(half_width: Callable, seg: int) -> ArrayMesh:
	var verts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	for i in seg + 1:
		var t := float(i) / seg  # 0 = 뿌리
		var half: float = half_width.call(t)
		var cx := -0.6 * t * t  # 끝이 왼쪽으로 조금 휜다(폭 단위)
		var shade := lerpf(0.5, 1.0, smoothstep(0.0, 0.7, t)) + smoothstep(0.75, 1.0, t) * 0.28
		for side in [-1.0, 1.0]:
			verts.append(Vector2(cx + side * half, -t))
			uvs.append(Vector2(0.5 + side * 0.5, 1.0 - t))
			cols.append(Color(shade, shade, shade, smoothstep(0.0, 0.3, t)))
	for i in seg:
		var a := i * 2
		idx.append_array([a, a + 1, a + 2, a + 1, a + 3, a + 2])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_COLOR] = cols
	arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func _process(delta: float) -> void:
	for m in [_mat, _mat_front]:
		m.set_shader_parameter("origin", global_position)
		m.set_shader_parameter("gust", gust)
	var player := get_tree().get_first_node_in_group("player") as Node2D
	if player:
		var px := player.global_position.x
		if not is_nan(_last_player_x) and delta > 0.0:
			var v := clampf((px - _last_player_x) / delta, -600.0, 600.0)
			_player_vel = lerpf(_player_vel, v, minf(1.0, delta * 6.0))
		_last_player_x = px
		for m in [_mat, _mat_front]:
			m.set_shader_parameter("player_pos", player.global_position)
			m.set_shader_parameter("player_vel", _player_vel)


## 센 바람 한 번: 풀이 크게 눕었다가 천천히 일어난다.
func blow(strength: float = 1.0) -> void:
	if _gust_tween and _gust_tween.is_valid():
		_gust_tween.kill()
	_gust_tween = create_tween()
	_gust_tween.tween_property(self, "gust", strength, 0.35).set_trans(Tween.TRANS_SINE)
	_gust_tween.tween_property(self, "gust", 0.0, 2.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
