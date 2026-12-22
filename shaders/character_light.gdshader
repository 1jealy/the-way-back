shader_type canvas_item;
render_mode unshaded;
// 납작한 인물 그림에 장소의 빛을 입힌다(scripts/fx/character_light.gd, 인물의 Visual = CanvasGroup에 건다).
// 조각을 한 장으로 합친 뒤 실루엣 가장자리에서 안쪽으로 둥근 면을 짐작해(가짜 법선) 빛 받는 쪽·그늘 쪽을 나눈다.
// 배경은 블렌더로 렌더해 명암이 있는데 인물만 한 톤이라 오려 붙인 것처럼 보였다. 원본 그림은 건드리지 않는다. 담당: B(빛).

uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear_mipmap;  // 실루엣을 흐려 읽는다(CanvasGroup.use_mipmaps)
uniform vec2 px = vec2(0.00052, 0.00093);   // 게임 1px이 화면 비율로 얼마인가(카메라 확대 포함)
uniform vec2 feet = vec2(0.5, 0.75);        // 발밑 자리(화면 비율)
uniform vec2 light_dir = vec2(0.9, -0.44);  // 빛이 오는 쪽(화면, 아래가 +)
uniform vec4 shade : source_color = vec4(0.7, 0.6, 0.7, 1.0);   // 그늘진 면에 곱하는 색
uniform vec4 rim : source_color = vec4(1.0, 0.85, 0.6, 1.0);    // 빛 받는 가장자리 테 색
uniform float rim_strength : hint_range(0.0, 1.0) = 0.5;
uniform vec4 haze : source_color = vec4(0.5, 0.4, 0.4, 1.0);    // 공기 색(먹선이 배경보다 새까맣지 않게)
uniform float haze_strength : hint_range(0.0, 1.0) = 0.08;
uniform float amount : hint_range(0.0, 1.0) = 1.0;

float body(vec2 uv, float blur) {
	return textureLod(screen_texture, uv, blur).a;
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5);
}

float grain(vec2 p) {
	vec2 i = floor(p);
	vec2 f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec4 c = textureLod(screen_texture, SCREEN_UV, 0.0);
	if (c.a > 0.004) {
		c.rgb /= c.a;
		vec3 flat_rgb = c.rgb;
		// 가장자리에 가까울수록 바깥을 보는 면
		vec2 n = vec2(0.0);
		float lod = max(log2(SCREEN_PIXEL_SIZE.y > 0.0 ? px.y / SCREEN_PIXEL_SIZE.y : 1.0), 0.0);
		for (int i = 0; i < 16; i++) {
			float a = float(i) * 0.3926991;
			vec2 d = vec2(cos(a), sin(a));
			vec2 e = vec2(cos(a + 0.196), sin(a + 0.196));
			n += d * (1.0 - body(SCREEN_UV + d * px * 9.0, lod + 1.5)) * 0.15
					+ e * (1.0 - body(SCREEN_UV + e * px * 24.0, lod + 2.4)) * 0.128
					+ d * (1.0 - body(SCREEN_UV + d * px * 44.0, lod + 3.1)) * 0.098;
		}
		vec2 l = normalize(light_dir);
		float lit = smoothstep(-0.95, 0.35, dot(n, l));
		float up = clamp((feet.y - SCREEN_UV.y) / px.y / 300.0, 0.0, 1.0);  // 발 0, 머리 1
		lit *= mix(0.60, 1.0, smoothstep(0.0, 0.6, up));                  // 아래로 갈수록 빛이 덜 든다
		lit = mix(lit, 1.0, 0.38 * smoothstep(0.70, 0.86, up));             // 하윤 얼굴은 표정이 읽히게 덜 어둡다
		c.rgb *= mix(shade.rgb, vec3(1.0), lit);
		vec2 p = (SCREEN_UV - feet) / px;
		c.rgb *= 1.0 + (grain(p / 7.0) * 0.6 + grain(p / 2.6) * 0.4 - 0.5) * 0.06;
		c.rgb = mix(c.rgb, haze.rgb, haze_strength);
		// 빛 받는 가장자리 테
		float edge = 1.0 - body(SCREEN_UV + l * px * 5.0, 0.0) * 0.6 - body(SCREEN_UV + l * px * 2.5, 0.0) * 0.4;
		c.rgb += rim.rgb * edge * rim_strength * mix(0.45, 1.0, up);
		c.rgb = mix(flat_rgb, c.rgb, amount);
	}
	COLOR = c * COLOR;
}
