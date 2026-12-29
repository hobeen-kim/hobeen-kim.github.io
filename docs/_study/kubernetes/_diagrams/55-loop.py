"""CH55 3절 반복문이 맞추는 순서 (light/dark PNG)."""
from _common import msg, phase, sequence

sequence("55-loop", [
    ("u", "소라", "gray"),
    ("g", "Git 저장소", "gray"),
    ("l", "반복문\n(loop.sh)", "green"),
    ("a", "API 서버", "purple"),
], [
    phase("클러스터를 손으로 고쳤을 때"),
    msg("u", "a", "파드를 하나로 줄인다", "orange"),
    msg("l", "g", "pull: 그대로다"),
    msg("l", "a", "diff: 다르다"),
    msg("l", "a", "apply: 셋으로"),
    phase("저장소에 커밋을 올렸을 때"),
    msg("u", "g", "2.0으로 고친다"),
    msg("l", "g", "pull: 새 커밋"),
    msg("l", "a", "diff: 다르다"),
    msg("l", "a", "apply: 2.0으로"),
])
