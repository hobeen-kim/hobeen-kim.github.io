"""CH26 1절 민지 한 사람이 나뉘어 저장되는 테이블 (light/dark PNG)."""
from _common import diagram


def name_of(tables):
    return tables[0][0]


def draw(d):
    P = d.P
    groups = [
        ("본인인지 확인할 때 읽는 것", 42, 15, [
            ("credential", "비밀번호, OTP, Passkey"),
            ("federated_identity", "이어 둔 카카오, 구글 계정"),
        ]),
        ("토큰에 담을 값을 정하는 것", 19.5, 20, [
            ("user_role_mapping", "받은 역할"),
            ("user_group_membership", "들어간 그룹"),
            ("user_attribute", "지역 코드 같은 속성"),
            ("user_consent", "동의한 앱"),
        ]),
        ("로그인할 때마다 늘어나는 것", 2, 15, [
            ("offline_user_session", "로그인 한 번에 한 줄"),
            ("offline_client_session", "그 로그인으로 쓰는 앱마다 한 줄"),
        ]),
    ]
    d.box(2, 20.5, 21, 18, P["chip"], ec=P["accent"], lw=2.2)
    d.text(12.5, 33, "user_entity", size=12)
    d.text(12.5, 27, "ID, 아이디,\n이름, 이메일", size=10, color=P["dim"])
    for title, y, h, tables in groups:
        d.box(33, y, 65, h, P["bg"])
        d.text(35, y + h - 2.5, title, size=10, ha="left", color=P["dim"])
        rows, ch = (len(tables) + 1) // 2, 6.6 if len(tables) == 4 else 8.4
        # 세션 두 테이블은 user_session_id로 이어지므로 사이를 벌려 화살표를 놓는다
        bw = 24.4 if name_of(tables) == "offline_user_session" else 29.8
        for i, (name, what) in enumerate(tables):
            x = 35 + (i % 2) * (61.2 - bw)
            cy = y + 1.4 + (rows - 1 - i // 2) * (ch + 0.9)
            d.box(x, cy, bw, ch, P["chip"])
            d.text(x + bw / 2, cy + ch * 0.68, name, size=9.8)
            d.text(x + bw / 2, cy + ch * 0.28, what, size=8.8, color=P["dim"])
    d.arrow(23.4, 33.5, 32.6, 48.5, lw=1.6)
    d.arrow(23.4, 29.5, 32.6, 29.5, lw=1.6)
    d.arrow(23.4, 25.5, 32.6, 10.5, lw=1.6)
    d.text(27.8, 31.4, "user_id", size=9, color=P["dim"])
    d.arrow(59.8, 7.2, 71.4, 7.2, lw=1.6)
    d.text(65.6, 9.1, "user_session_id", size=8.6, color=P["dim"])


diagram("26-user-tables", draw, w=11, h=5.9, ymax=59)
