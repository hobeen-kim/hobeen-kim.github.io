#!/usr/bin/env python3
"""장 번호가 바뀐 스터디의 링크를 새 번호로 옮긴다.

사용법:
    python3 .claude/skills/study-supplement/scripts/fix_chapter_links.py <slug> [--write] [--map 옛이름=새이름 ...]

파일 이름에서 번호를 뺀 부분(07-pkce의 pkce)으로 지금 파일을 찾는다. 그래서 몇 번을 돌려도 결과가 같다.
지금 이름은 집필 지침 .claude/study/<slug>/guide.md의 파일 표에서 먼저 읽고, 없으면 폴더의 파일에서 읽는다.
이름까지 바뀐 장은 --map 26-future=27-par-rar-fapi 처럼 알려 준다.

고치는 것:
    1. /study/<slug>/NN-이름 의 번호 (docs/_study, docs/_posts, 용어 사전)
    2. 링크 글자 안의 "N장"이 파일 번호와 다를 때 그 숫자
고치지 않고 보여 주기만 하는 것:
    링크 없이 글로만 적은 "N장". 어느 장을 말하는지는 사람이 봐야 안다.

redirects.js는 옛 주소를 일부러 담고 있으므로 건드리지 않는다. --write가 없으면 바뀔 줄만 보여 준다.
"""
import argparse
import pathlib
import re
import sys


def root_dir():
    p = pathlib.Path.cwd()
    while p != p.parent and not (p / "docs" / "_study").is_dir():
        p = p.parent
    return p


def current_names(root, slug):
    guide = root / ".claude" / "study" / slug / "guide.md"
    names = []
    if guide.is_file():
        names = re.findall(r"^\| \d\d \| (\d\d-[a-z0-9-]+) \|", guide.read_text(encoding="utf-8"), re.M)
    if not names:
        names = [p.stem for p in (root / "docs" / "_study" / slug).glob("[0-9][0-9]-*.md")]
    return {n.split("-", 1)[1]: n for n in names}


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("slug")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--map", nargs="*", default=[])
    a = ap.parse_args()
    root = root_dir()
    names = current_names(root, a.slug)
    if not names:
        sys.exit("지금 장 이름을 찾지 못했다")
    renamed = dict(m.split("=", 1) for m in a.map)

    def new_name(old):
        if old in renamed:
            return renamed[old]
        return names.get(old.split("-", 1)[1], old)

    link = re.compile(rf"(/study/{re.escape(a.slug)}/)(\d\d-[a-z0-9-]+)")
    label = re.compile(rf"(?<!!)\[([^\]\n]*)\]\((/study/{re.escape(a.slug)}/(\d\d)-[a-z0-9-]+[^)\s]*)\)")

    def fix_label(m):
        text, num = m.group(1), int(m.group(3))
        named = re.findall(r"(?<![\d~])(\d{1,2})장", text)
        if len(named) == 1 and int(named[0]) != num:
            text = re.sub(r"(?<![\d~])\d{1,2}장", f"{num}장", text, count=1)
        return f"[{text}]({m.group(2)})"

    files = [*(root / "docs" / "_study").rglob("*.md"), *(root / "docs" / "_posts").rglob("*.md"),
             *(root / "docs" / ".vuepress" / "data" / "glossary").glob("*.js")]
    changed = 0
    for p in sorted(files):
        old = p.read_text(encoding="utf-8")
        new = label.sub(fix_label, link.sub(lambda m: m.group(1) + new_name(m.group(2)), old))
        if new == old:
            continue
        changed += 1
        print(p.relative_to(root))
        for i, (x, y) in enumerate(zip(old.split("\n"), new.split("\n")), 1):
            if x != y:
                for before, after in zip(label.findall(x) or [("", x[:80], "")], label.findall(y) or [("", y[:80], "")]):
                    if before != after:
                        print(f"  {i}: [{before[0]}]({before[1]}) => [{after[0]}]({after[1]})")
        if a.write:
            p.write_text(new, encoding="utf-8")
    print(f"파일 {changed}개" + (" 고침" if a.write else " (--write를 붙이면 고친다)"))

    print("\n링크 없이 글로만 적은 장 번호(직접 본다):")
    for p in sorted((root / "docs" / "_study" / a.slug).glob("*.md")):
        for i, line in enumerate(p.read_text(encoding="utf-8").split("\n"), 1):
            bare = re.sub(r"\[[^\]]*\]\([^)]*\)", "", line)
            for m in re.finditer(r"(?<![\d~.])(\d{1,2})장", bare):
                print(f"  {p.name}:{i}: …{bare[max(0, m.start() - 25):m.end() + 15].strip()}…")


if __name__ == "__main__":
    main()
