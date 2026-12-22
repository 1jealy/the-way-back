class_name SoftDot
extends RefCounted
## 물방울·풀잎 조각 알갱이에 쓰는 둥글고 가장자리가 부드러운 점(#167). 그림이 없으면 CPUParticles2D는 네모를 그린다.

const SIZE := 16
static var _tex: GradientTexture2D


static func texture() -> GradientTexture2D:
	if _tex == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
		g.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.85), Color(1, 1, 1, 0)])
		_tex = GradientTexture2D.new()
		_tex.gradient = g
		_tex.width = SIZE
		_tex.height = SIZE
		_tex.fill = GradientTexture2D.FILL_RADIAL
		_tex.fill_from = Vector2(0.5, 0.5)
		_tex.fill_to = Vector2(1.0, 0.5)
	return _tex
