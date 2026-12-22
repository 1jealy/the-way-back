shader_type canvas_item;
// 화면 색 보정(#159). Overlay 맨 앞의 화면 크기 ColorRect에 건다 — 그 아래 그려진 세계(배경·인물)를 읽어
// 빛 번짐 → 색조(그늘·빛) → 채도 → 검정 들어올림 → 종이 결 순으로 고친다. 글자는 이 뒤에 그려져 안 걸린다.
// 웹(Compatibility)에서도 돌게 밉맵 대신 원 둘레 여러 점을 읽어 번지게 한다.

uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform float amount : hint_range(0.0, 1.0) = 1.0;      // 전체 세기(0이면 원본)
uniform float bloom = 0.45;                             // 밝은 곳이 번지는 세기
uniform float bloom_threshold = 0.62;                   // 이보다 밝은 곳만 번진다
uniform float bloom_radius = 26.0;                      // 번짐 반경(px)
uniform vec4 bloom_tint : source_color = vec4(1.0, 0.86, 0.66, 1.0);
uniform vec4 shadow_tone : source_color = vec4(0.36, 0.40, 0.62, 1.0);   // 그늘 색조
uniform vec4 light_tone : source_color = vec4(1.0, 0.90, 0.74, 1.0);     // 빛 색조
uniform float tone = 0.22;                              // 색조 세기
uniform float saturation = 0.95;
uniform float lift = 0.05;                              // 검정을 들어 올림(뿌연 공기)
uniform vec4 lift_color : source_color = vec4(0.30, 0.26, 0.34, 1.0);
uniform float paper = 0.06;                             // 종이 결

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

vec3 bright_part(vec3 c) {
	float l = max(c.r, max(c.g, c.b));
	return c * smoothstep(bloom_threshold, 1.0, l);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec3 base = texture(screen, uv).rgb;
	vec3 c = base;

	// 빛 번짐: 두 겹 원(반경 1/2, 1) × 8방향
	if (bloom > 0.0) {
		vec3 acc = vec3(0.0);
		vec2 px = SCREEN_PIXEL_SIZE * bloom_radius;
		for (int ring = 1; ring <= 2; ring++) {
			float r = float(ring) * 0.5;
			for (int k = 0; k < 8; k++) {
				float a = float(k) * 0.785398 + float(ring) * 0.39;
				acc += bright_part(texture(screen, uv + vec2(cos(a), sin(a)) * px * r).rgb);
			}
		}
		acc /= 16.0;
		c = 1.0 - (1.0 - c) * (1.0 - acc * bloom * bloom_tint.rgb);
	}

	// 색조: 어두운 곳은 shadow_tone, 밝은 곳은 light_tone 쪽으로
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	vec3 t = mix(shadow_tone.rgb, light_tone.rgb, smoothstep(0.1, 0.85, l));
	c = mix(c, c * t / max(dot(t, vec3(0.333)), 0.001), tone);

	// 채도
	float g = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(g), c, saturation);

	// 검정 들어올림
	c = c + lift_color.rgb * lift * (1.0 - c);

	// 종이 결(멈춰 있다 — 화면에 붙은 결)
	vec2 p = FRAGCOORD.xy;
	float fine = vnoise(p * 0.9) - 0.5;
	float fiber = vnoise(p * vec2(0.035, 0.12)) - 0.5;
	float blot = vnoise(p * 0.006) - 0.5;
	c *= 1.0 + (fine * 0.6 + fiber * 0.9 + blot * 1.2) * paper;

	COLOR = vec4(mix(base, c, amount), 1.0);
}
