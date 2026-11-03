"""11장: 테이블 XID 나이(age)에 따라 PostgreSQL 18이 하는 일 (기본값 기준, 축은 비례가 아니다)."""
from _common import diagram

TICKS = [
    (3, "0"),
    (12, "1억"),
    (24, "1.5억"),
    (42, "2억"),
    (66, "16억"),
    (86, "약 21억\n- 4천만"),
    (106, "약 21억\n- 300만"),
]

BOXES = [
    # x 중심, 변수/제목, 설명, 종류
    (24, "vacuum_freeze_table_age", "평소 VACUUM이\n안 얼린 페이지를\n모두 훑어 얼린다", "auto"),
    (42, "autovacuum_freeze_max_age", "autovacuum이\n강제로 VACUUM\n(꺼 둬도 돈다)", "auto"),
    (66, "vacuum_failsafe_age", "비상 모드: 속도\n제한과 인덱스\n정리를 건너뛴다", "warn"),
    (86, "로그 경고", "WARNING:\nmust be vacuumed\nwithin ...", "warn"),
    (106, "멈춤", "새 XID 할당 거부\n쓰기 불가\n(읽기만 된다)", "stop"),
]


def draw(d):
    P = d.P
    ax = d.ax
    ay = 21
    # 축 (2억과 16억 사이는 끊어 그린다)
    ax.plot([2, 51.5], [ay, ay], color=P["edge"], lw=1.8)
    ax.plot([55.5, 115], [ay, ay], color=P["edge"], lw=1.8)
    d.arrow(114, ay, 118, ay, color=P["edge"], lw=1.8)
    for bx in (51.5, 55.5):
        ax.plot([bx - 0.9, bx + 0.9], [ay - 1.6, ay + 1.6], color=P["edge"], lw=1.4)
    d.text(53.5, ay - 3.2, "생략", size=8, color=P["dim"])
    for x, label in TICKS:
        ax.plot([x, x], [ay - 1.0, ay + 1.0], color=P["edge"], lw=1.6)
        d.text(x, ay - 4.2, label, size=9, va="top")
    d.text(118, ay + 2.6, "테이블의 XID 나이", size=8.6, color=P["dim"], ha="right")

    for x, head, body, kind in BOXES:
        w = 17
        if kind == "auto":
            d.box(x - w / 2, 27, w, 17, P["blue"])
            hc = P["dim"]
        elif kind == "warn":
            d.box(x - w / 2, 27, w, 17, P["brown"])
            hc = P["orange"]
        else:
            d.box(x - w / 2, 27, w, 17, P["bg"], ec=P["orange"], lw=2.2)
            hc = P["orange"]
        d.text(x, 41.2, head, size=7.4 if "_" in head else 9, color=hc, weight="bold")
        d.text(x, 34.0, body, size=8.8)
        ax.plot([x, x], [ay + 1.0, 26.8], color=P["edge"], lw=1.0, ls=":")

    # 운영 경보 예시 띠
    d.box(12, 5.2, 30, 3.0, P["purple"])
    d.text(27, 6.7, "운영 경보 예시: 1억 주의, 1.5억 경고", size=8.6)
    d.text(44, 6.7, "2억을 넘고도 나이가 계속 오르면 VACUUM이 막혀 있다는 신호다", size=8.6,
           color=P["dim"], ha="left")


diagram("11-xid-age-stages", draw, w=12, h=4.8, xmax=120, ymax=48)
