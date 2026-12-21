#!/usr/bin/env python3
"""개편 전 판에 있던 사실이 새 판에 남아 있는지 본다.

장을 나누거나 통째로 다시 쓰면 숫자, 식별자, 출처 링크가 조용히 빠진다. 이 스크립트는
옛 판(git의 한 시점)에서 사실 후보를 뽑아, 지금 작업 트리의 같은 스터디 어디에도 없는 것을
옛 줄과 함께 보여 준다. 빠진 것이 모두 잘못은 아니다. 틀려서 고친 값, 일부러 뺀 내용도
여기에 나온다. 목록을 하나씩 보고 "옮겼다, 고쳤다, 뺐다"를 정하는 것이 목적이다.

사용법:
    python3 .claude/skills/study-supplement/scripts/check_preserve.py <slug> [옵션]

옵션:
    --base REF     비교할 옛 판(기본 HEAD). 개편을 시작하기 전 커밋을 준다.
    --also SLUG    새 판을 찾을 때 함께 볼 다른 스터디(내용을 그쪽으로 옮겼을 때). 여러 번 쓸 수 있다.
    --code         코드 블록 안의 식별자도 뽑는다(기본은 본문과 인라인 코드만).
    --only FILE ... 옛 판에서 이 파일들의 사실만 본다. 여러 명이 장을 나눠 고칠 때 자기 몫만 볼 수 있다.
    --within       새 판을 --only 로 준 파일들 안에서만 찾는다. 스터디의 다른 쪽에 남아 있어도 없는
                   것으로 친다. 부록처럼 그 쪽에 있어야 하는 사실이 옮겨 갔는지 볼 때 쓴다.
    --full         파일마다 모두 보여 준다(기본은 파일마다 15건).

뽑는 것:
    식별자  대문자나 숫자가 든 영문 낱말(PGN, EXPLAIN, innodb_buffer_pool_size), 인라인 코드 안의 낱말
    수치    단위가 붙은 수(250 kbit/s, 8바이트, 40분), 세 자리 이상 수, 16진수
    링크    바깥 주소(http, https)
장 번호, 절 번호처럼 개편하면 당연히 바뀌는 수는 뽑지 않는다.
"""
import argparse
import os
import re
import subprocess
import sys
from collections import defaultdict

RE_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
RE_URL = re.compile(r"https?://[^\s)>\]\"'`]+")
RE_INLINE_CODE = re.compile(r"`([^`\n]+)`")
RE_WORD = re.compile(r"(?<![A-Za-z0-9_])[A-Za-z][A-Za-z0-9_.+#-]*[A-Za-z0-9+#]|(?<![A-Za-z0-9_])[A-Z](?![A-Za-z0-9_])")
RE_CODE_WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_.:-]{2,}[A-Za-z0-9_]")
RE_HEX = re.compile(r"\b0x[0-9A-Fa-f]{2,}\b")
# 단위는 실제 단위만 받는다. "8장에서", "3.1 NOTE"처럼 수 뒤에 그냥 낱말이 온 것을 걸러 낸다
KO_UNITS = "바이트|비트|밀리초|마이크로초|나노초|시간|개월|페이지|세대"
KO_UNITS_ATTACHED = "초|분|일|주|년|배|원|명|건|행|회|만|억|천"   # 한 글자 단위는 수에 붙여 쓴 것만("7 원문" 제외)
EN_UNITS = (r"%|°C|°|[kM]?bit/s|[kMG]?bps|bits?|bytes?|[KMGT]i?B|[kmµun]?s|[kMG]?Hz|m?V|m?A|m?W|[kcm]?m|px|x")
NUMBER = r"\d+(?:,\d{3})*(?:\.\d+)?"
RE_NUM_UNIT = re.compile(r"(?<![\w.])" + NUMBER + r"(?:\s?(?:" + EN_UNITS + r")(?![A-Za-z])|\s?(?:" + KO_UNITS
                         + r")|(?:" + KO_UNITS_ATTACHED + r"))")
RE_BIG_NUM = re.compile(r"(?<![\w.,])(?:\d{3,}|\d{1,3}(?:,\d{3})+)(?:\.\d+)?(?![\w])")
COMMON_WORDS = {"The", "This", "That", "It", "In", "On", "If", "No", "Yes", "OK", "A", "I"}


def git(root, *args):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} 실패: {r.stderr.strip()}")
    return r.stdout


def body_lines(text, with_code):
    """(줄번호, 줄, 코드 블록 안인지). frontmatter는 건너뛴다."""
    lines = text.split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    fence = False
    for i in range(start, len(lines)):
        if RE_FENCE.match(lines[i]):
            fence = not fence
            continue
        if fence and not with_code:
            continue
        yield i + 1, lines[i], fence


def compact(s):
    return re.sub(r"[\s,]", "", s)


def tokens(line, in_code):
    """줄 하나에서 (분류, 원래 표기, 찾을 때 쓸 정규화 값)을 뽑는다."""
    out = []
    for m in RE_URL.finditer(line):
        url = m.group(0).rstrip(".,;:")
        out.append(("링크", url, url))
    rest = RE_URL.sub(" ", line)
    rest = re.sub(r"\]\(/[^)]*\)", "]", rest)          # 내부 링크 경로는 장 번호가 바뀌면 달라진다
    rest = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", rest)  # 그림 경로
    if in_code:
        for m in RE_CODE_WORD.finditer(rest):
            out.append(("식별자", m.group(0), m.group(0)))
        return out
    for span in RE_INLINE_CODE.findall(rest):
        for m in RE_CODE_WORD.finditer(span):
            out.append(("식별자", m.group(0), m.group(0)))
    prose = RE_INLINE_CODE.sub(" ", rest)
    for m in RE_WORD.finditer(prose):
        w = m.group(0)
        if len(w) >= 2 and w not in COMMON_WORDS and re.search(r"[A-Z0-9]", w):
            out.append(("식별자", w, w))
    for m in RE_HEX.finditer(rest):
        out.append(("수치", m.group(0), m.group(0).lower()))
    for m in RE_NUM_UNIT.finditer(prose):
        t = m.group(0).strip()
        out.append(("수치", t, compact(t)))
    for m in RE_BIG_NUM.finditer(prose):
        out.append(("수치", m.group(0), compact(m.group(0))))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--base", default="HEAD")
    ap.add_argument("--also", action="append", default=[])
    ap.add_argument("--code", action="store_true")
    ap.add_argument("--only", nargs="+", default=None, metavar="FILE")
    ap.add_argument("--within", action="store_true")
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()

    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    if not root:
        sys.exit("git 저장소 안에서 실행한다.")
    rel = f"docs/_study/{args.slug}"
    old_files = [p for p in git(root, "ls-tree", "-r", "--name-only", args.base, rel).split("\n")
                 if p.endswith(".md")]
    if not old_files:
        sys.exit(f"{args.base} 에 {rel} 의 마크다운이 없다.")
    if args.only:
        only = {os.path.basename(f) for f in args.only}
        old_files = [p for p in old_files if os.path.basename(p) in only]
        if not old_files:
            sys.exit(f"{args.base} 에 그런 파일이 없다: {', '.join(sorted(only))}")

    if args.within and not args.only:
        sys.exit("--within 은 --only 와 함께 쓴다.")
    new_text = ""
    for slug in [args.slug, *args.also]:
        d = os.path.join(root, "docs", "_study", slug)
        for f in sorted(os.listdir(d)):
            if f.endswith(".md") and not (args.within and f not in {os.path.basename(x) for x in args.only}):
                new_text += open(os.path.join(d, f), encoding="utf-8").read() + "\n"
    # 사전으로 옮긴 풀이도 새 판으로 친다
    gdir = os.path.join(root, "docs", ".vuepress", "data", "glossary")
    if os.path.isdir(gdir) and not args.within:
        for f in os.listdir(gdir):
            if f.endswith(".js"):
                new_text += open(os.path.join(gdir, f), encoding="utf-8").read() + "\n"
    new_compact = compact(new_text)
    new_lower = new_compact.lower()

    seen, missing, total = set(), defaultdict(list), defaultdict(int)
    for path in old_files:
        text = git(root, "show", f"{args.base}:{path}")
        for ln, line, in_code in body_lines(text, args.code):
            for kind, shown, key in tokens(line, in_code):
                if (kind, key) in seen:
                    continue
                seen.add((kind, key))
                total[kind] += 1
                found = (shown in new_text) if kind != "수치" else (key in new_compact or key in new_lower)
                if not found:
                    missing[os.path.basename(path)].append((ln, kind, shown, line.strip()))

    n_missing = sum(len(v) for v in missing.values())
    by_kind = defaultdict(int)
    for items in missing.values():
        for _, kind, _, _ in items:
            by_kind[kind] += 1
    print(f"옛 판({args.base}) 파일 {len(old_files)}개에서 사실 후보 {sum(total.values())}개를 뽑았다. "
          f"새 판에 없는 것 {n_missing}개.")
    print("분류별(없는 것/뽑은 것): " + ", ".join(f"{k} {by_kind[k]}/{total[k]}" for k in ("식별자", "수치", "링크")))
    for fname in sorted(missing):
        items = missing[fname]
        print(f"\n{fname}: {len(items)}건")
        for ln, kind, shown, line in (items if args.full else items[:15]):
            print(f"  {ln:>4} [{kind}] {shown}    | {line[:90]}")
        if not args.full and len(items) > 15:
            print(f"       그 밖에 {len(items) - 15}건 (--full 로 모두 본다)")


if __name__ == "__main__":
    main()
