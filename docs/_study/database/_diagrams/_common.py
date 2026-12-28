"""database 스터디 다이어그램 공통 헬퍼 (matplotlib → 라이트/다크 PNG 2벌).

사용법:
    from _common import diagram

    def draw(d):
        P = d.P
        d.box(2, 2, 24, 8, P["blue"])
        d.text(14, 6, "Retrieval\n(scrape manager)")
        d.arrow(26, 6, 34, 6, color=P["accent"])

    diagram("05-core-components", draw, w=12, h=6, ymax=40)

diagram()이 라이트/다크 팔레트로 각각 렌더링해
{name}-light.png / {name}-dark.png 두 장을 저장한다.

스타일 원칙 (가벼운 보조 그림):
- 그림에는 구조(노드·그룹·화살표·라벨)만 담는다. 설명은 본문 몫이다.
- 대제목·부제·하단 요약 문장을 넣지 않는다.
- 범례는 색이 정보를 담을 때만 최소로.
- figsize는 내용 크기에 맞춘다 (기본 12×6, 복잡하면 14×8 정도까지).
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import Ellipse, FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D  # noqa: F401 (re-export)


def set_korean_font():
    avail = {f.name for f in fm.fontManager.ttflist}
    for name in ("AppleSDGothicNeo", "Apple SD Gothic Neo", "AppleGothic",
                 "NanumGothic", "Malgun Gothic", "Noto Sans CJK KR"):
        if name in avail:
            plt.rcParams["font.family"] = name
            break
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["text.parse_math"] = False  # "$6$솔트$해시"의 $를 수식으로 읽지 않게 한다


PALETTES = {
    "dark": {
        "bg": "#0f1216",
        "text": "#e6e8eb",
        "dim": "#9aa2ab",
        "accent": "#4fd1c5",
        "edge": "#5b6570",
        "blue": "#2e4a5a",
        "green": "#3a5a3f",
        "brown": "#5a4638",
        "purple": "#4a3d63",
        "gray": "#26313a",
        "chip": "#1b232a",     # 그룹 박스 안 작은 칩
        "orange": "#e0a86b",   # 보조 화살표·라벨
        "violet": "#b9a3e0",   # 보조 화살표·라벨
    },
    "light": {
        "bg": "#ffffff",
        "text": "#24292f",
        "dim": "#57606a",
        "accent": "#0f766e",
        "edge": "#8c959f",
        "blue": "#dbe9f6",
        "green": "#dcefdc",
        "brown": "#f3e8d9",
        "purple": "#e8e2f4",
        "gray": "#eef1f4",
        "chip": "#f6f8fa",
        "orange": "#c2620a",
        "violet": "#7c5cbf",
    },
}

OUT_DIR = os.path.abspath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "..", "..", ".vuepress", "public", "images", "study-database"))


class _Ctx:
    """draw 콜백에 넘겨주는 그리기 컨텍스트."""

    def __init__(self, fig, ax, P):
        self.fig = fig
        self.ax = ax
        self.P = P

    def box(self, x, y, w, h, fc, ec=None, lw=1.4, r=0.03, alpha=1.0):
        self.ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle=f"round,pad=0.02,rounding_size={r*20}",
            linewidth=lw, edgecolor=ec or self.P["edge"], facecolor=fc,
            alpha=alpha, mutation_aspect=1))

    def text(self, x, y, s, size=11, color=None, weight="normal",
             ha="center", va="center", style="normal"):
        self.ax.text(x, y, s, fontsize=size, color=color or self.P["text"],
                     fontweight=weight, ha=ha, va=va, style=style, zorder=5)

    def arrow(self, x1, y1, x2, y2, color=None, lw=1.8, style="-|>",
              rad=0.0, ls="-"):
        self.ax.add_patch(FancyArrowPatch(
            (x1, y1), (x2, y2), arrowstyle=style, mutation_scale=14,
            linewidth=lw, color=color or self.P["accent"],
            connectionstyle=f"arc3,rad={rad}", linestyle=ls, zorder=4))

    def path(self, points, color=None, lw=1.8, ls="-", head=True):
        """점을 차례로 잇는 꺾은 화살표. 화살촉은 마지막 토막에만 붙는다."""
        color = color or self.P["accent"]
        if len(points) > 2:
            self.ax.plot(*zip(*points[:-1]), color=color, lw=lw, ls=ls, zorder=4,
                         solid_joinstyle="miter", solid_capstyle="projecting")
        self.ax.add_patch(FancyArrowPatch(
            points[-2], points[-1], arrowstyle="-|>" if head else "-", mutation_scale=14,
            linewidth=lw, color=color, linestyle=ls, shrinkA=0, shrinkB=2 if head else 0, zorder=4))

    def xor(self, x, y, r=1.4):
        """XOR 기호(동그라미 안의 더하기). 축의 비율이 달라도 동그랗게 나온다."""
        fw, fh = self.fig.get_size_inches()
        (x0, x1), (y0, y1) = self.ax.get_xlim(), self.ax.get_ylim()
        ry = r * (fw / (x1 - x0)) / (fh / (y1 - y0))
        ink = self.P["text"]
        self.ax.add_patch(Ellipse((x, y), 2 * r, 2 * ry, facecolor=self.P["bg"], edgecolor=ink, lw=1.4, zorder=6))
        self.ax.plot([x - r, x + r], [y, y], color=ink, lw=1.4, zorder=7)
        self.ax.plot([x, x], [y - ry, y + ry], color=ink, lw=1.4, zorder=7)

    def chart(self, xlabel="", ylabel="", rect=(0.075, 0.135, 0.825, 0.80), xlim=None, ylim=None,
              xticks=None, yticks=None, grid=False):
        """차트를 그릴 축을 만들어 돌려준다. 글자 크기와 축의 색이 장마다 같아진다.

        ax = d.chart("큰비가 그친 뒤 지난 날(일)", "토양 수분 함량(%)", ylim=(12, 36))
        ax.plot(x, y, color=d.P["accent"], lw=2.4)
        색은 accent, orange, violet의 순서로 셋까지. 이름은 범례 대신 선 끝이나 막대 곁에 ax.text로 적는다.
        rect는 그림 안에서 축이 차지할 자리(왼쪽, 아래, 너비, 높이)다. yticks=[]를 주면 세로축을 없앤다.
        """
        P = self.P
        ax = self.fig.add_axes(rect)
        ax.set_facecolor(P["bg"])
        if xlim: ax.set_xlim(*xlim)
        if ylim: ax.set_ylim(*ylim)
        if xticks is not None: ax.set_xticks(xticks)
        if yticks is not None: ax.set_yticks(yticks)
        ax.tick_params(colors=P["dim"], labelsize=10.5, length=3)
        ax.set_xlabel(xlabel, color=P["dim"], fontsize=11)
        ax.set_ylabel(ylabel, color=P["dim"], fontsize=11)
        bare = yticks is not None and len(yticks) == 0
        for side in ("top", "right") + (("left",) if bare else ()):
            ax.spines[side].set_visible(False)
        for side in ("bottom",) if bare else ("left", "bottom"):
            ax.spines[side].set_color(P["edge"])
        if grid:
            ax.grid(axis="y", color=P["edge"], lw=0.6, alpha=0.35, zorder=0)
            ax.set_axisbelow(True)
        return ax

    def legend(self, handles, loc="lower left", anchor=(0.005, 0.005), fontsize=8.5):
        self.ax.legend(handles=handles, loc=loc, bbox_to_anchor=anchor,
                       fontsize=fontsize, framealpha=0.0,
                       labelcolor=self.P["dim"])


def diagram(name, draw, w=12, h=6, xmax=100, ymax=50):
    """라이트/다크 두 벌을 렌더링해 {name}-light.png / {name}-dark.png 저장."""
    set_korean_font()
    os.makedirs(OUT_DIR, exist_ok=True)
    for theme, P in PALETTES.items():
        fig, ax = plt.subplots(figsize=(w, h))
        fig.patch.set_facecolor(P["bg"])
        ax.set_facecolor(P["bg"])
        ax.set_xlim(0, xmax)
        ax.set_ylim(0, ymax)
        ax.axis("off")
        draw(_Ctx(fig, ax, P))
        plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
        out = os.path.join(OUT_DIR, f"{name}-{theme}.png")
        fig.savefig(out, dpi=170, facecolor=P["bg"])
        plt.close(fig)
        print("saved", out)


# ---------------------------------------------------------------- 시퀀스 그림
#
#     from _common import sequence, msg, ret, act, note, phase
#
#     sequence("06-code-flow", [
#         ("u", "브라우저\n(민지)", "gray"),
#         ("c", "수확일지 서버\n(클라이언트)", "blue"),
#         ("a", "새싹농장 인가 서버", "purple"),
#     ], [
#         msg("u", "c", "새싹농장 연결 누름"),
#         ret("c", "u", "302 /authorize로 보냄"),
#         act("a", "로그인과 동의를 확인"),
#         note("c", "a", "여기부터 브라우저를 거치지 않는다"),
#         phase("한 시간 뒤"),
#     ])
#
# 단계마다 번호가 붙으므로 본문에서 "3번에서"처럼 가리킬 수 있다. 높이는 알아서 정해진다.

def msg(a, b, label, color=None):
    """a가 b에게 보내는 요청(실선)."""
    return ("msg", a, b, label, color, "-")


def ret(a, b, label, color=None):
    """a가 b에게 돌려주는 응답(점선)."""
    return ("msg", a, b, label, color, "--")


def act(a, label, color="gray"):
    """a가 혼자 하는 일(세로줄 위의 상자)."""
    return ("act", a, label, color)


def note(a, b, label):
    """a부터 b까지 걸친 설명. 번호를 붙이지 않는다."""
    return ("note", a, b, label)


def phase(label):
    """시간이나 장면이 바뀌는 자리."""
    return ("phase", label)


def _text_units(s, size, w):
    """글자 폭을 x축 단위(폭 전체가 100)로 어림한다."""
    def em(ch):
        return 1.0 if ord(ch) > 0x2E7F else 0.56
    widest = max(sum(em(c) for c in line) for line in s.split("\n"))
    return widest * size / 72 / w * 100


def sequence(name, actors, steps, w=9.5, size=10.5, number=True):
    """순서도를 그린다. y축 한 단위는 0.1인치다."""
    line_h = size / 72 * 10 * 1.35
    head_lines = max(label.count("\n") + 1 for _, label, _ in actors)
    head_h = head_lines * line_h + 1.6
    n = len(actors)
    heads = [_text_units(label, size, w) + 4 for _, label, _ in actors]
    left, right = max(heads[0] / 2 + 1, 7), 100 - max(heads[-1] / 2 + 1, 7)
    xs = {key: left + (right - left) * i / (n - 1) for i, (key, _, _) in enumerate(actors)}

    for s in steps:
        if s[0] == "msg":
            gap, need = abs(xs[s[1]] - xs[s[2]]), _text_units(s[3], size, w)
            if need > gap - 3:
                print(f"  라벨이 칸보다 넓다({need:.0f} > {gap - 3:.0f}). 줄을 나누거나 줄인다: {s[3]!r}")

    rows = []
    for s in steps:
        lines = s[-1 if s[0] == "phase" else (2 if s[0] == "act" else 3)].count("\n") + 1
        rows.append({
            "msg": lines * line_h + 2.0,
            "act": lines * line_h + 2.6,
            "note": lines * line_h + 2.4,
            "phase": line_h + 2.4,
        }[s[0]])
    total = head_h + sum(rows) + 3.2

    def draw(d):
        P, ax = d.P, d.ax
        top = total - 0.8
        for (key, label, color), hw in zip(actors, heads):
            d.box(xs[key] - hw / 2, top - head_h, hw, head_h, P[color])
            d.text(xs[key], top - head_h / 2, label, size=size)
            ax.plot([xs[key]] * 2, [0.6, top - head_h], color=P["edge"], lw=1.0,
                    ls=(0, (4, 4)), zorder=1)
        y, count = top - head_h - 0.6, 0

        def badge(x, yy):
            ax.text(x, yy, str(count), fontsize=size - 2.5, color=P["bg"], ha="center",
                    va="center", zorder=8, fontweight="bold",
                    bbox=dict(boxstyle="circle,pad=0.28", fc=P["accent"], ec="none"))

        for s, h in zip(steps, rows):
            y -= h
            kind = s[0]
            if kind in ("msg", "act") and number:
                count += 1
            if kind == "msg":
                _, a, b, label, color, ls = s
                x1, x2 = xs[a], xs[b]
                sign = 1 if x2 > x1 else -1
                d.arrow(x1, y + 0.7, x2, y + 0.7, color=P[color] if color else None,
                        ls=ls, lw=1.6)
                ax.text((x1 + x2) / 2 + sign * 0.6, y + 1.35, label, fontsize=size, color=P["text"],
                        ha="center", va="bottom", zorder=6, linespacing=1.25,
                        bbox=dict(boxstyle="square,pad=0.12", fc=P["bg"], ec="none"))
                if number:
                    badge(x1, y + 0.7)
            elif kind == "act":
                _, a, label, color = s
                bw = _text_units(label, size, w) + 4
                x0 = min(max(xs[a] - bw / 2, 0.5), 99.5 - bw)
                d.ax.add_patch(FancyBboxPatch(
                    (x0, y + 0.7), bw, h - 1.4, boxstyle="round,pad=0.02,rounding_size=0.5",
                    linewidth=1.2, edgecolor=P["edge"], facecolor=P[color], zorder=5))
                ax.text(x0 + bw / 2, y + h / 2, label, fontsize=size, color=P["text"],
                        ha="center", va="center", zorder=6, linespacing=1.25)
                if number:
                    badge(x0, y + h / 2)
            elif kind == "note":
                _, a, b, label = s
                lo, hi = sorted((xs[a], xs[b]))
                bw = max(hi - lo + 6, _text_units(label, size - 0.5, w) + 4)
                x0 = min(max((lo + hi) / 2 - bw / 2, 0.5), 99.5 - bw)
                d.ax.add_patch(FancyBboxPatch(
                    (x0, y + 0.6), bw, h - 1.2, boxstyle="round,pad=0.02,rounding_size=0.3",
                    linewidth=1.0, edgecolor=P["edge"], facecolor=P["chip"], zorder=5))
                ax.text(x0 + bw / 2, y + h / 2, label, fontsize=size - 0.5, color=P["text"],
                        ha="center", va="center", zorder=6, linespacing=1.25)
            else:
                mid = y + h / 2
                ax.plot([1, 99], [mid, mid], color=P["edge"], lw=1.0, ls=":", zorder=1)
                ax.text(50, mid, s[1], fontsize=size - 0.5, color=P["dim"], ha="center",
                        va="center", zorder=6,
                        bbox=dict(boxstyle="square,pad=0.3", fc=P["bg"], ec="none"))

    diagram(name, draw, w=w, h=total / 10, ymax=total)


# ---------------------------------------------------------------- 헤더와 비트의 칸
#
#     from _common import fields
#
#     fields("45-udp-header", [
#         [("출발지 포트", 16), ("목적지 포트", 16, "accent")],
#         [("길이", 16), ("체크섬", 16)],
#     ])
#
# 한 줄이 32비트다. 칸은 (이름, 비트 수)이고, 셋째 값으로 색을 준다. "accent"는 테두리를 굵게 칠해
# 본문에서 다룰 칸을 드러낸다. 비트로 셀 수 없는 것(프레임의 바이트)은 bits에 전체를 주고 ruler=False로 끈다.

def fields(name, rows, bits=32, w=10, size=10.5, marks=None, ruler=True, tall=None, side=None):
    """tall={줄 번호: 배수}는 여러 줄에 걸친 칸(IPv6 주소)의 높이, side는 줄마다 왼쪽에 적을 말이다."""
    tall, unit = tall or {}, 5.2
    left = max((_text_units(s, size - 1, w) for s in side), default=0) + 2.5 if side else 1.0
    span = 99 - left
    heights = [unit * tall.get(i, 1) for i in range(len(rows))]
    top = 4.2 if ruler else 0.8
    total = sum(heights) + top + 0.8
    marks = marks if marks is not None else [m for m in (0, 4, 8, 16, 24, bits - 1) if m < bits]

    def at(bit):
        return left + span * bit / bits

    for row in rows:
        used = sum(f[1] for f in row)
        if used != bits:
            print(f"  한 줄이 {bits}가 아니라 {used}다: {[f[0] for f in row]}")
        for f in row:
            need, gap = _text_units(f[0], size, w), span * f[1] / bits
            if need > gap - 0.6:
                print(f"  이름이 칸보다 넓다({need:.0f} > {gap:.0f}). 줄을 나누거나 줄인다: {f[0]!r}")

    def draw(d):
        P, ax = d.P, d.ax
        if ruler:
            for m in marks:
                ax.text(at(m + 0.5), total - 2.2, str(m), fontsize=size - 2, color=P["dim"], ha="center", va="center")
        y = total - top
        for i, (row, h) in enumerate(zip(rows, heights)):
            y -= h
            if side:
                ax.text(left - 1.2, y + h / 2, side[i], fontsize=size - 1, color=P["dim"], ha="right", va="center")
            bit = 0
            for label, n, *color in row:
                color = color[0] if color else "blue"
                hot = color == "accent"
                ax.add_patch(plt.Rectangle(
                    (at(bit), y), span * n / bits, h, facecolor=P["blue" if hot else color],
                    edgecolor=P["accent" if hot else "edge"], lw=2.4 if hot else 1.2, zorder=4 if hot else 3))
                ax.text(at(bit + n / 2), y + h / 2, label, fontsize=size, color=P["text"], ha="center",
                        va="center", zorder=5, linespacing=1.2)
                bit += n

    diagram(name, draw, w=w, h=total * w / 100, ymax=total)


# ---------------------------------------------------------------- 테이블의 행
#
#     from _common import diagram, table, badge
#
#     def draw(d):
#         ys = table(d, 1, 26, "orders", ("id", "member_id"), [("20418", "1042"), ("20417", "1044")], (9, 12))
#         d.arrow(22, ys[0], 39.7, ys[1])
#         badge(d, 23, ys[0], 1)
#
#     diagram("17-inner-pairs", draw, w=10, h=2.95, xmax=100, ymax=29.5)   # 축 한 단위가 0.1인치가 되게 잡는다

ROW_H = 3.5  # 행 높이


def cell(d, x, y, w, s, fc, color=None, size=10, ls="-"):
    """칸 하나. (x, y)는 왼쪽 아래다."""
    from matplotlib.patches import Rectangle
    d.ax.add_patch(Rectangle((x, y), w, ROW_H, facecolor=fc, edgecolor=d.P["edge"], linewidth=1.0, linestyle=ls, zorder=2))
    d.text(x + w / 2, y + ROW_H / 2 - 0.1, s, size=size, color=color)


def table(d, x, top, title, head, rows, widths, dim=(), fill="blue", marks=None):
    """제목과 머리칸과 행을 그리고, 행마다 가운데 y를 돌려준다.

    dim에 든 행은 흐리게 그린다. marks={(행, 열): "orange"}는 그 칸의 바탕을 바꾼다. 번호는 0부터 센다.
    """
    P = d.P
    if title:
        d.text(x, top + 1.4, title, size=10.5, ha="left")
    y = top - ROW_H
    for r, row in enumerate([head] + list(rows)):
        cx = x
        for c, (w, s) in enumerate(zip(widths, row)):
            if r == 0:
                cell(d, cx, y, w, s, P["gray"], size=9.5)
            elif r - 1 in dim:
                cell(d, cx, y, w, s, P["bg"], color=P["dim"])
            else:
                cell(d, cx, y, w, s, P[(marks or {}).get((r - 1, c), fill)])
            cx += w
        y -= ROW_H
    return [top - ROW_H * (i + 1.5) for i in range(len(rows))]


def badge(d, x, y, n):
    """동그라미 번호. 본문이 "3번 화살표"처럼 가리킬 때 쓴다."""
    d.ax.text(x, y, str(n), fontsize=8.5, color=d.P["bg"], ha="center", va="center", zorder=8,
              fontweight="bold", bbox=dict(boxstyle="circle,pad=0.28", fc=d.P["accent"], ec="none"))
