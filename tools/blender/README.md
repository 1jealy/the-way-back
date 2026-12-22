# 블렌더로 배경 만들기

3D로 만든 장면을 렌더해서 패럴랙스 층 그림(PNG)으로 뽑는다. 게임은 2D 그대로다. 블렌더 프로그램은 필요 없고 파이썬 모듈(`bpy`)만 쓴다.

```bash
python3 -m venv ~/bl && ~/bl/bin/pip install bpy==5.3.1 opencv-python-headless OpenEXR numpy
~/bl/bin/python tools/blender/render.py station ground --scale .4 --samples 8 --out /tmp/p   # 훑어보기(20초)
~/bl/bin/python tools/blender/render.py station --samples 16                                 # 제 크기(약 5분) → assets/art/placeholder/station/
godot --headless --path . --import && godot --headless --path . --script res://tools/art_import.gd
```

| 파일 | 하는 일 |
| --- | --- |
| `kit.py` | 좌표·재질·조각(상자·관·아치·잎·풀·나무)·빛·카메라·렌더 |
| `paint.py` | 렌더를 그림체로: 붓결, 갈색 윤곽선, 거리 안개, 빛줄기, 그늘 |
| `places/<place_id>.py` | 장소 하나. `setup()` 재질, `light(이름)` 빛, `JOBS` 층 목록, `finish()` 마지막 손질 |

- **좌표**: 1 단위 = 화면 100px. X = 장소 x / 100, Y = 안쪽, Z = 위. (y 0, z 0)이 하윤 발(화면 810). 14도 내려다보는 정투영이라 안으로 1 들어가면 화면에서 24px 올라간다. `kit.z_at(화면 y, y)`로 높이를 구한다.
- **층**: `ground`·`props`는 같은 빠르기(1.0)라 `ground` 한 층에 모두 넣는다. 그래야 물건 그림자가 땅에 진다.
- **빛이 바뀌는 구간**: `JOBS`의 `parts`에 (빛, x0, x1)을 겹치게 적으면 겹친 구간이 서로 섞인다.
- 하윤 앞(y < 0)에는 키 큰 것을 두지 않는다. 이 층은 늘 하윤 뒤에 그려진다.
- 길의 높낮이는 장소 파일의 `PATH`(x는 단위, y는 화면 px)에 적고, 장소 씬 루트의 `terrain`(px)과 **같은 선**이어야 한다(#167). 땅 위에 놓는 것은 `hz(x)`(길 높이)나 `zf(x, y)`(땅 높이)에 얹는다.
- 움직이는 큰 물건은 물건 그림으로 따로 뽑아 게임이 돌리고 옮긴다: 물레 `wheel`·승강대 `lift`(강가), 바구니 뒤·앞 `basket`·`basketf`(철교), 풍차 날개 `sails`(들판). `render.py <장소> <작업 이름>`.
- 물건 자리를 옮기면 장소 씬의 조사 대상·`Fx_*` 자리도 같이 고친다.
- 새 장소를 만들면 `tools/placeholder_art.py`의 `BLENDER`에 층 이름을 적는다(옛 도구가 덮어쓰지 않게). `scripts/fx/character_light.gd`에 인물 색도 넣는다.
- 난수 씨앗이 고정이라 같은 코드는 같은 모양이 나온다(렌더 잡음 때문에 PNG가 한 글자까지 같지는 않다).

## 덧붙임

- `JOBS`의 `parts`는 `(빛 이름, x0, x1)`이다. 이웃 조각은 24px 겹쳐 렌더해 서서히 섞으므로 빛이 달라도 이음매가 없다.
- `mask`에 재질 이름을 적으면 `finish(layer, img, P, s, mask)`에 그 재질이 보이는 곳(물 등)이 0~1로 온다. 물 위에만 빛길(`P.streaks`)을 놓을 때 쓴다.
- `sprite=(이름, y0, y1)`이 있는 작업은 장소 층이 아니라 물건 그림 하나로 `prop/`에 저장한다.
- 같은 풀·나무를 많이 놓을 때는 `kit.mesh()`·`tree_mesh()`로 한 번 만들고 `place_tree()`로 놓는다(메모리).
- 손그림 컷신 자리(`cut_accident` 0-1, `cut_boat` 7-7)는 `places/cut.py`가 원근 카메라(`kit.look`)로 만든다: `render.py cut` → `assets/art/placeholder/cut/`. 담당의 손그림이 `assets/art/cut/`에 들어오면 게임은 그쪽을 쓴다.
- 끝이 보이면 안 되는 물은 뒤 끝을 화면 밖까지 멀리 두고(`crossing.py`의 `BACK`) `finish()`에서 위쪽을 지운다. 물 끝에서 자르면 점선이 남는다.
- 들판의 키 큰 들풀은 게임(`GrassField`)이 그린다. 땅 색을 바꾸면 `colors`·`cover_color`도 같이 맞춘다.
