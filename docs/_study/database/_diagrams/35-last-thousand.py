"""35장 5절: 주문 20만 건을 넣고, 마지막 1,000건이 놓인 리프를 칠했다. 네모 하나가 페이지 하나이고 키 순서로 늘어놓았다(실측)."""
from _common import diagram, plt

V4 = ("5742d9df5fe135efba0949ed13f9a7bb7ffa7c5d3d32c390fbe6bb48a867ffcb6df777fe58fc157cabf5eb75e5169d39b3dbf7fae8f3ad632d781b"
      "e9a6a1faaebf74fbef5e3e985197e2e3f1a23f0900febde57b8ddef1d4237ce93a5f1ff8b5a7f534e5d358b9f6ebcfd8e75692f5dafddc1f9fff2ff1df07bba8")
GRIDS = (("BIGINT 번호", 588, "f", 4), ("UUIDv7", 693, "f", 4), ("UUIDv4", 983, V4, 603))
COLS, STEP, SIZE = 30, 1.0, 0.74


def draw(d):
    P = d.P
    top = 34.5
    for g, (name, n, bits, hit) in enumerate(GRIDS):
        x0 = 1 + g * 35
        on = format(int(bits, 16), "b").zfill(n)
        assert len(on) == n and on.count("1") == hit
        d.text(x0 + COLS / 2, 41.6, name, size=12)
        d.text(x0 + COLS / 2, 38.2, f"{n}개 가운데 {hit}개", size=10.5, color=P["dim"])
        for i, b in enumerate(on):
            r, c = divmod(i, COLS)
            d.ax.add_patch(plt.Rectangle((x0 + c * STEP, top - r * STEP), SIZE, SIZE, facecolor=P["accent"] if b == "1" else P["edge"],
                                         edgecolor="none", alpha=1.0 if b == "1" else 0.4, zorder=2))


diagram("35-last-thousand", draw, w=10.2, h=4.35, xmax=102, ymax=43.5)
