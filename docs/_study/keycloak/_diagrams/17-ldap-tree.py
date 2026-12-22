"""17장 2절: LDAP의 나무와, 소라까지 가는 길을 적은 이름(DN)."""
from _common import diagram


def draw(d):
    P = d.P

    def node(cx, cy, w, label, on=False, sub=None):
        d.box(cx - w / 2, cy - 3.2, w, 6.4, P["brown"], ec=P["accent"] if on else None, lw=2.4 if on else 1.4)
        d.text(cx, cy, label, size=11, color=P["accent"] if on else None, weight="bold" if on else "normal")
        if sub:
            d.text(cx, cy - 5.3, sub, size=9.6, color=P["dim"])

    def link(x1, y1, x2, y2, on=False):
        d.ax.plot([x1, x1, x2, x2], [y1, (y1 + y2) / 2, (y1 + y2) / 2, y2], color=P["accent"] if on else P["edge"],
                  lw=2.6 if on else 1.2, zorder=3 if on else 1)

    top, mid, low = 42, 29, 15.5
    link(48, top - 3.4, 13, mid + 3.4)
    link(48, top - 3.4, 87, mid + 3.4)
    link(48, mid - 3.4, 48, low + 3.4)
    link(48, mid - 3.4, 67, low + 3.4)
    link(87, mid - 3.4, 87, low + 3.4)
    link(48, mid - 3.4, 29, low + 3.4, on=True)
    link(48, top - 3.4, 48, mid + 3.4, on=True)
    node(48, top, 32, "dc=saessak,dc=example", on=True)
    node(13, mid, 18, "cn=readonly", sub="읽기만 하는 계정")
    node(48, mid, 18, "ou=people", on=True)
    node(87, mid, 18, "ou=groups")
    node(29, low, 16.5, "uid=sora", on=True, sub="소라")
    node(48, low, 16.5, "uid=staff01", sub="직원")
    node(67, low, 16.5, "uid=staff02", sub="직원")
    node(87, low, 16.5, "cn=support", sub="구성원: 소라")
    d.text(48, 3.6, "소라의 DN:  uid=sora,ou=people,dc=saessak,dc=example", size=11.5, color=P["accent"], weight="bold")


diagram("17-ldap-tree", draw, w=10.5, h=5.0, ymax=47)
