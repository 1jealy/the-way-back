shader_type canvas_item;
// 7-6 강 건너 안개 속에 비치는 지나온 장소. 색을 하얗게 바래게 하고 가장자리를 안개처럼 흐린다.
// #163 평가: 위아래가 칼로 자른 가로선이라 "네모 그림을 붙였다"로 읽혔다 → 위·아래·옆을 넓게 녹이고,
// 살짝 흐리게(여러 점을 읽어 평균), 낮은 주파수로 가로로 일렁이게 한다(물 건너 아지랑이).
// 담당: B(안개 연출).

uniform float fade : hint_range(0.0, 1.0) = 0.0;   // 0 = 안 보임, 1 = 가장 진할 때
uniform float strength : hint_range(0.0, 1.0) = 0.5; // 가장 진할 때의 불투명도
uniform float wash : hint_range(0.0, 1.0) = 0.62;    // 하얗게 바래는 정도
uniform vec4 mist_color : source_color = vec4(0.97, 0.96, 0.93, 1.0);
// 그림 일부(region)만 그릴 때 그 부분의 UV 범위(x0, y0, x1, y1). 가장자리 안개를 그 부분 기준으로 건다.
uniform vec4 uv_rect = vec4(0.0, 0.0, 1.0, 1.0);
uniform float blur_px = 3.0;      // 흐림(그림 px)
uniform float wobble = 0.0035;    // 가로 일렁임(UV)

void fragment() {
	vec2 uv = (UV - uv_rect.xy) / (uv_rect.zw - uv_rect.xy);
	// 가로로 천천히 일렁인다(위쪽일수록 조금 더)
	float w = sin(uv.y * 9.0 + TIME * 0.7) * 0.6 + sin(uv.y * 23.0 - TIME * 1.1) * 0.4;
	vec2 suv = UV + vec2(w * wobble * (uv_rect.z - uv_rect.x) * (1.2 - uv.y), 0.0);
	vec2 px = TEXTURE_PIXEL_SIZE * blur_px;
	vec4 tex = texture(TEXTURE, suv) * 0.36;
	tex += texture(TEXTURE, suv + vec2(px.x, 0.0)) * 0.16;
	tex += texture(TEXTURE, suv - vec2(px.x, 0.0)) * 0.16;
	tex += texture(TEXTURE, suv + vec2(0.0, px.y)) * 0.16;
	tex += texture(TEXTURE, suv - vec2(0.0, px.y)) * 0.16;
	vec3 col = mix(tex.rgb, mist_color.rgb, wash);
	// 가장자리 안개: 옆은 넓게, 위는 넓게(나무 줄기가 위에서 잘리지 않게), 아래(물 쪽)는 물안개로 녹는다
	float edge_x = smoothstep(0.0, 0.3, uv.x) * smoothstep(1.0, 0.7, uv.x);
	float edge_y = smoothstep(0.02, 0.42, uv.y) * smoothstep(0.9, 0.5, uv.y);
	COLOR = vec4(col, tex.a * edge_x * edge_y * strength * fade);
}
