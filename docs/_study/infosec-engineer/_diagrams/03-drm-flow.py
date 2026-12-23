"""CH3 5절 DRM의 흐름: 묶는 곳, 파는 곳, 키를 내주는 곳, 여는 곳 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("03-drm-flow", [
    ("p", "패키저", "purple"),
    ("s", "강좌 사이트", "blue"),
    ("h", "클리어링 하우스", "purple"),
    ("c", "준호의 PC\n(DRM 컨트롤러)", "gray"),
], [
    act("p", "영상을 암호화해\n시큐어 컨테이너에 담는다"),
    msg("p", "h", "키와 사용 규칙을 맡긴다"),
    msg("p", "s", "시큐어 컨테이너"),
    msg("s", "c", "시큐어 컨테이너를 내려받는다"),
    msg("c", "h", "값을 치르고\n라이선스를 요청한다"),
    ret("h", "c", "라이선스\n(키, 사흘 동안 재생)"),
    act("c", "조건에 맞으면\n풀어서 보여 준다"),
])
