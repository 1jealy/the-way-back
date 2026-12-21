shader_type canvas_item;
render_mode blend_mul, unshaded;
// 장면 그늘(#164): 아래 것을 곱해서 어둡게 한다. 빛 자리(lights)는 어둡게 하지 않는다(창 둘레 등).
// 하윤(z 0)보다 뒤(z 음수)에 두면 하윤과 글자에는 안 걸린다.

#include "res://shaders/scene_light.gdshaderinc"

uniform bool shade_inside = false; // 참이면 반대로 빛 자리 안쪽만 어둡게(하윤 뒤 그늘)

void fragment() {
	float l = clamp(light_sum(local), 0.0, 1.0);
	float m = ramp_mask(local) * edge_mask(local) * (shade_inside ? l : 1.0 - l);
	float k = clamp(strength * m * grain_mask(local), 0.0, 1.0);
	COLOR = vec4(mix(vec3(1.0), color.rgb, k), 1.0);
}
