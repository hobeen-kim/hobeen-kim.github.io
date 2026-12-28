"""4장 2절: member 하나를 외부, 개념, 내부의 세 단계로 본 모습과 그 사이의 사상 (light/dark PNG)."""
from _common import ROW_H, cell, diagram

COLS = [("id", 8), ("name", 11), ("region", 11), ("email", 14), ("joined_on", 13)]


def strip(d, x, y, cols, fill="blue"):
    """컬럼 이름을 한 줄로 늘어놓고, 이름마다 가운데 x를 돌려준다."""
    mid = {}
    for name, w in cols:
        cell(d, x, y, w, name, d.P[fill])
        mid[name] = x + w / 2
        x += w
    return mid


def draw(d):
    P = d.P
    for y, s in ((38.6, "외부 스키마"), (20.6, "개념 스키마"), (4.6, "내부 스키마")):
        d.text(1, y, s, size=11, ha="left")
    for y, s in ((29.6, "외부/개념 사상"), (12.6, "개념/내부 사상")):
        d.ax.plot([1, 99], [y, y], color=P["edge"], lw=1.0, ls=(0, (2, 3)), zorder=0.5)
        d.ax.text(1, y, s, fontsize=9.5, color=P["accent"], ha="left", va="center", zorder=6,
                  bbox=dict(boxstyle="square,pad=0.25", fc=P["bg"], ec="none"))

    # 외부: 보는 쪽마다 하나씩
    d.box(24, 47, 24, 5, P["gray"], lw=1.0)
    d.text(36, 49.4, "송장 프로그램", size=10)
    d.box(60, 47, 25, 5, P["gray"], lw=1.0)
    d.text(72.5, 49.4, "회원 페이지", size=10)
    a = strip(d, 25, 36.8, [("name", 11), ("region", 11)])
    b = strip(d, 60, 36.8, [("name", 11), ("email", 14)])
    d.arrow(36, 46.6, 36, 40.8, lw=1.6)
    d.arrow(72.5, 46.6, 72.5, 40.8, lw=1.6)

    # 개념: 하나뿐인 전체
    c = strip(d, 24, 18.8, COLS)
    d.text(24, 23.7, "member", size=10, ha="left", color=P["dim"])
    d.box(84, 18.8, 15, ROW_H, P["chip"], lw=1.0)
    d.text(91.5, 20.4, "테이블 다섯 더", size=9)
    for src, name in ((a, "name"), (a, "region"), (b, "name"), (b, "email")):
        d.arrow(src[name], 36.4, c[name] + (1.6 if src is b and name == "name" else 0), 22.8, lw=1.5)

    # 내부: 파일 하나에 든 것
    d.box(24, 1, 57, 7.4, P["chip"], lw=1.0)
    d.text(26, 4.6, "member.ibd", size=10, ha="left")
    cell(d, 41, 2.9, 18, "행 여섯", P["blue"])
    cell(d, 61, 2.9, 18, "email 찾아보기", P["green"])
    d.arrow(52.5, 18.4, 52.5, 9, lw=1.6)


diagram("04-three-schema", draw, w=10, h=5.3, xmax=100, ymax=53)
