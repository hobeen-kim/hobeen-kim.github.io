"""CH47 2절 같은 망에서 RIP와 OSPF가 고르는 길. 비용은 100Mbps를 대역폭으로 나눈 값이다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5


def draw(d):
    P = d.P

    def panel(x0, title, chosen, direct, legs, total):
        """chosen: 'direct'나 'via'. 고른 길만 굵은 화살표로 그린다."""
        cx = {"서울": x0 + 7, "대전": x0 + 23, "부산": x0 + 39}
        y_low, y_high = 8.5, 24.5
        d.text(x0 + 23, 31.6, title, size=SIZE + 1)
        hot, cold = P["accent"], P["edge"]

        def router(name, y):
            d.box(cx[name] - 5, y - 2.6, 10, 5.2, P["bg"], ec=P["accent"] if name != "대전" or chosen == "via" else None,
                  lw=1.8 if name != "대전" or chosen == "via" else 1.4)
            d.text(cx[name], y, name, size=SIZE)

        # 회선: 고르지 않은 길은 가는 선
        if chosen == "direct":
            d.arrow(cx["서울"] + 5.4, y_low, cx["부산"] - 5.4, y_low, color=hot, lw=2.8)
            d.ax.plot([cx["서울"] + 2, cx["대전"] - 5.2], [y_low + 3, y_high - 1.6], color=cold, lw=1.4, zorder=1)
            d.ax.plot([cx["대전"] + 5.2, cx["부산"] - 2], [y_high - 1.6, y_low + 3], color=cold, lw=1.4, zorder=1)
        else:
            d.ax.plot([cx["서울"] + 5.2, cx["부산"] - 5.2], [y_low, y_low], color=cold, lw=1.4, zorder=1)
            d.arrow(cx["서울"] + 2, y_low + 3, cx["대전"] - 5.4, y_high - 1.4, color=hot, lw=2.8)
            d.arrow(cx["대전"] + 5.4, y_high - 1.4, cx["부산"] - 2, y_low + 3, color=hot, lw=2.8)
        for name, y in (("서울", y_low), ("대전", y_high), ("부산", y_low)):
            router(name, y)
        d.text(x0 + 23, y_low + 2.0, direct, size=SIZE - 1, color=P["text"])
        d.text(cx["서울"] + 2.2, y_low + 10.4, legs, size=SIZE - 1, color=P["text"], ha="right")
        d.text(cx["부산"] - 2.2, y_low + 10.4, legs, size=SIZE - 1, color=P["text"], ha="left")
        d.text(x0 + 23, 2.4, total, size=SIZE, color=P["accent"])

    panel(1, "RIP: 홉 수를 센다", "direct", "10Mbps, 1홉", "100Mbps\n1홉", "곧장 1홉 < 대전으로 돌면 2홉")
    panel(53, "OSPF: 비용을 더한다", "via", "10Mbps, 비용 10", "100Mbps\n비용 1", "대전으로 돌면 1 + 1 = 2 < 곧장 10")
    d.ax.plot([50, 50], [1, 33], color=P["edge"], lw=1.0, ls=":", zorder=1)


diagram("47-hop-vs-cost", draw, w=10.8, h=3.7, ymax=34)
