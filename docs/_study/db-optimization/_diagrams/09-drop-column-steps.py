"""9장: 컬럼 삭제 안전 순서 (배포 순서와 앱 버전 구간을 함께)."""
from _common import diagram


def draw(d):
    P = d.P
    steps = [
        ("0 필요하면", "NOT NULL을 풀거나\n기본값을 준다", "gray", True),
        ("1 코드 수정", "SELECT, INSERT, UPDATE에서\nlegacy_field 참조 제거", "purple", False),
        ("2 배포 완료", "롤링 배포 + 모니터링", "purple", False),
        ("3 안정화 기간", "최소 1~2 스프린트", "green", False),
        ("4 컬럼 DROP", "ALTER TABLE ...\nDROP COLUMN", "brown", False),
    ]
    w, gap, x0 = 17.6, 2, 2
    for i, (head, body, color, optional) in enumerate(steps):
        x = x0 + i * (w + gap)
        if optional:
            d.box(x, 26, w, 13, P["bg"], ec=P["dim"], lw=1.4)
        else:
            d.box(x, 26, w, 13, P[color])
        d.text(x + w / 2, 35.6, head, size=11, weight="bold")
        d.text(x + w / 2, 30.2, body, size=9.2)
        if i < len(steps) - 1:
            d.arrow(x + w + 0.1, 32.5, x + w + gap - 0.1, 32.5, color=P["accent"], lw=1.6)

    # 앱 버전 구간
    x_deploy_start = x0 + 2 * (w + gap)
    x_deploy_end = x0 + 2 * (w + gap) + w
    d.box(2, 9.5, x_deploy_end - 2, 4, P["chip"], ec=P["orange"])
    d.text(14, 11.5, "앱 v1 (legacy_field를 쓴다)", size=9.5, color=P["orange"])
    d.box(x_deploy_start, 3.5, 98 - x_deploy_start, 4, P["chip"], ec=P["accent"])
    d.text(75, 5.5, "앱 v2 (legacy_field를 모른다)", size=9.5, color=P["accent"])

    # 롤백 가능 / 불가 표시
    x3 = x0 + 3 * (w + gap)
    x4 = x0 + 4 * (w + gap)
    d.text(x3 + w / 2, 21.3, "v1로 되돌려도 된다\n(컬럼이 아직 있다)", size=9, color=P["accent"])
    d.text(x4 + w / 2, 21.3, "이 뒤로는 v1로\n되돌릴 수 없다", size=9, color=P["orange"])


diagram("09-drop-column-steps", draw, w=12, h=5.04, xmax=100, ymax=42)
