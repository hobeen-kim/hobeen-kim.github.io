"""CH3 2절 암호문에 남는 글자의 빈도: 지은 영어 글 752자를 세 방식으로 암호화해 센다 (light/dark PNG)."""
import random
from collections import Counter
from string import ascii_uppercase as AZ

from _common import diagram

TEXT = """
Our farm sits in a wide valley where cold air settles at night. In spring we sow lettuce, onions and
carrots, and by May the first boxes go to the market in town. Watering is the hardest job. Too much
and the roots rot, too little and the leaves turn brown at the edges. A small sensor in each house
now tells us how warm and how damp it is, so nobody has to walk out in the rain to check. When a
number looks strange we still go and look, because a machine can be wrong. On busy days a truck
arrives before dawn. Two people count the boxes, one writes the total down, and the driver signs
the paper. If the count does not match the order we open every box again. Last year a buyer sent
back forty boxes of tomatoes, and it took us a week to find out why. Since then we keep a short
diary. It says who picked, who packed, and what the weather was. Reading it in winter is a quiet
joy. The snow is on the ground, the soil is asleep, and plans for the next season begin to form.
"""
PLAIN = [c for c in TEXT.upper() if c in AZ]
ORDER = (3, 1, 4, 2)      # 전치의 키: 읽는 열의 차례
WORD = "PLUM"             # 비즈네르의 키
assert len(PLAIN) == 752 and len(PLAIN) % len(ORDER) == 0


def substitution(text):
    table = list(AZ)
    random.Random(3).shuffle(table)
    return [table[AZ.index(c)] for c in text]


def vigenere(text):
    return [AZ[(AZ.index(c) + AZ.index(WORD[i % len(WORD)])) % 26] for i, c in enumerate(text)]


def transposition(text):
    n = len(ORDER)
    return [text[r + col - 1] for col in ORDER for r in range(0, len(text), n)]


PANELS = [("평문", PLAIN), ("단일 치환 암호", substitution(PLAIN)),
          ("전치 암호", transposition(PLAIN)), ("비즈네르 암호(키 PLUM)", vigenere(PLAIN))]
SHARE = [{k: 100 * v / len(text) for k, v in Counter(text).items()} for _, text in PANELS]
assert SHARE[2] == SHARE[0] and sorted(SHARE[1].values()) == sorted(SHARE[0].values())
assert max(SHARE[1], key=SHARE[1].get) == "B" and max(SHARE[3].values()) < 7.5

W, H, YMAX = 10, 5.2, 48.4
PW, PH, TOP = 45, 15.5, 13.0     # 칸의 폭과 막대가 설 높이, 세로축의 끝(%)


def draw(d):
    P, ax = d.P, d.ax
    for i, ((name, _), share) in enumerate(zip(PANELS, SHARE)):
        x0, y0 = 3.8 + (i % 2) * 50.4, 27.9 - (i // 2) * 24.6
        d.text(x0, y0 + PH + 2.6, name, size=12, ha="left", weight="bold")
        for pct in (5, 10):
            y = y0 + PH * pct / TOP
            ax.plot([x0, x0 + PW], [y, y], color=P["edge"], lw=0.6, alpha=0.45, zorder=1)
            d.text(x0 - 0.5, y, f"{pct}%", size=8.5, color=P["dim"], ha="right")
        ax.plot([x0, x0 + PW], [y0, y0], color=P["edge"], lw=1.0, zorder=3)
        step = PW / 26
        top = sorted(share, key=share.get, reverse=True)[0]
        for n, letter in enumerate(AZ):
            pct, x = share.get(letter, 0), x0 + step * (n + 0.5)
            hot = letter == top
            ax.bar(x, PH * pct / TOP, width=step * 0.62, bottom=y0,
                   color=P["accent"] if hot else P["edge"], zorder=2)
            d.text(x, y0 - 1.6, letter, size=9.5, color=P["text"] if hot else P["dim"],
                   weight="bold" if hot else "normal")
            if hot:
                d.text(x, y0 + PH * pct / TOP + 1.2, f"{pct:.1f}", size=10)


diagram("03-letter-frequency", draw, w=W, h=H, ymax=YMAX)
