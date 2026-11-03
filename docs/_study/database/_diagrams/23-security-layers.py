"""23장 1절: 사용자 입력부터 디스크까지, 위협이 들어오는 자리와 각 자리를 지키는 방어."""
from _common import diagram


O = -5.6  # 아래 빈 공간을 줄이려고 전체를 내린다


def draw(d):
    P = d.P
    stages = [
        (10, 13, "사용자 입력", "SQL 조각을 섞은 입력", ["입력 형식 검사(보조)"]),
        (27, 22, "애플리케이션 서버", "코드에 적힌 DB 비밀번호",
         ["PreparedStatement·허용 목록", "비밀번호 해시(bcrypt, Argon2)", "컬럼 암호화", "비밀 값은 시크릿 관리"]),
        (53, 12, "네트워크", "도청", ["TLS(인증서 검증)"]),
        (69, 16, "DB 서버", "권한 남용, 흔적 없는 조회", ["최소 권한 계정", "감사 로그"]),
        (89, 10, "디스크·백업", "파일·백업 유출", ["TDE", "백업 암호화"]),
    ]
    d.text(1.5, 37.5 + O, "위협", size=9.5, weight="bold", color=P["orange"], ha="left")
    d.text(1.5, 28.5 + O, "흐름", size=9.5, weight="bold", color=P["dim"], ha="left")
    d.text(1.5, 15.0 + O, "방어", size=9.5, weight="bold", color=P["accent"], ha="left")

    for i, (x, w, name, threat, defenses) in enumerate(stages):
        cx = x + w / 2
        # 위협
        d.box(x, 35.2 + O, w, 4.6, P["chip"], ec=P["orange"], lw=1.3)
        d.text(cx, 37.5 + O, threat, size=7.6, color=P["orange"])
        d.arrow(cx, 35.0 + O, cx, 31.4 + O, color=P["orange"], lw=1.2)
        # 단계
        d.box(x, 26 + O, w, 5.2, P["blue"])
        d.text(cx, 28.6 + O, name, size=8.8, weight="bold")
        # 방어
        y = 21.0 + O
        for text in defenses:
            d.box(x, y, w, 3.8, P["green"], ec=P["accent"], lw=1.2)
            d.text(cx, y + 1.9, text, size=7.6)
            y -= 4.8
        # 단계 사이 화살표
        if i + 1 < len(stages):
            nx = stages[i + 1][0]
            d.arrow(x + w + 0.3, 28.6 + O, nx - 0.3, 28.6 + O, color=P["dim"], lw=1.4)


diagram("23-security-layers", draw, w=12, h=3.85, xmax=100, ymax=35.5)
