"""39장 4절: HNSW의 세 층. 위층에서 크게 뛰고 아래층에서 좁힌다.

점과 선은 예시이고, 길은 본문의 규칙(이웃 가운데 별에 더 가까운 점으로 옮겨 간다)을 그대로 돌려 구한 것이다.
거리는 화면에서 자로 잰 거리와 같다. 축 한 단위가 가로와 세로 모두 0.1인치라 따로 줄이지 않는다.
"""
import numpy as np

from _common import diagram

SEED, ASK = 63877, np.array((65.0, 3.6))        # 걸을 때마다 별에 가까워지고, 멈춘 점이 별에서 가장 가까운 배치
rng = np.random.default_rng(SEED)
# 맨 아래층의 점 34개. 너무 붙지 않게 고른다
PTS = []
while len(PTS) < 34:
    p = rng.uniform((3, 1.4), (77, 10.6))
    if all(np.hypot(*(p - q)) > 3.4 for q in PTS):
        PTS.append(p)
PTS = np.array(PTS)
ORDER = rng.permutation(len(PTS))
LAYERS = [sorted(ORDER[:4]), sorted(ORDER[:12]), list(range(len(PTS)))]      # 위층의 점은 아래층에도 있다
BASE = [32.5, 17.5, 2.5]                                                      # 층마다 바닥의 y
NAMES = ["2층", "1층", "0층"]


def far(i, j=None):
    return float(np.hypot(*(PTS[i] - (ASK if j is None else PTS[j]))))


def links(ids, k):
    """저마다 가까운 이웃 k개와 잇는다. 무리가 끊기면 가장 짧은 선으로 잇는다."""
    out = {(min(i, j), max(i, j)) for i in ids
           for j in sorted((j for j in ids if j != i), key=lambda j: far(i, j))[:k]}
    while True:
        group = {i: i for i in ids}

        def root(x):
            while group[x] != x:
                x = group[x]
            return x

        for a, b in out:
            group[root(a)] = root(b)
        apart = [(a, b) for a in ids for b in ids if a < b and root(a) != root(b)]
        if not apart:
            return out
        out.add(min(apart, key=lambda e: far(*e)))


def walk(start, edges):
    """이웃 가운데 별에 더 가까운 점이 있으면 옮겨 간다."""
    path = [start]
    while True:
        near = [b if a == path[-1] else a for a, b in edges if path[-1] in (a, b)]
        best = min(near, key=far, default=path[-1])
        if far(best) >= far(path[-1]):
            return path
        path.append(best)


def draw(d):
    P, ax = d.P, d.ax
    start = min(LAYERS[0], key=lambda i: PTS[i][0])      # 들어가는 점: 위층의 왼쪽 끝
    for n, (ids, y0, k) in enumerate(zip(LAYERS, BASE, (2, 3, 3))):
        d.box(12, y0, 80, 12, P["green"] if n == 2 else P["chip"], lw=1.1)
        d.text(6, y0 + 7.2, NAMES[n], size=11.5)
        d.text(6, y0 + 4.2, f"점 {len(ids)}개", size=9.5, color=P["dim"])
        edges = links(ids, k)
        for a, b in edges:
            ax.plot([12 + PTS[a][0], 12 + PTS[b][0]], [y0 + PTS[a][1], y0 + PTS[b][1]], color=P["dim"], lw=0.8, zorder=2)
        path = walk(start, edges)
        for a, b in zip(path, path[1:]):
            d.arrow(12 + PTS[a][0], y0 + PTS[a][1], 12 + PTS[b][0], y0 + PTS[b][1], lw=2.6)
        for i in ids:
            ax.plot([12 + PTS[i][0]], [y0 + PTS[i][1]], "o", ms=7 if i not in path else 9,
                    color=P["accent"] if i in path else P["dim"], zorder=5)
        ax.plot([12 + ASK[0]], [y0 + ASK[1]], "*", ms=15, color=P["orange"], zorder=6)
        start = path[-1]
        if n < 2:
            d.arrow(12 + PTS[start][0], y0 + PTS[start][1] - 0.6, 12 + PTS[start][0], BASE[n + 1] + PTS[start][1] + 0.8, lw=2.0, ls="--")
    assert start == min(LAYERS[2], key=far)              # 0층에서 멈춘 점이 정말 별에서 가장 가깝다
    d.text(92, 45.8, "예시 자료", size=9, color=P["dim"], ha="right")


diagram("39-hnsw", draw, w=9.4, h=4.7, xmax=94, ymax=47)
