// 장면 빛(#164) 공통: SceneLight(scripts/fx/scene_light.gd)가 그리는 네모 안에서
// 빛 자리(타원, 기울기)·세로 띠(ramp)·결(grain)로 세기(mask)를 만든다. 좌표는 노드 기준 픽셀.

uniform vec4 color : source_color = vec4(1.0);
uniform float strength = 0.5;
uniform vec4 lights[8];        // (x, y, 반지름 x, 반지름 y)
uniform float angles[8];       // 도(시계 방향 +)
uniform float gains[8];
uniform int light_count = 0;
uniform vec2 ramp = vec2(0.0); // (y 시작, y 끝): 시작에서 0, 끝에서 1. 둘이 같으면 끔(늘 1)
uniform float ramp_power = 1.0;
uniform float grain = 0.0;     // 결: 세기를 얼마나 얼룩지게
uniform float grain_scale = 220.0;
uniform float pulse = 1.0;     // 스크립트가 천천히 흔든다(빛이 숨 쉬듯)
uniform vec4 area = vec4(0.0);  // 그리는 네모(x, y, 폭, 높이)
uniform float edge_fade = 0.0;  // 네모 왼쪽·오른쪽 끝을 이만큼(px)에 걸쳐 흐리게(칼로 자른 듯 끝나지 않게)

varying vec2 local;

void vertex() {
	local = VERTEX;
}

float _hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float _noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(_hash(i), _hash(i + vec2(1.0, 0.0)), u.x),
		mix(_hash(i + vec2(0.0, 1.0)), _hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

// 빛 자리를 다 더한 것(0~1 넘을 수 있다)
float light_sum(vec2 p) {
	float s = 0.0;
	for (int k = 0; k < 8; k++) {
		if (k >= light_count) {
			break;
		}
		vec4 l = lights[k];
		float a = radians(angles[k]);
		vec2 d = p - l.xy;
		vec2 q = vec2(cos(a) * d.x + sin(a) * d.y, -sin(a) * d.x + cos(a) * d.y);
		vec2 r = max(l.zw, vec2(1.0));
		float e = length(q / r);
		s += gains[k] * exp(-e * e * 2.6) * (1.0 - smoothstep(0.85, 1.25, e));
	}
	return s;
}

float ramp_mask(vec2 p) {
	if (abs(ramp.y - ramp.x) < 0.5) {
		return 1.0;
	}
	return pow(clamp((p.y - ramp.x) / (ramp.y - ramp.x), 0.0, 1.0), ramp_power);
}

float edge_mask(vec2 p) {
	if (edge_fade <= 0.0) {
		return 1.0;
	}
	float l = smoothstep(area.x, area.x + edge_fade, p.x);
	float r = 1.0 - smoothstep(area.x + area.z - edge_fade, area.x + area.z, p.x);
	return l * r;
}

float grain_mask(vec2 p) {
	if (grain <= 0.0) {
		return 1.0;
	}
	// 가로로 긴 얼룩(땅·바닥 결) + 잔결
	float n = _noise(p / vec2(grain_scale * 2.2, grain_scale * 0.6)) * 0.65 + _noise(p / (grain_scale * 0.25)) * 0.35;
	return 1.0 + grain * (n - 0.5) * 2.0;
}
