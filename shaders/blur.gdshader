shader_type canvas_item;
// 영정사진의 가려진 사진(1-2, 7-8). amount 1 = 유리에 햇빛이 비쳐 누구인지 안 보임, 0 = 또렷.
// 흐림만 있으면 "게임이 일부러 가렸다"로 읽혀서, 비스듬한 빛 띠가 유리를 덮는 것으로 보이게 한다(#168).
// 액자 테(frame 바깥)는 또렷하게 두고 안쪽 사진만 흐리고 바랜다.
// 웹(Compatibility)에서도 돌게 밉맵 없이 둘레를 여러 번 읽어 섞는다. 담당: B(연출).

uniform float amount : hint_range(0.0, 1.0) = 1.0;
uniform float radius_px = 52.0;     // amount 1일 때 흐림 반지름(그림 픽셀, 폭 300 기준)
uniform float fade_to_paper = 0.18;  // amount 1일 때 바랜 종이색으로 덮는 정도
uniform vec4 paper : source_color = vec4(0.8, 0.79, 0.76, 1.0);
uniform vec4 glare_color : source_color = vec4(1.0, 0.95, 0.82, 1.0);
uniform float ribbon = 0.287;       // 위 두 모서리 검은 띠(그림 폭에 대한 비율). 띠는 가리지 않는다
uniform float glare = 0.88;         // 빛 띠의 진하기
uniform vec4 frame = vec4(0.08, 0.06, 0.92, 0.94); // 사진 안쪽(UV: 왼, 위, 오른, 아래)

// fragment의 COLOR는 이미 그림 색을 곱한 값이라, 꼭짓점 색(modulate)만 따로 받아 둔다.
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec4 base = texture(TEXTURE, UV);
	vec2 size = vec2(textureSize(TEXTURE, 0));
	bool on_ribbon = min(UV.x, 1.0 - UV.x) * size.x + UV.y * size.y < ribbon * size.x;
	bool inside = !on_ribbon && UV.x > frame.x && UV.y > frame.y && UV.x < frame.z && UV.y < frame.w;
	if (!inside || amount <= 0.001) {
		COLOR = base * tint;
	} else {
		// TEXTURE_PIXEL_SIZE는 TextureRect(웹·Compatibility)에서 0으로 올 때가 있어 그림 크기를 직접 잰다
		vec2 px = radius_px * amount / size;
		vec4 sum = vec4(0.0);
		float wsum = 0.0;
		for (int x = -7; x <= 7; x++) {
			for (int y = -7; y <= 7; y++) {
				vec2 o = vec2(float(x), float(y)) / 7.0;
				float w = exp(-dot(o, o) * 1.2);
				vec2 uv = clamp(UV + o * px, frame.xy, frame.zw);
				sum += texture(TEXTURE, uv) * w;
				wsum += w;
			}
		}
		vec4 c = sum / wsum;
		c.rgb = mix(c.rgb, paper.rgb, fade_to_paper * amount);
		// 유리에 비친 빛: 비스듬한 넓은 띠 하나와 가는 띠 하나. 걷힐 때는 오른쪽 위로 미끄러져 나간다
		vec2 p = (UV - frame.xy) / (frame.zw - frame.xy);
		float d = p.x + p.y * 0.75 + (1.0 - amount) * -1.6;
		float wide = smoothstep(0.5, 0.72, d) * (1.0 - smoothstep(0.98, 1.12, d));
		float thin = smoothstep(1.28, 1.32, d) * (1.0 - smoothstep(1.4, 1.44, d));
		float shine = clamp(wide + thin * 0.5 + 0.1, 0.0, 1.0) * glare * smoothstep(0.0, 0.35, amount);
		c.rgb = mix(c.rgb, glare_color.rgb, shine);
		COLOR = c * tint;
	}
}
