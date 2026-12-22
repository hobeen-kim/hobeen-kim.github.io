"""CH28 1절 무엇이 어디에 저장되고 어느 방법이 무엇을 담는지 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 21.5, 41, 30, P["chip"])
    d.text(4, 48.8, "데이터베이스", size=11, ha="left")
    d.box(1.5, 1.5, 41, 17, P["chip"])
    d.text(4, 15.6, "서버와 이미지", size=11, ha="left")
    rows = [
        (39, 7.4, "Realm 설정\n(클라이언트, 역할, 흐름, 서명 키)", "purple"),
        (31.2, 6.6, "사용자\n(비밀번호 해시, 역할, 그룹)", "gray"),
        (23.4, 6.6, "세션, 이벤트, 폐기한 토큰", "brown"),
        (8.4, 5, "확장과 테마", "blue"),
        (2.8, 4.6, "서버 옵션, 인증서", "blue"),
    ]
    for y, h, label, color in rows:
        d.box(3.5, y, 37, h, P[color])
        d.text(22, y + h / 2, label, size=9.8)

    def bar(x, y1, y2, label, color, note=None, dashed=False):
        w = 9.4
        d.box(x, y1, w, y2 - y1, P[color], ec=P["accent"], lw=1.6)
        d.text(x + w / 2, 55.4, label, size=9.8)
        if note:
            d.text(x + w / 2, (y1 + y2) / 2, note, size=9)

    bar(47, 23.4, 46.4, "DB 백업", "green", "모두\n담는다")
    bar(58, 31.2, 46.4, "Realm\n내보내기", "green", "키와\n시크릿까지\n담는다")
    bar(69, 39, 46.4, "Partial\nexport", "chip", "키와\n시크릿은\n가린다")
    bar(80, 39, 46.4, "Terraform", "chip", "코드에\n적은 것만")
    bar(89.6, 2.8, 13.4, "이미지와\n배포 저장소", "green", "따로\n챙긴다")


diagram("28-what-where", draw, w=10.5, h=5.9, ymax=58.5)
