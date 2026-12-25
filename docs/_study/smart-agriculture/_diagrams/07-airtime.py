"""7장 3절: 33바이트(앱 자료 20 + LoRaWAN 봉투 13)가 떠 있는 시간과 0.4초 선.

식은 Semtech SX1262 사양서 6.1.4절. 대역폭 125 kHz, 부호율 4/5, 앞머리 8기호, 헤더와 CRC 있음.
"""
from math import ceil

from _common import diagram


def airtime(pl, sf):
    """떠 있는 시간 [초]. pl은 전파에 싣는 바이트"""
    slow = 1 if 2 ** sf / 125 >= 16 else 0                   # SF11, SF12에서 켜는 저속 최적화
    n = 8 + 4.25 + 8 + max(ceil((8 * pl - 4 * sf + 44) / (4 * (sf - 2 * slow))) * 5, 0)
    return n * 2 ** sf / 125_000


def draw(d):
    P = d.P
    ax = d.chart("전파가 떠 있는 시간(초)", "", rect=(0.085, 0.145, 0.885, 0.74), xlim=(0, 2.0), ylim=(5.4, -0.6),
                 xticks=[0, 0.4, 0.8, 1.2, 1.6, 2.0], yticks=[])
    for i, sf in enumerate(range(7, 13)):
        t = airtime(33, sf)
        over = t > 0.4
        head = 12.25 * 2 ** sf / 125_000                     # 앞머리만의 시간
        ax.barh(i, t, height=0.62, color=P["orange" if over else "accent"], alpha=0.9, zorder=3)
        ax.barh(i, head, height=0.62, color="none", edgecolor=P["bg"], hatch="////", lw=0, zorder=4)
        ax.text(-0.018, i, f"SF{sf}", fontsize=12, color=P["text"], ha="right", va="center")
        ax.text(t + 0.018, i, f"{t:.2f}초", fontsize=11.5, color=P["text"], ha="left", va="center", zorder=6,
                bbox=dict(boxstyle="square,pad=0.12", fc=P["bg"], ec="none"))
    ax.axvline(0.4, color=P["text"], lw=1.6, ls=(0, (5, 3)), zorder=5)
    ax.text(0.4, -0.78, "먼저 듣지 않으면 여기까지(0.4초)", fontsize=11.5, color=P["text"], ha="center", va="bottom", clip_on=False)
    ax.text(1.99, 0.0, "빗금: 앞머리(받는 쪽을 깨우는 인사)", fontsize=10.5, color=P["dim"], ha="right", va="center")


diagram("07-airtime", draw, w=10.5, h=4.4)
