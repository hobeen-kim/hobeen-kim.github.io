"""CH22 2절 Keycloak에 적은 값과 웹, API에 똑같이 적는 값의 짝 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 1.5, 25, 48, P["blue"])
    d.text(14.5, 46, "새싹농장 웹의 설정", size=11)
    d.box(36, 1.5, 28, 48, P["purple"])
    d.text(50, 46, "Keycloak의 saessak Realm", size=11)
    d.box(73, 1.5, 25, 48, P["green"])
    d.text(85.5, 46, "새싹농장 API의 설정", size=11)

    rows = (
        ("Realm의 주소", "issuer-uri", "issuer-uri"),
        ("Client ID", "client-id", None),
        ("시크릿", "client-secret", None),
        ("돌아올 주소", "콜백 주소", None),
        ("fields.read 스코프", "scope", "SCOPE_fields.read"),
        ("Audience 매퍼의 farm-api", None, "audiences"),
    )
    for i, (kc, web, api) in enumerate(rows):
        y = 36.6 - i * 6.7
        d.box(37.8, y, 24.4, 5, P["bg"])
        d.ax.text(40.2, y + 2.5, str(i + 1), fontsize=8.5, color=P["bg"], ha="center", va="center", zorder=8,
                  fontweight="bold", bbox=dict(boxstyle="circle,pad=0.28", fc=P["accent"], ec="none"))
        d.text(51.4, y + 2.5, kc, size=9.8)
        if web:
            d.box(4, y, 21, 5, P["bg"])
            d.text(14.5, y + 2.5, web, size=9.8)
            d.arrow(25.8, y + 2.5, 37, y + 2.5, style="<|-|>", lw=1.5)
        if api:
            d.box(75, y, 21, 5, P["bg"])
            d.text(85.5, y + 2.5, api, size=9.8)
            d.arrow(63, y + 2.5, 74.2, y + 2.5, style="<|-|>", lw=1.5)


diagram("22-same-values", draw, w=10.5, h=5.2, ymax=51)
