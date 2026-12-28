"""9장 5절: 사진은 저장소에 올리고 데이터베이스에는 그 이름만 적는 순서 (light/dark PNG)."""
from _common import msg, phase, ret, sequence

sequence("09-photo-outside", [
    ("s", "파일 저장소", "brown"),
    ("a", "앱", "gray"),
    ("d", "데이터베이스", "purple"),
], [
    msg("a", "s", "사진 올리기 (3MB)"),
    ret("s", "a", "product/7/main.jpg"),
    msg("a", "d", "7번 상품에 사진 이름 적기"),
    phase("손님이 상품을 볼 때"),
    msg("a", "d", "7번 상품의 사진 이름 묻기"),
    ret("d", "a", "product/7/main.jpg"),
    msg("a", "s", "그 이름으로 사진 받기"),
    ret("s", "a", "사진 (3MB)"),
])
