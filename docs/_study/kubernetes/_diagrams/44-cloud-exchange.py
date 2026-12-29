"""44장 4절: 파드가 클러스터의 서명이 든 토큰을 AWS의 짧은 자격 증명과 바꾸는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("44-cloud-exchange", [
    ("b", "S3", "brown"),
    ("p", "파드\nfarm-api", "blue"),
    ("s", "AWS의 창구\n(STS)", "gray"),
    ("c", "클러스터의\n공개 주소", "purple"),
], [
    msg("p", "s", "받는 쪽이 STS로\n적힌 토큰"),
    msg("s", "c", "공개 키를 달라"),
    ret("c", "s", "공개 키"),
    act("s", "서명과 계정 이름을 확인", "gray"),
    ret("s", "p", "한 시간짜리\n자격 증명"),
    msg("p", "b", "사진 올리기"),
    ret("b", "p", "저장됨"),
], w=10)
