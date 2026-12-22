"""이야기 그림을 만든다(#168): 팔찌 컷신(7-4), 앨범(1-3), 기억 장면 넷, 영정사진 둘, 할아버지 두 자세.
쓰는 법(저장소 맨 위에서):  python3 tools/story_art/make.py [이름 …]     (이름을 비우면 전부)
SVG를 HTML에 얹어 크로미움(playwright, node)으로 찍는다. 결과는 assets/art/placeholder/ 아래 — 진짜 그림이 오면 그것이 먼저다.
하윤·하늘이는 그림 담당의 컷아웃 조각을 그대로 조립해 쓴다(사진·기억 속 모습이 게임 속 모습과 같게)."""
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import figures as F
from figures import (C, arm_down, arm_up, baby, body, camera, camside, crouch, front, hand, head, l, limb, n, p,
                     point_hand, tail)

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "assets/art"
OUT = ART / "placeholder"
TMP = Path(tempfile.mkdtemp(prefix="story_art_"))


def assemble(who, skip=()):
    """컷아웃 조각을 서 있는 모습으로 조립한다."""
    d = ART / "char" / who
    meta = json.loads((d / f"char_{who}.json").read_text())
    im = Image.new("RGBA", tuple(meta["canvas"]))
    for name, m in sorted(meta["parts"].items(), key=lambda kv: kv[1]["z"]):
        if name in skip:
            continue
        layer = Image.new("RGBA", im.size)
        layer.paste(Image.open(d / f"char_{who}_{name}.png").convert("RGBA"), (m["x"], m["y"]))
        im = Image.alpha_composite(im, layer)
    path = TMP / f"{who}.png"
    im.save(path)
    return path


def ink_lines(path):
    """컷아웃의 가는 윤곽선을 굵은 먹선으로(기억 장면). 목줄처럼 진한 칠은 그대로 채워져 표식이 된다."""
    im = Image.open(path).convert("RGBA")
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    flat = Image.new("RGBA", im.size, (255, 255, 255, 255))
    flat.alpha_composite(im)
    lum = flat.convert("L").point(lambda v: 0 if v < 150 else 255).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1.2))
    alpha = im.getchannel("A")
    edge = ImageChops.subtract(alpha, alpha.filter(ImageFilter.MinFilter(7)))  # 바깥 윤곽은 끊기지 않게 따로 긋는다
    lum = ImageChops.subtract(lum, edge)
    out = Image.merge("RGBA", (lum, lum, lum, alpha))
    path = path.with_name(path.stem + "_ink.png")
    out.save(path)
    return path


def shoot(name, html, w, h, out, alpha=False):
    page = TMP / f"{name}.html"
    page.write_text(html)
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = TMP / f"{name}.png"
    subprocess.run(["node", str(Path(__file__).parent / "shot.js"), str(page), str(raw), str(w), str(h), "alpha" if alpha else ""], check=True)
    im = Image.open(raw)
    (im if alpha else im.convert("RGB")).save(out, optimize=True)
    print(f"{out.relative_to(ROOT)}  {out.stat().st_size // 1024} KB")


def svg(parts, w, h, style=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" style="position:absolute;left:0;top:0;{style}">' + "".join(parts) + "</svg>"


def g(parts, x=0, y=0, s=1.0, extra=""):
    return f'<g transform="translate({x} {y}) scale({s})" {extra}>' + "".join(parts) + "</g>"


def img(path, x, y, w, extra=""):
    a = Image.open(path)
    return f'<image href="file://{path}" x="{x}" y="{y}" width="{w}" height="{w * a.height / a.width}" {extra}/>'


def strap(up=False):
    if up:
        return [l('M240 326 C270 330 300 290 306 226', 4, C['cam'])]
    return [l('M196 330 C220 380 244 410 262 424', 4, C['cam']), l('M276 326 C284 360 284 400 280 420', 4, C['cam'])]


def standing():
    return body() + strap() + camera(268, 440, -4) + tail() + head() + arm_down()


def grandpa():
    """할아버지 임시 그림 세 자세(서기, 카메라 들기, 배 위에 앉기). 게임의 2배 크기 PNG, 발밑이 아래 가운데(210)."""
    up = body() + tail() + head() + strap(True) + camside(318, 176) + arm_up()
    sit = (crouch() + [l('M250 650 C262 690 270 706 276 716', 4, C['cam'])] + camera(280, 738, -6) + [g(tail() + head(), 0, 330)]
           + limb([(190, 672), (222, 786), (312, 782)]) + [hand(322, 772, -86)])
    for name, parts in (("stand", standing()), ("camera", up), ("sit", sit)):
        shoot("grandpa_" + name, '<body style="margin:0">' + svg([g(parts, 0, 8)], 420, 900), 420, 900, OUT / "char" / f"grandpa_{name}.png", True)


def cut_bracelet():
    """7-4 할아버지가 하윤 손목의 흰 병원 팔찌를 풀어 준다. 이름 글자 자리는 비운다(게임이 얹는다)."""
    ferry = OUT / "ferry" / "bg_ferry_ground.png"
    W = 4.2
    W=4.2
    SL,SL2,SL3='#ffdf9f','#ffbd86','#ffe9b8'
    def P(d,f,w=W,x=''): return p(d,f,w=w,x=x)
    o=[]
    # 하윤 소매
    o.append(P('M-60 420 C160 330 440 372 640 452 L668 768 C500 880 180 900 -60 850 Z',SL))
    o.append(n('M-60 700 C160 780 430 770 660 660 L668 764 C500 876 180 896 -60 846 Z',SL2))
    o.append(n('M560 500 C520 540 500 600 520 640 C560 600 590 560 600 510 Z',SL2)); o.append(n('M420 470 C400 520 396 560 412 600 C446 560 456 520 456 480 Z',SL2,'opacity=".7"'))
    # 할아버지 아래 손(받치는 손) 소매·손바닥
    o.append(P('M1980 700 C1800 700 1690 730 1600 770 L1640 1010 C1740 1000 1860 1000 1980 1020 Z',C['coat']))
    o.append(n('M1980 900 C1860 880 1740 890 1626 930 L1640 1006 C1740 996 1860 996 1980 1016 Z',C['coat2']))
    o.append(P('M1625 752 C1588 756 1562 770 1556 790 L1590 1010 C1610 1024 1650 1022 1676 1010 Z',C['coat3']))
    o.append(P('M1566 790 C1480 740 1380 730 1290 736 C1180 742 1060 760 1010 782 C980 796 984 826 1012 830 C1040 834 1080 828 1110 826 C1080 836 1050 846 1036 858 C1020 878 1036 900 1064 898 C1100 896 1140 884 1170 878 C1150 890 1130 900 1122 914 C1114 934 1134 950 1160 944 C1200 936 1240 922 1270 914 C1262 926 1256 938 1262 950 C1272 966 1300 962 1320 952 C1400 930 1500 950 1588 990 Z',C['skin']))
    o.append(n('M1590 988 C1500 948 1400 928 1322 950 C1390 900 1490 890 1580 930 Z',C['skin2']))
    for d in ('M1112 826 C1150 820 1190 812 1220 800','M1172 878 C1210 868 1250 856 1280 842','M1272 914 C1304 904 1334 890 1356 876'): o.append(l(d,W*.8))
    # 하윤 팔·손
    o.append(P('M640 520 C760 520 900 530 1080 548 C1160 552 1230 560 1300 590 C1380 610 1450 640 1500 676 C1524 696 1506 720 1476 712 C1440 702 1400 688 1366 680 C1410 704 1440 726 1456 748 C1464 772 1440 784 1414 770 C1380 750 1344 730 1310 716 C1344 744 1366 764 1378 786 C1382 806 1358 814 1338 800 C1306 776 1274 752 1244 738 C1264 758 1276 772 1280 788 C1278 806 1256 806 1240 792 C1200 756 1160 730 1100 716 C940 712 800 716 660 722 Z','#fff0e8'))
    o.append(n('M642 660 C800 676 960 672 1110 684 C1170 700 1200 720 1236 760 L1240 790 C1200 754 1160 728 1100 714 C940 710 800 714 662 720 Z','#ffd9ce'))
    for d in ('M1366 680 C1330 666 1300 658 1270 654','M1310 716 C1284 702 1262 694 1238 690','M1244 738 C1228 728 1214 722 1198 718'): o.append(l(d,W*.8))
    o.append(P('M1180 556 C1230 560 1290 566 1330 590 C1352 608 1336 628 1310 622 C1280 616 1240 612 1212 620 Z','#fff0e8'))
    # 소맷부리
    o.append(P('M622 446 C660 436 716 440 746 456 C764 560 768 670 756 770 C726 792 680 794 650 780 C668 670 660 556 622 446 Z',SL3)); o.append(n('M660 690 C690 700 730 698 762 684 C762 716 760 744 756 768 C726 790 682 792 652 778 C658 750 660 720 660 690 Z',SL2))
    # 팔찌
    o.append(P('M806 512 C880 508 1010 518 1090 536 C1102 600 1100 670 1086 726 C1000 736 880 732 800 722 C816 650 816 580 806 512 Z','#fdfdfb'))
    o.append(n('M802 690 C880 704 1000 708 1090 700 L1086 724 C1000 734 880 730 800 720 Z','#dfe3ea')); o.append(l('M822 534 C900 530 1000 538 1074 552',2,'#b9c2d2')); o.append(l('M820 700 C900 708 1000 712 1072 708',2,'#b9c2d2'))
    x=850
    random.seed(4)
    while x<1050:
        w=random.choice((3,4,7)); o.append(f'<path d="M{x} 664 l{w} 0 l0 26 l{-w} 0 Z" fill="#5a6378" opacity=".75"/>'); x+=w+random.choice((4,6,9))
    # 할아버지 위 손(팔찌를 푸는 손)
    o.append(P('M1980 90 C1780 130 1640 190 1520 260 L1620 470 C1740 410 1860 380 1980 370 Z',C['coat'])); o.append(n('M1980 270 C1860 290 1720 330 1590 404 L1620 466 C1740 408 1860 378 1980 368 Z',C['coat2']))
    o.append(P('M1536 236 C1504 244 1482 262 1480 282 L1578 490 C1600 502 1640 486 1658 464 Z',C['coat3']))
    o.append(P('M1496 300 C1420 310 1350 340 1290 372 C1220 400 1140 440 1086 484 C1056 508 1040 530 1050 546 C1062 562 1090 552 1114 536 C1150 512 1190 490 1226 478 C1186 508 1140 548 1112 584 C1096 608 1108 630 1134 622 C1168 606 1206 566 1250 536 C1230 562 1212 590 1210 612 C1212 632 1236 632 1254 616 C1290 584 1330 556 1370 540 C1440 520 1510 500 1566 470 Z',C['skin']))
    o.append(n('M1564 468 C1510 498 1440 518 1372 538 C1330 554 1290 582 1256 612 C1290 560 1340 510 1400 490 C1460 474 1510 450 1546 424 Z',C['skin2']))
    for d in ('M1226 478 C1262 460 1296 448 1326 440','M1250 536 C1284 512 1316 496 1346 486','M1356 372 C1372 378 1386 388 1394 400','M1420 352 C1436 358 1448 368 1456 380'): o.append(l(d,W*.8))
    petals=''
    for i in range(26):
        a,b,r,s_=random.randint(0,1900),random.randint(20,1060),random.randint(0,180),random.uniform(.6,1.7)
        petals+=f'<path transform="translate({a} {b}) rotate({r}) scale({s_})" d="M0 0 C6 -10 20 -12 28 -4 C22 6 8 8 0 0 Z" fill="#fffdf6" opacity="{random.uniform(.35,.9):.2f}"/>'
    page = f'''<body style="margin:0;width:1920px;height:1080px;overflow:hidden;position:relative;background:#f6ecd6"><img src="file://{ferry}" style="position:absolute;left:-1900px;top:-1250px;width:5400px;filter:blur(26px) brightness(1.12) saturate(.8)">
<div style="position:absolute;inset:0;background:radial-gradient(circle at 60% 18%,rgba(255,246,218,.95),rgba(255,238,204,.55) 40%,rgba(236,206,170,.35))"></div>
<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" style="position:absolute;filter:drop-shadow(0 18px 22px rgba(130,80,60,.18))">{"".join(o)}</svg>
<div style="position:absolute;inset:0;background:radial-gradient(circle at 66% 0%,rgba(255,240,200,.55),rgba(255,226,180,0) 55%);mix-blend-mode:screen"></div><svg width="1920" height="1080" style="position:absolute;left:0">{petals}</svg></body>'''
    shoot("cut_bracelet", page, 1920, 1080, OUT / "cut" / "cut_bracelet.png")


PAPER = "background:#f4ecd8"


def album():
    """1-3 펼친 앨범 세 쪽(쪽은 그림 폭의 1/3). 1 아기 하윤을 안은 할아버지, 2 할아버지와 하늘이(빨간 목줄), 3 빈 쪽."""
    dog = assemble("dog")
    random.seed(3)
    out = []
    for i in range(3):
        x0 = i * 800
        out.append(f'<rect x="{x0+18}" y="26" width="764" height="948" rx="6" fill="#f3e9d2"/><rect x="{x0+18}" y="26" width="764" height="948" rx="6" fill="url(#pg{i%2})"/>')
        for _ in range(7):
            cx, cy, r = x0 + random.randint(60, 740), random.randint(60, 940), random.randint(20, 70)
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#c9ab7c" opacity=".07"/>')
        px, py, pw, ph = x0 + 130, 160, 540, 580
        if i < 2:
            out.append(f'<g transform="rotate({(-1.4, 1.1)[i]} {px+270} {py+290})"><rect x="{px-6}" y="{py-2}" width="{pw+16}" height="{ph+16}" fill="#6b4a34" opacity=".25" filter="url(#soft)"/><rect x="{px-14}" y="{py-14}" width="{pw+28}" height="{ph+28}" fill="#fffaf0"/><svg x="{px}" y="{py}" width="{pw}" height="{ph}" viewBox="0 0 540 580"><g filter="url(#sepia)">')
            out.append('<rect width="540" height="580" fill="url(#sky)"/>')
            if i == 0:
                out.append('<path d="M0 0 H540 V580 H0 Z" fill="#cdb796"/><path d="M330 40 H500 V300 H330 Z" fill="#fff6dc" stroke="#8a6752" stroke-width="10"/><path d="M415 40 V300 M330 165 H500" stroke="#8a6752" stroke-width="7"/><path d="M310 20 C330 120 326 220 306 330 L276 330 L276 20 Z M520 20 C506 120 510 220 530 330 L540 330 V20 Z" fill="#e6c9a4"/><path d="M0 60 H200 V74 H0 Z" fill="#8a6752"/><path d="M20 10 h22 v50 h-22 Z M46 0 h18 v60 h-18 Z M70 16 h26 v44 h-26 Z M104 6 h16 v54 h-16 Z" fill="#a9776a"/>')
                out.append(g(front(), 38, 78, 1.0) + g(baby(), 120, 440, 1.12))
                out.append(g([p('M10 560 C40 500 110 480 180 500 C240 516 300 540 330 560 C340 590 300 600 270 594 L60 600 Z', C['coat'])], 40, 34) + g([hand(0, 0, -78)], 392, 604, 1.3))
            else:
                out.append('<path d="M0 330 C120 290 240 320 340 300 C430 284 500 300 540 310 V580 H0 Z" fill="#c3cf9a"/><path d="M0 420 C160 380 360 400 540 380 V580 H0 Z" fill="#a9ba7e"/><circle cx="420" cy="210" r="86" fill="#93a873"/><circle cx="360" cy="240" r="60" fill="#9fb27c"/><circle cx="482" cy="240" r="66" fill="#8aa06c"/><path d="M410 270 h22 v70 h-22 Z" fill="#7d6152"/>')
                out.append(g(standing(), 14, 22, 0.6) + img(dog, 236, 322, 290))
            out.append('</g><rect width="540" height="580" fill="url(#vig)"/></svg>')
        else:
            out.append(f'<g><rect x="{px-14}" y="{py-14}" width="{pw+28}" height="{ph+28}" fill="#e9dcbd" opacity=".75"/>')
        for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            cx, cy = px - 20 + sx * (pw + 40), py - 20 + sy * (ph + 40)
            a, b = (1 - 2 * sx) * 66, (1 - 2 * sy) * 66
            out.append(f'<path d="M{cx} {cy} L{cx+a} {cy} L{cx} {cy+b} Z" fill="#4d3738"/><path d="M{cx+a*.12} {cy+b*.12} L{cx+a*.72} {cy+b*.12} M{cx+a*.12} {cy+b*.12} L{cx+a*.12} {cy+b*.72}" stroke="#7d6152" stroke-width="2" fill="none"/>')
        out.append('</g>')
    for x in (800, 1600):
        out.append(f'<rect x="{x-18}" y="20" width="36" height="960" fill="url(#gut)"/>')
    defs = """<defs><linearGradient id="pg0"><stop offset="0" stop-color="#b89468" stop-opacity=".25"/><stop offset=".08" stop-color="#b89468" stop-opacity="0"/><stop offset=".9" stop-color="#b89468" stop-opacity="0"/><stop offset="1" stop-color="#b89468" stop-opacity=".45"/></linearGradient><linearGradient id="pg1"><stop offset="0" stop-color="#b89468" stop-opacity=".45"/><stop offset=".1" stop-color="#b89468" stop-opacity="0"/><stop offset=".92" stop-color="#b89468" stop-opacity="0"/><stop offset="1" stop-color="#b89468" stop-opacity=".3"/></linearGradient><linearGradient id="gut"><stop offset="0" stop-color="#6b452f" stop-opacity="0"/><stop offset=".5" stop-color="#5c3a28"/><stop offset="1" stop-color="#6b452f" stop-opacity="0"/></linearGradient><linearGradient id="sky" x2="0" y2="1"><stop offset="0" stop-color="#e8e2c8"/><stop offset="1" stop-color="#fdf3d6"/></linearGradient><radialGradient id="vig"><stop offset=".55" stop-color="#5a3a22" stop-opacity="0"/><stop offset="1" stop-color="#5a3a22" stop-opacity=".38"/></radialGradient><filter id="soft"><feGaussianBlur stdDeviation="8"/></filter><filter id="sepia"><feColorMatrix type="matrix" values=".62 .36 .10 0 .02  .25 .62 .09 0 .0  .20 .36 .32 0 -.02  0 0 0 1 0"/></filter></defs>"""
    page = '<body style="margin:0;background:#6b452f">' + svg([defs, '<rect width="2400" height="1000" fill="#6b452f"/><rect x="6" y="6" width="2388" height="988" rx="10" fill="none" stroke="#8a5d42" stroke-width="4"/>'] + out, 2400, 1000)
    shoot("album_open", page, 2400, 1000, OUT / "album" / "album_open.png")


# ---- 기억 장면(1600x900). 셰이더가 어두운 선만 빛으로 그린다. 흰 칠은 뒤의 선을 가린다.

def grass(rng, x0, x1, y, lean, every=18):
    out, x = [], x0
    while x < x1:
        h = rng.uniform(36, 96)
        out.append(l(f'M{x:.0f} {y} q{lean*.2:.0f} {-h*.6:.0f} {lean*rng.uniform(.7,1.2):.0f} {-h:.0f}', 2.2))
        x += every * rng.uniform(.6, 1.4)
    return "".join(out)


def memories(only=()):
    F.line_art(2.3)
    dog = ink_lines(assemble("dog"))
    rng = random.Random(7)
    M = {}
    # 2-2 바람을 가리키는 할아버지
    o = [l('M0 800 C300 752 700 736 1000 750 C1300 760 1500 770 1600 780', 2.4), grass(rng, 10, 420, 800, 62), grass(rng, 660, 1580, 790, 62)]
    o.append(g(body() + tail() + head() + limb([(192, 344), (284, 356), (392, 296)]) + [point_hand(414, 284, -28)], 410, 122, 0.72))
    for k in range(5):
        x, y = 850 + k * 34, 200 + k * 84
        o.append(l(f'M{x} {y} c120 -30 200 34 330 0 c90 -26 130 -80 70 -96 c-40 -8 -54 40 -14 46', 1.7))
    M["mem_wind"] = o
    # 3-1 기차 창가의 젊은 할아버지
    o = [p('M250 90 H1370 Q1400 90 1400 120 V650 H220 V120 Q220 90 250 90 Z', '#fff', w=3), p('M276 122 H1344 Q1366 122 1366 142 V622 H254 V142 Q254 122 276 122 Z', '#fff', w=2)]
    o += [l('M254 470 C420 420 560 450 720 440 C900 420 1100 380 1366 420', 1.6), l('M254 530 C500 500 900 520 1366 490', 1.6), l('M1100 400 v-40 m0 0 a34 40 0 1 1 1 0 M1190 398 v-30 a26 34 0 1 1 1 0', 1.5)]
    o += [l(f'M{x} {548+(x//60)%3*20} h{70+(x//7)%50}', 1.4) for x in range(760, 1230, 110)] + [l('M1130 230 a40 40 0 1 1 1 0', 1.6), l('M880 250 q30 -34 70 -14 q40 -30 70 10 q30 0 30 20 h-190 q-10 -14 20 -16', 1.4)]
    o.append(p('M200 650 H1420 V690 H200 Z', '#fff', w=2.6))
    o.append(g([p('M176 292 C130 310 96 380 90 470 L86 560 L330 560 C318 470 300 360 262 292 Z', '#fff')] + head(False) + limb([(196, 350), (238, 500), (356, 506)]) + [hand(364, 494, -100)], 300, 124, 1.0))
    o.append(p('M200 650 H1420 V690 H200 Z', '#fff', w=2.6))
    o += [l(f'M{x} 700 V840', 1.3) for x in range(260, 1400, 60)] + [l('M200 850 H1420', 2.4)]
    M["mem_train"] = o
    # 4-3 할아버지와 어린 하늘이
    o = [l(f'M{x} 0 L{x+150} 800', 1.3) for x in (180, 330, 1130, 1290, 1420)]
    o += [l('M0 836 C400 812 1100 812 1600 836', 2.4), grass(rng, 20, 420, 834, 14, 26), grass(rng, 1200, 1580, 830, -14, 26)]
    o.append(g(crouch() + [g(tail() + head(), 0, 330)] + limb([(190, 672), (292, 760), (392, 742)]) + [hand(410, 734, -86)], 360, 18, 0.9))
    o.append(img(dog, 800, 600, 290, 'transform="translate(1890 0) scale(-1 1)"'))
    M["mem_pup"] = o
    # 5-4 물수제비 다섯 번
    o = [l('M0 720 C240 700 420 706 520 726', 2.4)] + [l(f'M{x} {y} h{w}', 1.3) for x, y, w in ((560, 800, 150), (820, 830, 190), (1130, 806, 160), (1360, 840, 180), (300, 830, 140), (700, 860, 120))]
    o.append(g(body() + tail() + head() + limb([(192, 344), (276, 440), (380, 452)]) + [hand(396, 446, -84)], 200, 73, 0.72))
    x, y = 500, 385
    for i, bx in enumerate((690, 900, 1080, 1230, 1350)):
        top = (300, 580, 620, 650, 670)[i]
        o.append(f'<path d="M{x} {y} Q{(x+bx)/2} {top} {bx} 742" fill="none" stroke="{F.L}" stroke-width="3.4" stroke-dasharray="2 13" stroke-linecap="round"/>')
        r = 62 - i * 8
        o.append(f'<ellipse cx="{bx}" cy="752" rx="{r}" ry="{r*.2}" fill="none" stroke="{F.L}" stroke-width="4"/><ellipse cx="{bx}" cy="752" rx="{r*.5}" ry="{r*.1}" fill="none" stroke="{F.L}" stroke-width="3"/>')
        o.append(l(f'M{bx-14} 738 q-8 -20 -20 -26 M{bx+14} 738 q8 -20 20 -26', 1.5))
        x, y = bx, 742
    M["mem_skip"] = o
    for name, parts in M.items():
        if not only or name in only:
            shoot(name, '<body style="margin:0">' + svg(parts, 1600, 900), 1600, 900, OUT / "memory" / f"{name}.png", True)
    F.color_art()


def _frame(inner):
    """영정 액자(300x392): 짙은 나무 테, 흑백 사진, 위 두 모서리 검은 띠."""
    return ('<body style="margin:0">' + svg(['<defs><linearGradient id="wood" x2="1" y2="1"><stop offset="0" stop-color="#6e5140"/><stop offset=".5" stop-color="#4b362b"/><stop offset="1" stop-color="#382820"/></linearGradient><filter id="gray"><feColorMatrix type="matrix" values=".36 .56 .10 0 .02 .35 .55 .10 0 .01 .33 .53 .10 0 0 0 0 0 1 0"/></filter></defs>',
        '<rect width="300" height="392" rx="3" fill="url(#wood)"/><rect x="18" y="18" width="264" height="356" fill="#efeae0"/>',
        f'<svg x="24" y="24" width="252" height="344" viewBox="0 0 252 344"><g filter="url(#gray)">{inner}</g></svg>',
        '<path d="M2 2 H298 V390 H2 Z" fill="none" stroke="#8d6b56" stroke-width="2" opacity=".6"/><path d="M0 0 H86 L0 86 Z M300 0 H214 L300 86 Z" fill="#191719"/><path d="M70 0 L0 70 M230 0 L300 70" stroke="#3a3538" stroke-width="3"/>'], 300, 392))


def portraits():
    """1-2·7-8 영정사진. 하윤 사진은 할아버지가 찍어 준 웃는 얼굴(그림 담당의 1-5 컷신 그림에서 오려 온다)."""
    shoot("prop_portrait_grandpa", _frame('<rect width="252" height="344" fill="#d9d3c6"/><circle cx="126" cy="130" r="170" fill="#ece7db"/>' + g(front(), -2, 24, 0.61)), 300, 392, OUT / "prop" / "prop_portrait_grandpa.png")
    src = ART / "cut" / "cut_map.png"
    crop = TMP / "hayun_photo.png"
    x, y, w = 668, 436, 232
    Image.open(src).convert("RGB").crop((x, y, x + w, y + int(w * 344 / 252))).resize((504, 688), Image.LANCZOS).save(crop)
    shoot("prop_portrait_hayun", _frame(f'<image href="file://{crop}" width="252" height="344"/>'), 300, 392, OUT / "prop" / "prop_portrait_hayun.png")


def bracelet():
    """하윤 손목의 흰 병원 팔찌(임시 조각). 소맷부리 바로 아래로 살짝 보인다.
    그림 담당의 PSB에 '팔찌' 레이어가 들어오면 psd_split.py가 같은 이름으로 덮어쓴다."""
    d = ART / "char" / "hayun"
    x, y, w, h = 122, 385, 42, 26
    band = p('M7 5 L38 13 L36 22.5 L5 15 Z', '#fdfdff', w=1.3) + n('M5.6 12 L36.4 20 L36 22 L5.2 14.6 Z', '#d5dce8') + l('M14 9.6 L22 11.6', 1, '#8b96ab')
    shoot("char_hayun_bracelet", '<body style="margin:0">' + svg([band], w, h), w, h, d / "char_hayun_bracelet.png", True)
    path = d / "char_hayun.json"
    meta = json.loads(path.read_text())
    meta["parts"]["bracelet"] = {"x": x, "y": y, "w": w, "h": h, "z": meta["parts"]["hand"]["z"] + 0.5}
    path.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")


JOBS = {"bracelet": bracelet, "grandpa": grandpa, "cut_bracelet": cut_bracelet, "album": album, "memories": memories, "portraits": portraits}

if __name__ == "__main__":
    for job in sys.argv[1:] or JOBS:
        JOBS[job]()
