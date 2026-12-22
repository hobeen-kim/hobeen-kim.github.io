"""CH05 7절 클라이언트 정책의 짜임새와 확인하는 두 때 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(35, 3, 63, 32, P["bg"], ec=P["accent"], lw=1.8)
    d.text(66.5, 31.8, "정책 public-clients-use-pkce", size=11.5)
    d.box(38, 6, 25, 21.5, P["blue"])
    d.text(50.5, 23.6, "조건", size=11)
    d.text(50.5, 14.6, "공개 클라이언트인가\n(client-access-type)", size=10)
    d.box(71, 6, 24, 21.5, P["purple"])
    d.text(83, 23.6, "프로파일", size=11)
    d.box(73, 8.4, 20, 11.6, P["bg"])
    d.text(83, 14.2, "S256 PKCE를 요구\n(pkce-enforcer)", size=10)
    d.arrow(63.6, 16.7, 70.4, 16.7)
    d.text(67, 19, "맞으면", size=9.6, color=P["dim"])
    for y, label in ((20.4, "앱을 등록하거나\n고칠 때"), (6.2, "로그인 요청과\n토큰 요청이 올 때")):
        d.box(2, y, 22, 10, P["gray"])
        d.text(13, y + 5, label, size=10.6)
        d.arrow(24.6, y + 5, 34.4, y + 5)


diagram("05-client-policy", draw, w=9.8, h=3.7, ymax=38)
