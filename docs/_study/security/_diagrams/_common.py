"""security 스터디 다이어그램 공통 헬퍼 (matplotlib → 라이트/다크 PNG 2벌).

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
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D  # noqa: F401 (re-export)


def set_korean_font():
    avail = {f.name for f in fm.fontManager.ttflist}
    for name in ("AppleSDGothicNeo", "Apple SD Gothic Neo", "AppleGothic",
                 "NanumGothic", "Malgun Gothic", "Noto Sans CJK KR"):
        if name in avail:
            plt.rcParams["font.family"] = name
            break
    plt.rcParams["axes.unicode_minus"] = False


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
    "..", "..", "..", ".vuepress", "public", "images", "study-security"))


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
                    linewidth=1.0, edgecolor=P["orange"], facecolor=P["chip"], zorder=5))
                ax.text(x0 + bw / 2, y + h / 2, label, fontsize=size - 0.5, color=P["text"],
                        ha="center", va="center", zorder=6, linespacing=1.25)
            else:
                mid = y + h / 2
                ax.plot([1, 99], [mid, mid], color=P["edge"], lw=1.0, ls=":", zorder=1)
                ax.text(50, mid, s[1], fontsize=size - 0.5, color=P["dim"], ha="center",
                        va="center", zorder=6,
                        bbox=dict(boxstyle="square,pad=0.3", fc=P["bg"], ec="none"))

    diagram(name, draw, w=w, h=total / 10, ymax=total)


# ---------------------------------------------------------------- 공격 사슬 그림
#
#     from _common import chain
#
#     chain("09-capital-one", [
#         ("들어온다", "잘못 설정된 웹 방화벽이\n요청을 대신 보낸다", "입력 주소 검사"),
#         ("권한을 얻는다", "메타데이터 서비스에서\n임시 키를 받는다", "IMDSv2"),
#         ("빼낸다", "저장소의 파일을\n목록째 내려받는다", "권한 줄이기\n이상 조회 알림"),
#     ])
#
# 위 줄은 공격이 나아간 단계, 아래 줄은 그 단계를 끊는 방지책이다. 방지책이 없는 단계는 None으로 둔다.
# 단계 이름은 스터디 전체에서 같은 말을 쓴다(집필 지침의 "공격 사슬"). 다섯 단계까지다.

def chain(name, stages, w=11, size=10.2):
    """공격이 나아간 단계와 단계마다 끊을 수 있던 자리를 그린다."""
    n = len(stages)
    line_h = size / 72 * 10 * 1.35
    lines = lambda s: s.count("\n") + 1 if s else 0
    step_h = max(lines(s[1]) for s in stages) * line_h + 2.6
    cut_h = max([lines(s[2]) for s in stages] + [0]) * line_h + 2.2
    gap = 2.6
    bw = (97 - gap * (n - 1)) / n
    for title, body, cut in stages:
        for s in (body, cut):
            if s and _text_units(s, size, w) > bw - 1.5:
                print(f"  글이 상자보다 넓다. 줄을 나눈다: {s!r}")
    total = 3.6 + step_h + 3.4 + cut_h + 1.4

    def draw(d):
        P, ax = d.P, d.ax
        top = total - 3.4
        for i, (title, body, cut) in enumerate(stages):
            x = 1.5 + i * (bw + gap)
            cx = x + bw / 2
            d.text(cx, total - 1.7, title, size=size + 0.6, weight="bold")
            d.box(x, top - step_h, bw, step_h, P["brown"])
            d.text(cx, top - step_h / 2, body, size=size)
            if i < n - 1:
                d.arrow(x + bw + 0.2, top - step_h / 2, x + bw + gap - 0.2, top - step_h / 2,
                        color=P["orange"])
            if cut:
                y = 1.2
                ax.plot([cx, cx], [y + cut_h, top - step_h], color=P["accent"], lw=1.6, zorder=2)
                d.box(x + 0.6, y, bw - 1.2, cut_h, P["bg"], ec=P["accent"], lw=1.7)
                d.text(cx, y + cut_h / 2, cut, size=size - 0.4)

    diagram(name, draw, w=w, h=total / 10, ymax=total)
