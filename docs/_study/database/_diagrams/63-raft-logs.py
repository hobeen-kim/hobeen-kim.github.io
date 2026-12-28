"""63장 4절: 끊긴 동안과 이은 뒤에 다섯 대의 로그에 적힌 것. 임기는 실제로 돌려 본 etcd의 값이다 (light/dark PNG)."""
from _common import ROW_H, cell, diagram

STEP = 5.0            # 서버 한 줄의 간격
TERM, TEXT = 4.6, 15  # 임기 칸과 내용 칸의 폭
ROWS = ["서울 1", "서울 2", "서울 3", "전주 1", "전주 2"]


def entry(d, x, y, term, text, fc, ls="-", color=None):
    cell(d, x, y, TERM, str(term), d.P["gray"], size=10, ls=ls)
    cell(d, x + TERM, y, TEXT, text, fc, size=10, ls=ls, color=color)


def panel(d, x, title, joined):
    P = d.P
    d.text(x + 14 + TERM + TEXT, 35.0, title, size=11.5)
    for r, name in enumerate(ROWS):
        y = 26 - STEP * r - (0 if joined or r < 3 else 3.4)
        d.text(x + 12.4, y + ROW_H / 2, name, size=10.5, ha="right")
        entry(d, x + 14, y, 3, "재고 40판", P["brown"])
        if joined or r < 3:
            entry(d, x + 14 + TERM + TEXT, y, 4, "초록 30판", P["brown"])
        else:
            entry(d, x + 14 + TERM + TEXT, y, 3, "민지 30판", P["bg"], ls="--", color=P["orange"])
    if not joined:
        y = 26 - STEP * 2 - 2.0
        d.ax.plot([x + 2, x + 53], [y, y], color=P["orange"], lw=1.8, ls=(0, (4, 3)))


def draw(d):
    panel(d, 0, "끊긴 동안", False)
    panel(d, 56, "다시 이은 뒤", True)
    P = d.P
    # 리더 표시와 칸의 이름
    for x, r, name in ((0, 0, "새 리더"), (0, 3, "옛 리더"), (56, 0, "리더")):
        y = 26 - STEP * r - (3.4 if r > 2 else 0)
        d.text(x + 6.8, y + ROW_H / 2, name, size=9.5, ha="right", color=P["accent"] if r == 0 else P["orange"])
    for x in (0, 56):
        d.text(x + 14 + TERM / 2, 26 + ROW_H + 1.3, "임기", size=8.5, color=P["dim"])
        d.text(x + 14 + TERM + TEXT / 2, 26 + ROW_H + 1.3, "기록", size=8.5, color=P["dim"])


diagram("63-raft-logs", draw, w=11.0, h=3.75, xmax=110, ymax=37.5)
