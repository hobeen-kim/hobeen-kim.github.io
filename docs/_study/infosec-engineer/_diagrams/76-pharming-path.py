"""CH76 2절 이름을 찾는 길의 다섯 자리와 자리마다 바꿔치기하는 것 (light/dark PNG)."""
from _common import diagram

SPOTS = [
    # (이름, 색, 바꿔치기하는 것, 지키는 것)
    ("PC의\nhosts 파일", "gray", "은행 이름 옆에\n가짜 주소를 적음", "백신, 쓰기 권한"),
    ("PC와 공유기의\nDNS 설정", "gray", "공격자의 DNS 서버를\n쓰게 함", "공유기 비밀번호,\nDHCP 스누핑"),
    ("재귀 서버의\n캐시", "blue", "가짜 답을 심음\n(캐시 포이즈닝)", "출발지 포트\n무작위, DNSSEC"),
    ("최상위의 위임\n(도메인 등록 계정)", "purple", "NS를 공격자의\n서버로 바꿈", "이중 인증,\n이전 잠금"),
    ("우리 존 파일\n(남은 CNAME)", "blue", "버린 바깥 서비스를\n대신 차지함", "쓰지 않는\n레코드 삭제"),
]


def draw(d):
    P = d.P
    w, gap = 17.2, 2.5
    d.text(1.2, 41.6, "이름을 찾는 길", size=11, color=P["dim"], ha="left")
    for i, (name, color, attack, guard) in enumerate(SPOTS):
        x = 1.5 + i * (w + gap)
        cx = x + w / 2
        d.box(x, 30, w, 9, P[color])
        d.text(cx, 34.5, name, size=11.5)
        if i < len(SPOTS) - 1:
            d.arrow(x + w + 0.2, 34.5, x + w + gap - 0.1, 34.5, lw=1.6)
        d.arrow(cx, 24.6, cx, 29.6, color=P["orange"])
        d.box(x, 15, w, 9.4, P["brown"])
        d.text(cx, 19.7, attack, size=11)
        d.box(x, 1.5, w, 8.6, P["bg"], ec=P["accent"], lw=2.2)
        d.text(cx, 5.8, guard, size=11)
    d.text(1.2, 26.8, "바꿔치기", size=11, color=P["orange"], ha="left")
    d.text(1.2, 12.3, "막는 것", size=11, color=P["accent"], ha="left")


diagram("76-pharming-path", draw, w=11.5, h=5.2, ymax=43.5)
