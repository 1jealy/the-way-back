shader_type canvas_item;
// 바람에 흔들리는 층(#158). 층 그림의 픽셀을 가로로 조금 밀어 끝이 흔들린다.
// 뿌리(root_y)는 그대로, 위로 갈수록(reach까지) 크게. 앞 층 들풀·갈대처럼 화면 아래에 뿌리가 있는 층에만 쓴다.
// 기둥처럼 흔들리면 안 되는 것이 있는 층에는 걸지 않는다.

uniform float amp = 6.0;          // 끝이 흔들리는 폭(px)
uniform float speed = 1.3;        // 흔들림 빠르기
uniform float wavelength = 260.0; // 물결 길이(px) — 이웃 포기끼리 조금 엇갈리게
uniform float root_y = 1080.0;    // 이 높이에서 흔들림 0
uniform float reach = 420.0;      // 뿌리에서 이만큼 위가 가장 크게
uniform float x_offset = 0.0;     // 이 조각의 층 안 x (조각마다 물결이 이어지게)
uniform float lean = 0.35;        // 바람 쪽(왼쪽)으로 늘 기운 정도(0~1)
// 스침(#165): 하윤이 지나가는 자리(이 조각의 그림 px)만 걷는 쪽으로 크게 눕는다.
uniform float push_x = -100000.0;
uniform float push_amount = 0.0;  // px, 부호 = 눕는 쪽
uniform float push_w = 70.0;

void fragment() {
	vec2 px = UV / TEXTURE_PIXEL_SIZE;
	float w = clamp((root_y - px.y) / reach, 0.0, 1.0);
	w = w * w;
	float x = px.x + x_offset;
	float s = sin(TIME * speed + x / wavelength) * 0.75
			+ sin(TIME * speed * 1.73 + x / (wavelength * 0.37) + 1.3) * 0.25;
	float d = amp * w * (s + lean);
	float near = exp(-pow((px.x - push_x) / push_w, 2.0));
	d -= push_amount * w * near;
	vec2 uv = UV + vec2(d * TEXTURE_PIXEL_SIZE.x, 0.0);
	COLOR = texture(TEXTURE, uv) * COLOR;
}
