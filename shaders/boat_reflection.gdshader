shader_type canvas_item;
render_mode unshaded;
// 강 위(7-6) 물에 비친 배와 셋(scripts/game/boat_ride.gd의 CanvasGroup에 씌운다). 또렷하지만 물결에 가로로 일렁인다.
// 한 덩어리로 합친 뒤(CanvasGroup) 비춰서, 반투명해도 몸 조각이 겹친 자리가 드러나지 않는다.

uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear;
uniform vec4 water_tint : source_color = vec4(0.55, 0.64, 0.78, 1.0);
uniform float clarity : hint_range(0.0, 1.0) = 0.82;
uniform float water_line = 0.826;  // 물 선(화면 높이의 비율)
uniform float ripple = 5.0;        // 아래 끝에서 가로로 밀리는 폭(px)

void fragment() {
	float depth = clamp((SCREEN_UV.y - water_line) / (1.0 - water_line), 0.0, 1.0);
	float y = SCREEN_UV.y * 1080.0;
	float push = sin(y * 0.16 + TIME * 1.7) + 0.6 * sin(y * 0.41 - TIME * 2.3);
	vec2 uv = SCREEN_UV + vec2(push * ripple * (0.25 + depth) / 1920.0, 0.0);
	vec4 c = textureLod(screen_texture, uv, 0.0);
	if (c.a > 0.0001) {
		c.rgb /= c.a;
	}
	c.rgb = mix(c.rgb, water_tint.rgb, 0.12 + 0.2 * depth);
	float band = 0.88 + 0.12 * sin(y * 0.55 + TIME * 2.0);
	c.a *= clarity * band * (1.0 - 0.45 * depth) * step(water_line, SCREEN_UV.y);
	COLOR = c * COLOR;
}
