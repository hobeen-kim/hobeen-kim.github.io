"""11장: 10만 행 테이블 실험의 단계별 파일 모양 (살아 있는 행 / Dead Tuple / 빈 공간).

한 칸은 테이블 파일의 약 1/16(약 110페이지)이다. PostgreSQL 18.6에서 잰 크기를 라벨로 쓴다.
"""
from _common import diagram

LIVE, DEAD, FREE = "L", "D", "F"
ROWS = [
    ("① 적재 직후", "3544 kB", [LIVE] * 4),
    ("② UPDATE 3번 뒤", "14 MB · Dead Tuple 30만 개", [DEAD] * 12 + [LIVE] * 4),
    ("③ VACUUM 뒤", "14 MB · 빈 공간 74.8%", [FREE] * 12 + [LIVE] * 4),
    ("④ 다시 UPDATE 1번", "14 MB · 빈자리를 다시 씀", [LIVE] * 4 + [FREE] * 8 + [DEAD] * 4),
    ("⑤ VACUUM FULL 뒤", "3544 kB · 새 파일로 다시 씀", [LIVE] * 4),
]


def draw(d):
    P = d.P
    color = {LIVE: P["green"], DEAD: P["brown"], FREE: P["bg"]}
    cw, gap, x0 = 4.6, 0.5, 32
    for i, (label, sub, cells) in enumerate(ROWS):
        y = 50 - i * 10
        d.text(2, y + 4.6, label, size=10.5, weight="bold", ha="left")
        d.text(2, y + 0.9, sub, size=8.8, color=P["dim"], ha="left")
        for j, c in enumerate(cells):
            x = x0 + j * (cw + gap)
            if c == FREE:
                d.box(x, y, cw, 6.4, color[c], ec=P["edge"], lw=1.0)
                d.ax.plot([x + 0.6, x + cw - 0.6], [y + 0.8, y + 5.6],
                          color=P["edge"], lw=0.8, ls=":")
            else:
                d.box(x, y, cw, 6.4, color[c])
        # 파일 끝 표시
        end = x0 + len(cells) * (cw + gap) - gap
        d.ax.plot([end + 0.8, end + 0.8], [y - 0.6, y + 7.0], color=P["accent"], lw=1.6)

    d.text(x0, 58.0, "테이블 파일 (한 칸 = 파일의 약 1/16)", size=9, color=P["dim"], ha="left")

    # 범례
    ly = 1.2
    d.box(32, ly, 3.4, 2.6, P["green"])
    d.text(36.4, ly + 1.3, "살아 있는 행", size=9, ha="left")
    d.box(52, ly, 3.4, 2.6, P["brown"])
    d.text(56.4, ly + 1.3, "Dead Tuple", size=9, ha="left")
    d.box(71, ly, 3.4, 2.6, P["bg"], ec=P["edge"], lw=1.0)
    d.text(75.4, ly + 1.3, "빈 공간(이 테이블 안에서 재사용)", size=9, ha="left")
    d.ax.plot([103, 103], [ly - 0.4, ly + 3.0], color=P["accent"], lw=1.6)
    d.text(104.4, ly + 1.3, "파일 끝", size=9, ha="left")


diagram("11-vacuum-pages", draw, w=12, h=6.2, xmax=120, ymax=62)
