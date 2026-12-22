"""CH16 4절 열쇠의 지문이 적힌 토큰을 앱이 낼 때와 훔친 사람이 낼 때 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(79, 1.6, 19, 31.4, P["green"])
    d.text(88.5, 19.4, "새싹농장 API", size=11)
    d.text(88.5, 15.4, "토큰의 지문과\n서명한 열쇠를 견준다", size=9)

    def row(cy, who, fc, sign, result, color):
        d.box(2, cy - 4, 17, 8, P[fc])
        d.text(10.5, cy, who, size=10.5)
        d.box(27, cy - 5.6, 42, 11.2, P["chip"])
        d.box(28.5, cy + 0.6, 39, 4, P["bg"])
        d.text(48, cy + 2.6, "토큰 (적힌 지문: oHvJ…)", size=9.8)
        d.box(28.5, cy - 4.6, 39, 4, P["bg"], ec=color, lw=1.6)
        d.text(48, cy - 2.6, sign, size=9.8)
        d.arrow(19.4, cy, 26.6, cy, color=color)
        d.arrow(69.4, cy, 78.6, cy, color=color)
        d.text(88.5, cy, result, size=10, color=color)

    row(26.6, "새싹농장 앱\n(개인 키가 있다)", "blue", "서명 (oHvJ… 열쇠로)", "같다: 내준다", P["accent"])
    row(8.0, "공격자\n(토큰만 훔쳤다)", "brown", "서명 (자기 열쇠로)", "다르다: 거절한다", P["orange"])


diagram("16-bound-token", draw, w=10.5, h=3.6, ymax=34.6)
