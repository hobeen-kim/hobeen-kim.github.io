"""38장 1절: 이웃한 토큰 넷이 해시 함수를 거쳐 서로 먼 버킷에 적힌다. 토큰과 버킷 번호는 실제 인덱스에서 읽은 것이다."""
from _common import diagram, table

TOKENS = ["3f2493787449…", "3f24c448ce94…", "3f24d48ebeba…", "3f24e07f9e5a…"]
BUCKETS = [("278", "704731414"), ("…", "…"), ("394", "323933578"), ("…", "…"),
           ("506", "2808842746"), ("…", "…"), ("896", "4162916224")]
TO = [2, 0, 6, 4]      # 토큰마다 닿는 버킷의 줄
HOT = 1                # 지금 찾는 토큰


def draw(d):
    P = d.P
    ty = table(d, 1, 27.2, "글자 순서로 이웃한 토큰 넷", ("token",), [(t,) for t in TOKENS], (23,))
    by = table(d, 66, 32.0, "해시 인덱스의 버킷 1,024개", ("버킷", "적힌 해시값"), BUCKETS, (11, 21),
               fill="green", dim=(1, 3, 5))
    d.box(38, 8.6, 13, 19.2, P["gray"])
    d.text(44.5, 18.2, "해시 함수", size=11)
    for i, t in enumerate(TO):
        hot = i == HOT
        color, lw = (None, 2.6) if hot else (P["edge"], 1.3)
        d.arrow(24.4, ty[i], 37.6, ty[i], color=color, lw=lw)
        d.arrow(51.6, ty[i], 65.6, by[t], color=color, lw=lw)
    d.ax.add_patch(_frame(1, ty[HOT] - 1.75, 23, 3.5, P))
    d.ax.add_patch(_frame(66, by[TO[HOT]] - 1.75, 32, 3.5, P))


def _frame(x, y, w, h, P):
    from matplotlib.patches import Rectangle
    return Rectangle((x, y), w, h, facecolor="none", edgecolor=P["accent"], linewidth=2.4, zorder=6)


diagram("38-hash-buckets", draw, w=10, h=3.6, xmax=100, ymax=36)
