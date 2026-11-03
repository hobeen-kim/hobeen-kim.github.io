"""20장 그림: InnoDB 레코드 락, 갭 락, 넥스트 키 락.
기본 키 인덱스에 10, 20, 30이 있을 때 조건별 FOR UPDATE가 잠그는 범위.
MySQL 8.4.13 REPEATABLE READ에서 performance_schema.data_locks로 본 결과를 그대로 옮겼다."""
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from _common import diagram

# 인덱스 레코드 위치(x)와 이름
RECS = [(46, "10"), (60, "20"), (74, "30"), (89, "sup")]
RW, RH = 6, 4.6
SUP_W = 9  # supremum 상자 폭
LEFT = 35  # 맨 앞 갭이 시작하는 x


def gaps():
    """(갭 시작 x, 끝 x, 이름) 목록. 이름은 그 갭 바로 뒤 레코드."""
    out, prev = [], LEFT
    for x, name in RECS:
        half = (SUP_W if name == "sup" else RW) / 2
        out.append((prev, x - half, name))
        prev = x + half
    return out


def row(d, y, cond, locked_recs, locked_gaps, note):
    P = d.P
    d.text(2, y, cond, size=10.5, ha="left")
    d.text(2, y - 3.3, note, size=9.5, color=P["dim"], ha="left")
    for gx1, gx2, name in gaps():
        if name in locked_gaps:
            d.ax.plot([gx1 + 0.4, gx2 - 0.4], [y, y], color=P["orange"], lw=7,
                      solid_capstyle="butt", zorder=2)
        else:
            d.ax.plot([gx1, gx2], [y, y], color=P["edge"], lw=1.2, zorder=2)
    for x, name in RECS:
        on = name in locked_recs
        bw = SUP_W if name == "sup" else RW
        d.box(x - bw / 2, y - RH / 2, bw, RH, P["brown"] if on else P["gray"],
              ec=P["orange"] if on else P["edge"], lw=2.2 if on else 1.2)
        d.text(x, y, "supremum" if name == "sup" else name, size=10 if name != "sup" else 8.5,
               color=P["text"] if on else P["dim"])


def draw(d):
    P = d.P
    d.text(2, 47.2, "WHERE 조건 (FOR UPDATE)", size=10, color=P["dim"], ha="left")
    d.text(61.5, 47.2, "기본 키 인덱스의 레코드와 갭", size=10, color=P["dim"])
    row(d, 40.5, "id = 20", {"20"}, set(),
        "레코드 락: 20")
    row(d, 31.5, "id = 25 (없는 값)", set(), {"30"},
        "갭 락: 20과 30 사이")
    row(d, 22.5, "id BETWEEN 15 AND 25", {"20"}, {"20", "30"},
        "넥스트 키 락 (10, 20] + 갭 락 (20, 30)")
    row(d, 13.5, "id > 25", {"30", "sup"}, {"30", "sup"},
        "넥스트 키 락 (20, 30] + (30, +∞)")
    row(d, 4.5, "c = 'b' (인덱스 없음)", {"10", "20", "30", "sup"}, {"10", "20", "30", "sup"},
        "모든 레코드와 모든 갭")
    d.legend([
        Patch(facecolor=P["brown"], edgecolor=P["orange"], lw=2, label="잠긴 레코드"),
        Line2D([0], [0], color=P["orange"], lw=6, label="잠긴 갭"),
    ], loc="upper right", anchor=(0.995, 0.995), fontsize=9.5)


diagram("20-next-key-lock", draw, w=12, h=6.0, xmax=100, ymax=50)
