"""60장 2절: 파드마다 프록시가 붙어 오가는 요청을 가로채고, istiod가 설정과 인증서를 나눠 준다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(34, 34.5, 32, 7.5, P["purple"])
    d.text(50, 38.2, "istiod\n(메시의 컨트롤 플레인)", size=10)

    # 파드: 왼쪽 x, 이름, (앱 x, 앱 이름), 프록시 x
    for x, name, app_x, app, proxy_x in ((2, "farm-web 파드", 4, "web", 24), (61, "farm-api 파드", 82, "api", 63)):
        d.box(x, 4, 37, 21, P["chip"])
        d.text(x + 18.5, 22, name, size=10.5)
        d.box(app_x, 7, 13, 11, P["blue"])
        d.text(app_x + 6.5, 12.5, f"앱\n({app})", size=10)
        d.box(proxy_x, 7, 13, 11, P["green"])
        d.text(proxy_x + 6.5, 12.5, "프록시\n(Envoy)", size=10)

    d.arrow(17.4, 12.5, 23.6, 12.5)
    d.arrow(37.4, 12.5, 62.6, 12.5)
    d.arrow(76.4, 12.5, 81.6, 12.5)
    d.text(50, 15.6, "암호화한 요청", size=9.5, color=P["accent"])
    d.text(50, 9.4, "시간 제한, 다시 시도, 기록", size=9, color=P["dim"])

    d.arrow(43, 34.2, 31.5, 18.6, color=P["violet"], ls="--")
    d.arrow(57, 34.2, 68.5, 18.6, color=P["violet"], ls="--")
    d.text(50, 28.6, "설정과 인증서", size=9.5, color=P["violet"])


diagram("60-sidecar", draw, w=10.5, h=4.6, ymax=44)
