"""CH4 3절 봉투 암호화: 자료 곁에 있는 것과 KMS에만 있는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 데이터베이스와 그 사본
    d.box(1.5, 2.0, 35, 31, P["chip"])
    d.text(19, 30.2, "데이터베이스와 그 백업", size=11)
    d.box(4.5, 18.0, 29, 8.6, P["green"])
    d.text(19, 22.3, "잠긴 연락처\n(자료 열쇠로 잠갔다)", size=10.4)
    d.box(4.5, 5.0, 29, 8.6, P["green"])
    d.text(19, 9.3, "잠긴 자료 열쇠\n(KMS의 열쇠로 잠갔다)", size=10.4)
    # API와 KMS
    d.box(47, 8.5, 18, 14.6, P["blue"])
    d.text(56, 15.8, "새싹농장 API", size=10.6)
    d.box(79.5, 8.5, 19, 14.6, P["purple"])
    d.text(89, 15.8, "KMS의 열쇠\n(밖으로 나오지\n않는다)", size=10.4)
    # 여는 순서
    d.arrow(36.9, 15.8, 46.6, 15.8)
    d.text(41.8, 18.6, "1. 둘 다\n꺼낸다", size=9.8)
    d.arrow(65.4, 18.8, 79.1, 18.8)
    d.text(72.2, 21.6, "2. 자료 열쇠를\n풀어 달라", size=9.8)
    d.arrow(79.1, 12.8, 65.4, 12.8)
    d.text(72.2, 9.8, "3. 풀린\n자료 열쇠", size=9.8)
    d.text(56, 5.9, "4. 연락처를 연다", size=9.8)


diagram("04-envelope", draw, w=10.8, h=3.6, ymax=35)
