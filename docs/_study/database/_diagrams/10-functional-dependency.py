"""10장 3절 함수 종속: 학생수강 테이블의 완전, 부분, 이행 함수 종속을 화살표로 그린다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram


def cell(d, x, y, w, h, s, fc=None, ec=None, lw=1.0, color=None, size=10,
         weight="normal", ls="-", strike=False):
    """표의 칸 하나. (x, y)는 왼쪽 아래 모서리."""
    P = d.P
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc or P["bg"],
                             edgecolor=ec or P["edge"], linewidth=lw,
                             linestyle=ls, zorder=2))
    if s:
        d.text(x + w / 2, y + h / 2, s, size=size, color=color, weight=weight)
    if strike:
        d.ax.plot([x + 0.8, x + w - 0.8], [y + h / 2, y + h / 2],
                  color=P["dim"], lw=1.1, zorder=6)


def grid(d, x, top, cols, widths, rows, rh=3.8, hh=5.6, name=None, tags=None,
         style=None, size=10):
    """표 하나를 그린다.

    top   : 머리칸 윗변의 y
    tags  : {열 번호: "PK" | "FK" | "PK, FK"} 머리칸 둘째 줄에 작게 쓴다
    style : style(i, j) -> dict(fc, ec, lw, color, weight, ls, strike), i=-1은 머리칸
    반환  : (열 경계 x 목록, 행 아래변 y 목록(머리칸 포함))
    """
    P = d.P
    tags = tags or {}
    xs = [x]
    for w in widths:
        xs.append(xs[-1] + w)
    if name:
        d.text(x, top + 1.9, name, size=size + 0.5, weight="bold", ha="left")
    ys = [top - hh]
    for j, c in enumerate(cols):
        tag = tags.get(j)
        fc = P["gray"]
        if tag and "PK" in tag:
            fc = P["blue"]
        elif tag == "FK":
            fc = P["purple"]
        st = {"fc": fc}
        if style:
            st.update(style(-1, j) or {})
        cell(d, xs[j], top - hh, widths[j], hh, None, fc=st.get("fc"),
             ec=st.get("ec"), lw=st.get("lw", 1.0), ls=st.get("ls", "-"))
        cx = (xs[j] + xs[j + 1]) / 2
        if tag:
            d.text(cx, top - hh * 0.36, c, size=size, weight="bold")
            d.text(cx, top - hh * 0.78, tag, size=size - 2.2, color=P["dim"])
        else:
            d.text(cx, top - hh / 2, c, size=size, weight="bold")
    y = top - hh
    for i, r in enumerate(rows):
        y -= rh
        for j, v in enumerate(r):
            st = {}
            if style:
                st.update(style(i, j) or {})
            cell(d, xs[j], y, widths[j], rh, v, size=size, **st)
        ys.append(y)
    return xs, ys


def poly(d, pts, color, lw=1.8, ls="-"):
    """꺾은선을 긋고 마지막 구간에 화살촉을 단다."""
    xs = [p[0] for p in pts[:-1]]
    ys = [p[1] for p in pts[:-1]]
    d.ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=4,
              solid_capstyle="round")
    d.arrow(pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], color=color,
            lw=lw, ls=ls)


def draw(d):
    P = d.P
    names = ["학번", "과목코드", "성적", "학생명", "학과", "학과사무실"]
    bw, gap, x0, y0, bh = 12.5, 2.0, 6.0, 15.5, 6.0
    cx = {}
    for i, n in enumerate(names):
        x = x0 + i * (bw + gap)
        pk = n in ("학번", "과목코드")
        cell(d, x, y0, bw, bh, None, fc=P["blue"] if pk else P["gray"], lw=1.2)
        if pk:
            d.text(x + bw / 2, y0 + bh * 0.62, n, size=10.5, weight="bold")
            d.text(x + bw / 2, y0 + bh * 0.24, "PK", size=8, color=P["dim"])
        else:
            d.text(x + bw / 2, y0 + bh / 2, n, size=10.5, weight="bold")
        cx[n] = x + bw / 2
    top, bot = y0 + bh + 0.3, y0 - 0.3
    # 완전 함수 종속: (학번, 과목코드) -> 성적
    a = P["accent"]
    d.ax.plot([cx["학번"], cx["학번"], cx["과목코드"], cx["과목코드"]],
              [top, top + 2.2, top + 2.2, top], color=a, lw=1.8, zorder=4)
    mid = (cx["학번"] + cx["과목코드"]) / 2
    poly(d, [(mid, top + 2.2), (mid, top + 6.0), (cx["성적"], top + 6.0),
             (cx["성적"], top)], a)
    d.text(mid + 2.0, top + 7.4, "완전 함수 종속", size=10, color=a, ha="left",
           weight="bold")
    # 이행 함수 종속: 학과 -> 학과사무실
    v = P["violet"]
    poly(d, [(cx["학과"], top), (cx["학과"], top + 4.0),
             (cx["학과사무실"], top + 4.0), (cx["학과사무실"], top)], v)
    d.text((cx["학과"] + cx["학과사무실"]) / 2, top + 5.4, "이행 함수 종속",
           size=10, color=v, weight="bold")
    # 부분 함수 종속: 학번 -> 학생명, 학과 (안쪽부터)
    o = P["orange"]
    poly(d, [(cx["학번"] + 2.0, bot), (cx["학번"] + 2.0, bot - 3.0),
             (cx["학생명"], bot - 3.0), (cx["학생명"], bot)], o)
    poly(d, [(cx["학번"], bot), (cx["학번"], bot - 6.0),
             (cx["학과"], bot - 6.0), (cx["학과"], bot)], o)
    d.text(cx["성적"] - 4.0, bot - 4.5, "부분 함수 종속", size=10, color=o,
           weight="bold")
    # 학번 -> 학과사무실 (학과를 거쳐 성립)
    poly(d, [(cx["학번"] - 2.0, bot), (cx["학번"] - 2.0, bot - 9.5),
             (cx["학과사무실"], bot - 9.5), (cx["학과사무실"], bot)], v, ls="--",
         lw=1.5)
    d.text(cx["학생명"], bot - 11.2, "학번 → 학과사무실 (학과를 거쳐 성립)",
           size=9.5, color=v)


diagram("10-functional-dependency", draw, w=12, h=3.84, xmax=100, ymax=32)
