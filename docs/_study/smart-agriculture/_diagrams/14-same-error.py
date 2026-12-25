"""14장 1절: 102 km 떨어진 두 관측소가 같은 날 겪은 오차와, 둘을 뺀 나머지.

자료: IGS 관측소 DAEJ(대전)와 GAMG(거창 감악산), 2026년 3월 16일 오전 9시(한국 시각)부터 24시간, 30초 간격.
저마다 GPS L1 C/A 한 주파수로 단독 측위를 하고(방송 궤도, Klobuchar 모형) 북쪽으로 벗어난 거리의 10분 가운데값을 냈다.
단위는 10 cm다. 수평 95퍼센트로는 대전 8.2 m, 거창 9.0 m, 둘의 차이 1.8 m였다.
"""
from _common import diagram

DAEJEON = """
0 2 3 9 14 18 22 24 22 26 28 29 29 28 32 32 29 29 23 17 16 27 60 58 58 60 63 65 71 70 61 70 76 54 45 41
38 34 40 37 38 48 47 52 61 73 97 99 88 84 69 36 35 34 35 35 40 43 42 38 62 90 92 76 50 35 27 21 18 16 15 17
11 10 10 11 15 18 31 29 25 12 9 9 7 4 4 4 3 3 4 7 9 13 11 8 8 12 13 10 11 10 11 10 9 9 8 6
6 7 6 8 7 8 3 2 2 4 3 4 6 8 9 10 12 12 8 8 8 8 4 2 4 2 3 -1 1 1 3 2 3 4 5 6
"""
GEOCHANG = """
2 2 5 8 14 18 20 22 24 26 26 29 30 29 32 34 33 32 19 14 17 62 63 61 59 62 65 69 74 72 64 72 78 80 42 35
33 31 47 44 55 55 56 60 69 83 105 112 111 96 76 62 40 46 43 45 48 52 52 57 83 101 105 87 61 41 30 24 21 18 18 19
14 10 10 12 28 33 34 36 27 20 10 9 6 4 5 2 1 2 4 10 16 16 14 8 11 14 14 12 11 10 10 9 9 8 6 5
6 6 7 5 6 5 1 0 0 1 2 3 5 6 6 7 7 9 5 5 4 3 1 1 3 2 2 2 3 2 1 2 4 5 6 6
"""


def draw(d):
    P = d.P
    a, b = ([int(v) / 10 for v in s.split()] for s in (DAEJEON, GEOCHANG))
    hour = [k / 6 + 1 / 12 for k in range(len(a))]
    ax = d.chart("3월 16일의 시각", "북쪽으로 벗어난 거리(m)", rect=(0.07, 0.14, 0.885, 0.83), xlim=(0, 24), ylim=(-3.2, 12),
                 yticks=[-2, 0, 2, 4, 6, 8, 10], grid=True)
    ax.set_xticks(range(0, 25, 3), ["오전 9시", "낮 12시", "오후 3시", "저녁 6시", "밤 9시", "자정", "새벽 3시", "아침 6시", "오전 9시"])
    ax.axhline(0, color=P["dim"], lw=1.0, zorder=1)
    ax.plot(hour, b, color=P["orange"], lw=2.2, zorder=3)
    ax.plot(hour, a, color=P["accent"], lw=2.2, zorder=4)
    ax.plot(hour, [y - x for x, y in zip(a, b)], color=P["violet"], lw=2.2, zorder=5)
    ax.text(10.7, 10.4, "거창 감악산의 수신기", color=P["orange"], fontsize=12, ha="left", va="center")
    ax.text(10.7, 8.6, "대전의 수신기", color=P["accent"], fontsize=12, ha="left", va="center")
    ax.text(16.6, -1.7, "거창에서 대전을 뺀 것", color=P["violet"], fontsize=12, ha="left", va="center")


diagram("14-same-error", draw, w=11, h=5.0)
