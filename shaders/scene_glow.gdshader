shader_type canvas_item;
render_mode blend_add, unshaded;
// 장면 빛(#164): 빛 자리(lights)에 색을 더한다(창빛 줄기, 시선을 모으는 곳). 그림에 굽지 않고 게임에서 그라데이션으로.

#include "res://shaders/scene_light.gdshaderinc"

void fragment() {
	float m = light_sum(local) * ramp_mask(local) * edge_mask(local) * grain_mask(local) * pulse;
	COLOR = vec4(color.rgb, clamp(strength * m, 0.0, 1.0));
}
