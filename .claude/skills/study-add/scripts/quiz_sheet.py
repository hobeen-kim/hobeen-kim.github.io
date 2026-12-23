#!/usr/bin/env python3
"""시험 문제(::: quiz)의 문제지를 뽑고, 다른 사람이 푼 답을 정답과 맞춰 본다.

문제를 만든 사람은 자기 문제의 빈틈을 보지 못한다. 답과 해설을 떼어 낸 문제지만 보고 풀게 하면
답이 틀린 문제, 답이 둘로 갈리는 문제, 본문에 없는 것을 묻는 문제가 어긋난 답으로 드러난다.

사용법:
    quiz_sheet.py <slug> --pages 03,04 --out DIR      DIR/03.md, DIR/04.md에 문제지를 쓴다
    quiz_sheet.py <slug> --grade DIR/answers.txt      푼 답을 채점해 어긋난 것만 보여 준다

답안 파일은 한 줄에 하나씩 적는다. 번호는 문제지에 있는 것(장-차례)을 그대로 쓴다.
    03-1: 2
    03-9: ㄱ = 치환 / ㄴ = 전치
    03-10: 답이 둘이다. 1과 3이 모두 맞는다        (숫자로 시작하지 않으면 메모로 보고 그대로 보여 준다)
서술형과 실무형은 채점하지 않는다. 푼 사람이 채점 기준과 견줘 스스로 본다.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lint_study as lint  # noqa: E402


def load(root, slug, page):
    """쪽 하나의 문제 목록. page는 장 번호(03)나 파일 이름이다."""
    folder = os.path.join(root, "docs", "_study", slug)
    names = [f for f in sorted(os.listdir(folder)) if f.endswith(".md") and (f[:-3] == page or f.startswith(page + "-"))]
    if not names:
        sys.exit(f"그런 쪽이 없다: {page}")
    lines = open(os.path.join(folder, names[0]), encoding="utf-8").read().split("\n")
    _, start = lint.split_frontmatter(lines)
    title = next((l[2:] for l in lines[start:] if l.startswith("# ")), names[0])
    return names[0], title, lint.parse_quizzes(list(lint.scan_lines(lines, start)))


def sheet(page, title, quizzes):
    out = [f"# 문제지 {page}: {title}", "", "답과 해설은 뺐다. 번호마다 답을 적는다.", ""]
    for i, q in enumerate(quizzes, 1):
        at = q["answers"][0] if q["answers"] else q["end"]
        ask = [raw for ln, raw, _ in q["body"] if ln < at]
        out += [f"## {page}-{i} ({q['info']})", "", "\n".join(ask).strip(), ""]
    return "\n".join(out) + "\n"


def tidy(text):
    return re.sub(r"\s+", " ", text.replace("`", "").replace("**", "")).strip()


def same(mine, accept):
    """화면(QuizItem.vue)과 같은 규칙으로 견준다. 옵션이 든 명령은 대소문자까지, 맨 앞의 붙임표는 부호로 본다."""
    if re.search(r"(^|\s)--?[^\W\d_]", accept):
        return tidy(mine) == tidy(accept)

    def squash(t):
        return tidy(t).lower().replace(" ", "")

    def loosen(t):
        return re.sub(r"[_·.()]|(?!^)-", "", squash(t))

    words = re.fullmatch(r"[^\W_(]?[\w\s\-_·.()]*", accept) and not accept.startswith("-")
    return squash(mine) == squash(accept) or bool(words and loosen(mine) == loosen(accept))


def accepted(mine, accepts):
    """'티켓 발급 서버(TGS)'처럼 이름과 줄임말을 함께 적으면 괄호 앞과 안이 저마다 정답일 때 맞다(화면과 같다)."""
    def one(part):
        return any(same(part, a) for a in accepts)

    pair = re.fullmatch(r"([^()]+)\(([^()]+)\)", tidy(mine))
    # 정식 이름에 쉼표가 든 것(SOAR의 영어 이름)은 괄호 안을 통째로 먼저 견준다
    return one(mine) or bool(pair and one(pair.group(1)) and (
        one(pair.group(2)) or all(one(p) for p in pair.group(2).split(","))))


def blanks(text):
    """'ㄱ = A | B / ㄴ = C'를 {'ㄱ': [A, B], 'ㄴ': [C]}로. 빈칸이 하나면 열쇠가 ''다."""
    found = {}
    for part in re.split(r"\s*/\s+(?=[^=|/]{1,8}=)", text):
        m = re.match(r"^\(?([^=|()]{1,8}?)\)?\s*=\s*(.*)$", part.strip(), re.S)
        key, value = (m.group(1).strip(), m.group(2)) if m else ("", part)
        found[key] = [v.strip() for v in re.split(r"\s+\|\s+", value) if v.strip()]
    return found


def grade(root, slug, path):
    given = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^\s*[-*]?\s*([0-9A-Za-z-]+)-(\d+)\s*[:：]\s*(.+?)\s*$", line)
        if m:
            given[(m.group(1), int(m.group(2)))] = m.group(3)
    if not given:
        sys.exit("답안을 읽지 못했다. '03-1: 2'처럼 한 줄에 하나씩 적는다")

    right = wrong = 0
    for page in sorted({p for p, _ in given}):
        name, _, quizzes = load(root, slug, page)
        for i, q in enumerate(quizzes, 1):
            mine, key = given.get((page, i)), q["answer"]
            where = f"{page}-{i} ({name}:{q['line']}, {q['info']})"
            if key == "서술":
                continue
            if mine is None:
                print(f"[안 풂] {where}")
                wrong += 1
                continue
            if q["choices"]:
                ok = mine.strip().rstrip("번.") == key
            else:
                want, got = blanks(key), blanks(mine)
                ok = set(want) == set(got) and all(any(accepted(g, want[k]) for g in got[k]) for k in want)
            if ok:
                right += 1
            else:
                wrong += 1
                print(f"[어긋남] {where}\n    푼 답: {mine}\n    정답:  {key}")
    print(f"\n맞은 것 {right}, 어긋난 것 {wrong}")
    return wrong


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--pages", help="쉼표로 나눈 장 번호. 예: 03,04")
    ap.add_argument("--out", help="문제지를 쓸 디렉터리")
    ap.add_argument("--grade", metavar="FILE", help="푼 답을 적은 파일")
    ap.add_argument("--root")
    args = ap.parse_args()
    root = args.root or lint.find_root(os.getcwd()) or lint.find_root(os.path.dirname(os.path.abspath(__file__)))

    if args.grade:
        sys.exit(1 if grade(root, args.slug, args.grade) else 0)
    if not (args.pages and args.out):
        ap.error("--pages와 --out을 함께 주거나 --grade를 쓴다")
    os.makedirs(args.out, exist_ok=True)
    for page in args.pages.split(","):
        name, title, quizzes = load(root, args.slug, page.strip())
        path = os.path.join(args.out, f"{page.strip()}.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(sheet(page.strip(), title, quizzes))
        print(f"{path}: {len(quizzes)}문제")


if __name__ == "__main__":
    main()
