"""키 없이 배포하기: 작업이 신분증을 받아 AWS의 한 시간짜리 자격 증명으로 바꾼다 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("13-oidc-flow", [
    ("j", "배포 작업\n(GitHub Actions)", "blue"),
    ("g", "GitHub의\n신분증 발급처", "purple"),
    ("s", "AWS의\n자격 증명 창구", "purple"),
    ("e", "이미지 저장소\n(ECR)", "green"),
], [
    msg("j", "g", "신분증을 달라"),
    ret("g", "j", "서명한 신분증\n(sub에 저장소와 브랜치)"),
    msg("j", "s", "신분증과 역할 이름"),
    act("s", "서명과 신뢰 조건을 확인", "purple"),
    ret("s", "j", "한 시간짜리 자격 증명"),
    msg("j", "e", "이미지 올리기"),
], w=10)
