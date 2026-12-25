#!/usr/bin/env python3
"""스터디 마크다운 기계 점검기.

사용법:
    python3 .claude/skills/study-add/scripts/lint_study.py <slug> [옵션]
    python3 .claude/skills/study-add/scripts/lint_study.py --all

옵션:
    --pending        집필 도중용. 같은 스터디 안에서 아직 없는 파일을 가리키는 링크와
                     prev/next를 ERROR 대신 WARN으로 낮춘다. 목차(.claude/study/<slug>/toc.md)에
                     없는 파일 이름은 그대로 ERROR다. 최종 점검에서는 뺀다.
    --changed [REF]  REF(기본 HEAD) 이후 바뀐 줄과 새 파일에서 나온 항목만 보여 준다.
                     기존 장을 보충할 때 쓴다. 옛 글의 묵은 항목에 묻히지 않는다.
    --only FILE ...  지정한 파일의 항목만 보여 준다.
    --full           같은 종류 항목을 줄이지 않고 모두 보여 준다(기본은 파일마다 종류별 3건).
    --all            모든 스터디를 돌고 스터디별 건수만 보여 준다.
    --root DIR       저장소 루트(기본: 현재 위치에서 위로 올라가며 찾는다).

수준:
    ERROR  반드시 고친다. 빌드 실패, 화면에서 깨지는 표기, 동작하지 않는 링크, 줄표.
    WARN   규칙에서 벗어났거나 의심스러운 것. 하나씩 보고 의도한 것만 남긴다.

점검 항목(괄호 안은 출력에 붙는 종류 이름):
- 형식: frontmatter 필수 키, h1, prev/next 체인, sidebar와 공부하기 목록 등록,
  확인 문제 또는 면접 질문, 다이어그램 2개 이상, light/dark 짝
- 빌드와 렌더링: <br/>, 본문의 여는 중괄호 두 개, GitHub callout, 체크박스, mermaid, 깨지는 굵게(bold-break),
  깨진 내부 링크, 링크 글자와 다른 장 번호(chapter-number), 없는 절을 가리키는 말(section-ref), 없는 이미지, 한글 앵커(ko-anchor), 겹치거나 짝이 안 맞는 컨테이너(container-nest)
- 문체: 줄표(dash), 경어체(honorific), 학습 목표 개수와 동사(objective-*), 같은 예고 문장 틀(frame-opener),
  비유의 한계를 알리는 문장(analogy-limit), 네비에 안 나오는 심화 제목(deep-heading), 되풀이되는 문장(repeat-sentence), 표 앞의 같은 틀(lead-frame), 가운뎃점, 굵게, 화살표 밀도와 굵은 머리말 목록, 긴 문장
- 분량: 장 길이(chapter-long), alt와 description 길이
- 문제(::: quiz): 갈래(확인, 기출, 예상)와 회차와 배점, "답:" 줄, 보기 네 개, 겹친 보기, 해설, 채점 기준(quiz), 기출과 예상과
  필기와 실기의 균형, 정답 번호의 쏠림(quiz-balance), 다른 장과 겹친 물음(quiz-same)
- 표: 열 수, 긴 칸, 2열 풀이 표, 머리칸 이름, 숫자 열 정렬, 표 앞 문장, 행 수 (table-*)
- 용어 사전: 등록 여부와 사전 항목의 see 경로(glossary)

종료 코드: 보여 준 항목에 ERROR가 하나라도 있으면 1.
"""
import argparse
import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict

FM_KEYS = ("title", "description", "date", "tags")
CHAPTER_FM_KEYS = ("prev", "next")

# 밀도 기준. references/writing-style.md, references/tables.md의 숫자와 맞춘다
MAX_CHAPTER_LINES = 700      # 면접 질문 절을 뺀 줄 수
MAX_ALT = 100
MAX_DESCRIPTION = 150
MAX_OBJECTIVES = 5
MAX_TABLE_COLS = 4
# 휴대폰 폭에서 한 칸이 다섯 줄을 넘지 않는 한계(열 수별). 한글은 1, 영문과 숫자는 0.55로 센다
MAX_CELL = {1: 50, 2: 50, 3: 30}
MAX_CELL_WIDE = 20
MAX_TABLE_ROWS = 15
MAX_LEAD_FRAMES = 3          # 표나 그림을 부르는 같은 틀의 문장
MIN_PROSE_FOR_DENSITY = 2000  # 이보다 짧은 장은 밀도를 재지 않는다
DENSITY = {                   # 종류: (1만 자당 상한, 메시지)
    "dot-density": (15, "가운뎃점이 1만 자당 {n}번이다(기준 {limit}). '와, 또는'으로 풀어 쓴다"),
    "bold-density": (20, "굵게가 1만 자당 {n}번이다(기준 {limit}). 굵게는 그 절에서 처음 정의하는 용어에만 쓴다"),
    "arrow-density": (10, "화살표가 1만 자당 {n}번이다(기준 {limit}). 순서와 인과는 문장으로 쓴다. "
                          "표기법으로 쓰는 화살표는 그대로 둔다"),
}

RE_QUIZ = re.compile(r"^\s*(:{3,})\s*quiz(?:\s+(.*))?$")
RE_QUIZ_ANSWER = re.compile(r"^답\s*[:：]\s*(.+)$")
RE_QUIZ_CHOICE = re.compile(r"^(\d+)[.)]\s+(.*)$")
RE_QUIZ_ROUND = re.compile(r"20\d\d년 \d+회 (필기|실기)")

RE_LEAD_FRAME = re.compile(r"(이렇다|다음과 같다|아래와 같다)[.]?$")
RE_BR = re.compile(r"<br\s*/>")
RE_MUSTACHE = re.compile(r"\{\{")
RE_CALLOUT = re.compile(r"^\s*>\s*\[!(TIP|NOTE|INFO|WARNING|IMPORTANT|CAUTION)\]", re.I)
RE_HONORIFIC = re.compile(r"(입니다|합니다|습니다|됩니다|있어요|해요|하세요|십시오)(?=[.!?]|\s*$)")
RE_QUOTED = re.compile(r"\"[^\"\n]*\"|“[^”\n]*”|'[^'\n]*'|‘[^’\n]*’")
RE_TASK = re.compile(r"^\s*[-*]\s+\[[ xX]\]\s")
RE_IMG = re.compile(r"!\[([^\]]*)\]\((/images/[^)\s]+)\)")
RE_IMG_ANY = re.compile(r"!\[[^\]]*\]\([^)]*\)")
RE_LINK = re.compile(r"(?<!!)\[[^\]]*\]\((/(?:study|posts)/[^)\s]*)\)")
# 링크 글자의 장 번호와 파일 번호: [7장](/study/oauth/07-pkce)
RE_CHAPTER_LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(/study/[a-z0-9-]+/(\d\d)-[a-z0-9-]+[^)]*\)")
# 확장자 없는 RFC 주소는 안내 쪽(/info/)으로 넘어가면서 절 앵커를 잃는다
RE_RFC_LINK = re.compile(r"https?://(?:www\.rfc-editor\.org/rfc/rfc\d+(?!\d|\.html)|(?:datatracker|tools)\.ietf\.org/(?:doc/)?html/rfc\d+(?!\d))")
RE_KO_ANCHOR = re.compile(r"\]\((?:/[^)\s#]*)?#[^)\s]*[가-힣][^)\s]*\)")
RE_INLINE_CODE = re.compile(r"`[^`\n]*`")
RE_FENCE_OPEN = re.compile(r"^\s*(`{3,}|~{3,})")
RE_FENCE_CLOSE = re.compile(r"^\s*(`{3,}|~{3,})\s*$")
RE_DASH = re.compile("[\u2014\u2015]")
RE_BOLD = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*")
RE_TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$")
RE_TABLE_DELIM = re.compile(r"^\s*\|?\s*:?-{2,}")
RE_LIST = re.compile(r"^(\s*)([-*+]|\d+\.)\s+(.*)$")
RE_FRAME = re.compile(r"^이 (절|장)(에서는|에서|은)\s")
# "비유가 맞지 않는 곳도 있다", "비유와 다른 점도 있다", "이 비유는 여기까지만 맞다" 같은 안내 문장
RE_ANALOGY_LIMIT = re.compile(r"비유(가|와|는|도|의)?\s?[^.\n]{0,12}(맞지 않|다른 점|어긋|틀어지|까지만 맞)")
RE_OBJECTIVE_VERB = re.compile(
    r"(안다|이해한다|이해할 수 있다|알 수 있다|파악한다|익힌다|배운다|학습한다|살펴본다|알아본다)\.?$")
RE_NUMERIC = re.compile(r"^(?!\d+\.\d+\.\d+)[-+~]?\d[\d,._]*\s*(%|[A-Za-z/]{1,8})?$")  # IP 주소와 판 번호는 뺀다
RE_SECTION = re.compile(r"^## (\d+)\.\s")
# "3절", "5장 2절", "[56장](…) 4절과 6절". 링크는 @파일@로 바꿔 놓고 찾는다
RE_SECTION_REF = re.compile(r"(?:(@[^@\n]*@|(?<!\d)\d{1,3}장)(?:의|에서|,)?\s*)?"
                            r"((?<![\d제.])\d{1,2}절(?![기판반])(?:\s*(?:과|와|,|이나|부터|하고|~)\s*\d{1,2}절(?![기판반]))*)")
RE_STUDY_LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(/study/([a-z0-9-]+)/([a-z0-9-]*)[^)]*\)")
GENERIC_HEADERS = {"항목", "구분"}


def find_root(start):
    cur = os.path.abspath(start)
    while cur != "/":
        if os.path.isdir(os.path.join(cur, "docs", ".vuepress")):
            return cur
        cur = os.path.dirname(cur)
    return None


def split_frontmatter(lines):
    """frontmatter dict, 본문 시작 줄 인덱스(0-based) 반환."""
    if not lines or lines[0].strip() != "---":
        return None, 0
    fm = {}
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return fm, i + 1
        m = re.match(r"^([A-Za-z_]+):\s*(.*)$", lines[i])
        if m:
            fm[m.group(1)] = m.group(2).strip().strip("'\"")
    return None, 0


def scan_lines(lines, start):
    """본문 줄을 (줄번호, 원문, 코드 펜스 안인지)로 돌려준다. 펜스 표시 줄도 '안'으로 친다."""
    fence = None
    for i in range(start, len(lines)):
        line = lines[i]
        if fence is None:
            m = RE_FENCE_OPEN.match(line)
            if m:
                fence = (m.group(1)[0], len(m.group(1)))
                yield i + 1, line, True
                continue
            yield i + 1, line, False
        else:
            m = RE_FENCE_CLOSE.match(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1]:
                fence = None
            yield i + 1, line, True


def is_punct(ch):
    return unicodedata.category(ch)[0] in "PS"


def is_word(ch):
    return not ch.isspace() and not is_punct(ch)


def broken_bold(raw):
    """**굵게**가 화면에 별표 그대로 남는 자리가 있는지 본다.

    **굵게**한글 은 정상이다. 굵게 안쪽이 괄호, 따옴표, 백틱, % 같은 기호로 끝나고 바로 글자가
    붙거나, 기호로 시작하는데 바로 앞에 글자가 붙어 있을 때만 깨진다(CommonMark의 구분자 규칙).
    """
    text = RE_INLINE_CODE.sub("`", raw)
    for m in RE_BOLD.finditer(text):
        before = text[m.start() - 1] if m.start() > 0 else " "
        after = text[m.end()] if m.end() < len(text) else " "
        inner = m.group(1)
        if is_punct(inner[-1]) and is_word(after):
            return True
        if is_punct(inner[0]) and is_word(before):
            return True
    return False


def visible(text):
    """마크다운 표기를 걷어 낸, 화면에 보이는 글자."""
    text = RE_IMG_ANY.sub("", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"</?[A-Za-z][^>]*>", "", text)
    return text.replace("`", "").replace("**", "").strip()


def split_cells(row):
    row = row.replace("\\|", "\0").strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    return [c.replace("\0", "|").strip() for c in row.split("|")]


def width(text):
    """화면 폭으로 센 길이. 한글 한 글자가 1, 영문과 숫자가 0.55다."""
    return sum(1.0 if ord(ch) > 0x2E80 else 0.55 for ch in text)


def cell_len(cell):
    return max((width(visible(part)) for part in re.split(r"<br\s*/?>", cell)), default=0)


def parse_tables(body):
    """코드 펜스 밖의 표를 찾는다. body는 scan_lines 결과 목록."""
    tables, i = [], 0
    while i < len(body) - 1:
        ln, line, fenced = body[i]
        if not fenced and RE_TABLE_ROW.match(line) and not body[i + 1][2] \
                and RE_TABLE_DELIM.match(body[i + 1][1]):
            j = i + 2
            while j < len(body) and not body[j][2] and RE_TABLE_ROW.match(body[j][1]):
                j += 1
            prev = next((body[k][1].strip() for k in range(i - 1, max(i - 4, -1), -1)
                         if body[k][1].strip()), "")
            tables.append({
                "line": ln, "end": body[j - 1][0],
                "header": split_cells(line), "delim": split_cells(body[i + 1][1]),
                "rows": [split_cells(body[k][1]) for k in range(i + 2, j)], "prev": prev,
            })
            i = j
        else:
            i += 1
    return tables


def check_tables(tables, add):
    for t in tables:
        span = (t["line"], t["end"])
        header, rows = t["header"], t["rows"]
        ncol = len(header)

        def warn(rule, msg):
            add("WARN", t["line"], rule, msg, span)

        if ncol > MAX_TABLE_COLS:
            warn("table-cols", f"{ncol}열 표. 휴대폰 폭에서는 5열부터 거의 다 화면 밖으로 넘친다. "
                               "표를 둘로 나누거나 필요한 열만 남긴다")
        if rows and visible(header[0]) in GENERIC_HEADERS:
            warn("table-header", f"첫 머리칸 이름이 '{visible(header[0])}'이다. 그 열에 실제로 담긴 것의 이름을 쓴다")
        elif any(not visible(h) for h in header):
            warn("table-header", "빈 머리칸이 있다. 열마다 이름을 붙인다")
        if t["prev"].startswith("#"):
            warn("table-leadin", "제목 바로 아래에 표가 온다. 무엇을 보여 주는 표인지 한 문장을 먼저 쓴다")
        if len(rows) > MAX_TABLE_ROWS:
            warn("table-rows", f"{len(rows)}행 표. {MAX_TABLE_ROWS}행을 넘으면 나눌 수 있는지 본다")

        second = [cell_len(r[1]) for r in rows if len(r) > 1 and visible(r[1])]
        longest = max((cell_len(c) for r in rows for c in r), default=0)
        if ncol == 2 and len(second) >= 2 and sum(second) / len(second) > 30:
            warn("table-2col-prose", "2열인데 둘째 칸이 문장이다. 목록이나 소제목과 문단으로 쓴다")
        elif longest > MAX_CELL.get(ncol, MAX_CELL_WIDE):
            warn("table-long-cell", f"{ncol}열 표인데 가장 긴 칸이 {longest:.0f}자다(한계 {MAX_CELL.get(ncol, MAX_CELL_WIDE)}자). "
                                    "칸에는 짧은 구절만 두고 문장은 표 밖 문단으로 뺀다")

        for ci in range(1, ncol):
            col = [visible(r[ci]) for r in rows if ci < len(r)]
            col = [c for c in col if c and c not in ("-", "NULL", "null")]
            numeric = [c for c in col if RE_NUMERIC.match(c)]
            if len(col) >= 3 and len(numeric) >= 0.9 * len(col):
                delim = t["delim"][ci] if ci < len(t["delim"]) else ""
                if not delim.endswith(":"):
                    warn("table-num-align", f"'{visible(header[ci])}' 열은 숫자인데 오른쪽 정렬이 아니다. "
                                            "구분 줄의 그 칸을 ---: 로 쓴다")
                    break


def prose_units(body, table_lines):
    """문장을 세는 데 쓸 산문 조각을 (줄번호, 목록 항목인지, 원문, 보이는 글자)로 돌려준다."""
    units = []
    for ln, line, fenced in body:
        if fenced or ln in table_lines:
            continue
        s = line.strip()
        if not s or s.startswith(("#", ":::", "![", ">", "@tab")):
            continue
        if s.startswith("<") and not s.startswith(("<strong>", "<code>", "<em>")):
            continue
        m = RE_LIST.match(line)
        raw = m.group(3) if m else s
        text = visible(RE_INLINE_CODE.sub("C", raw))
        if text:
            units.append((ln, bool(m), raw, text))
    return units


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+", text) if len(s.strip()) >= 4]


def parse_quizzes(body):
    """::: quiz 블록을 찾아 줄 범위, 첫 줄의 설명, 답, 보기, 해설 글자 수를 돌려준다."""
    quizzes, cur, colons = [], None, 0
    for ln, raw, fenced in body:
        if cur is None:
            m = None if fenced else RE_QUIZ.match(raw)
            if m:
                colons = len(m.group(1))
                cur = {"line": ln, "info": (m.group(2) or "").strip(), "body": []}
            continue
        m = None if fenced else re.match(r"^\s*(:{3,})\s*$", raw)
        if m and len(m.group(1)) >= colons:
            cur["end"] = ln
            quizzes.append(cur)
            cur = None
        else:
            cur["body"].append((ln, raw, fenced))
    for q in quizzes:
        rows = q["body"]
        at = [i for i, (_, raw, fenced) in enumerate(rows) if not fenced and RE_QUIZ_ANSWER.match(raw)]
        q["answers"] = [rows[i][0] for i in at]
        q["answer"], q["choices"], q["explain"], q["stem"], q["loose"], q["after"] = None, [], "", "", False, []
        if len(at) != 1:
            continue
        i = at[0]
        q["answer"] = RE_QUIZ_ANSWER.match(rows[i][1]).group(1).replace("`", "").strip()
        q["loose"] = (i > 0 and rows[i - 1][1].strip() != "") or (i + 1 < len(rows) and rows[i + 1][1].strip() != "")
        q["after"] = rows[i + 1:]
        q["explain"] = visible("\n".join(raw for _, raw, _ in q["after"])).strip()
        # 답 바로 앞에 이어진 번호 목록이 보기다. 보기 안의 들여 쓴 줄은 그 보기에 딸린 것이다.
        # 답이 번호가 아니면 그 목록은 보기가 아니라 나눠 물은 물음이다
        ask = rows[:i]
        first = next((n for n, (_, raw, fenced) in enumerate(ask) if not fenced and re.match(r"^1[.)]\s", raw)
                      and not any(not f and r.strip() and not RE_QUIZ_CHOICE.match(r) and not r.startswith(" ")
                                  for _, r, f in ask[n:])), None) if re.fullmatch(r"\d", q["answer"]) else None
        if first is not None:
            for _, raw, fenced in ask[first:]:
                m = None if fenced else RE_QUIZ_CHOICE.match(raw)
                if m:
                    q["choices"].append(m.group(2).strip())
        q["stem"] = visible(" ".join(raw.strip() for _, raw, _ in ask[:first])).strip()
    return quizzes


def check_rubric(q, info, add):
    """서술형과 실무형의 채점 기준. "채점 기준(4점씩)" 다음의 목록 수와 점수를 곱하면 배점이 되어야 한다."""
    rows = [raw.strip() for _, raw, fenced in q["after"] if not fenced]
    at = next((i for i, r in enumerate(rows) if re.match(r"^[*\s]*채점 기준", r)), None)
    if at is None:
        add("WARN", q["line"], "quiz", "채점 기준이 없다. \"채점 기준(4점씩)\" 한 줄과 꼭 들어가야 할 말의 목록을 적는다")
        return
    items = [r for r in rows[at + 1:] if re.match(r"^[-*]\s", r)]
    each, total = re.search(r"(\d+)점씩", rows[at]), re.search(r"(\d+)점\s*$", info)
    if each and total and int(each.group(1)) * len(items) != int(total.group(1)):
        add("WARN", q["line"], "quiz", f"채점 기준이 {each.group(1)}점씩 {len(items)}개인데 배점은 {total.group(1)}점이다")


def check_quizzes(quizzes, fname, in_exam, add):
    for q in quizzes:
        ln, info = q["line"], q["info"]
        kind = info.split()[0] if info else ""
        if kind not in ("기출", "예상", "확인"):
            add("ERROR", ln, "quiz", "::: quiz 다음의 첫 낱말은 확인이다. 시험을 준비하는 스터디에서는 기출이나 예상이다")
        if kind == "기출" and not RE_QUIZ_ROUND.search(info):
            add("ERROR", ln, "quiz", "기출에는 회차를 적는다. 예: ::: quiz 기출 2020년 1회 필기")
        if kind != "확인" and not re.search(r"필기|실기", info):
            add("ERROR", ln, "quiz", "필기인지 실기인지 적는다. 실기는 단답형, 서술형, 실무형까지 적는다")
        if len(q["answers"]) != 1:
            add("ERROR", ln, "quiz", f"\"답:\" 줄이 {len(q['answers'])}개다. 하나만 둔다")
            continue
        if q["loose"]:
            add("ERROR", q["answers"][0], "quiz", "\"답:\" 줄의 앞뒤에 빈 줄을 둔다")
        if len(q["explain"]) < 30:
            add("WARN", ln, "quiz", "해설이 없거나 한마디뿐이다. 왜 그 답인지, 헷갈리는 보기는 왜 아닌지 적는다")
        if "실기" in info and not re.search(r"\d+점\s*$", info):
            add("WARN", ln, "quiz", "실기 문제는 첫 줄 끝에 배점을 적는다. 예: ::: quiz 예상 실기 단답형 3점")
        essay = re.search(r"서술형|실무형", info)
        if essay and q["answer"] != "서술":
            add("ERROR", ln, "quiz", f"{essay.group(0)}은 \"답: 서술\"로 적고 그 아래에 모범 답안과 채점 기준을 쓴다")
        elif not essay and q["answer"] == "서술":
            add("ERROR", ln, "quiz", "\"답: 서술\"은 서술형과 실무형에만 쓴다")
        elif "필기" in info and not re.fullmatch(r"\d", q["answer"]):
            add("ERROR", ln, "quiz", "필기 문제의 답은 번호다. 보기 네 개를 두고 \"답: 3\"처럼 적는다")
        if essay:
            first_line = next((raw.strip() for _, raw, _ in q["after"] if raw.strip()), "")
            if re.match(r"^[*#\s]*모범 답안", first_line):
                add("WARN", ln, "quiz", "\"모범 답안\"이라는 제목은 화면이 붙인다. 글에서는 답안의 내용으로 바로 시작한다")
            check_rubric(q, info, add)
        if "단답형" in info and re.fullmatch(r"\d", q["answer"]):
            if q["choices"]:
                add("ERROR", ln, "quiz", "단답형인데 바로 앞의 번호 목록 때문에 객관식으로 바뀐다. 목록을 붙임표로 적는다")
        elif re.fullmatch(r"\d", q["answer"]):
            n = len(q["choices"])
            if n != 4:
                add("ERROR", ln, "quiz", f"답이 번호인데 바로 앞의 보기가 {n}개다. 1.부터 4.까지 네 개를 적는다")
            elif not 1 <= int(q["answer"]) <= 4:
                add("ERROR", ln, "quiz", f"답 {q['answer']}번이 보기에 없다")
            if len(set(q["choices"])) < n:
                add("ERROR", ln, "quiz", "똑같은 보기가 있다")
    if not quizzes or in_exam:
        return
    infos = [q["info"] for q in quizzes]
    if not all(i.startswith("확인") for i in infos):
        for word, what in (("기출", "기출문제"), ("예상", "직접 만든 문제")):
            if not any(i.startswith(word) for i in infos):
                add("WARN", 0, "quiz-balance", f"{what}가 없다")
        for word in ("필기", "실기"):
            if not any(word in i for i in infos):
                add("WARN", 0, "quiz-balance", f"{word}를 준비하는 문제가 없다")
    picks = [q["answer"] for q in quizzes if q["choices"]]
    if len(picks) >= 3 and len(set(picks)) <= 1:
        add("WARN", 0, "quiz-balance", f"객관식 {len(picks)}문제의 답이 모두 {picks[0]}번이다")


def interview_span(lines):
    """'## 면접 질문' 절의 (시작, 끝) 줄 인덱스. 없으면 None. 접힌 답은 본문 길이에서 뺀다."""
    start = next((i for i, l in enumerate(lines) if re.match(r"^## 면접 질문\s*$", l)), None)
    if start is None:
        return None
    depth = 0
    for i in range(start + 1, len(lines)):
        l = lines[i]
        if depth == 0 and (l.startswith("## ") or re.match(r"^:::\s*(info|tip|warning)\b", l)):
            return start, i
        if re.match(r"^:::\s*\S", l):
            depth += 1
        elif re.match(r"^:::\s*$", l) and depth > 0:
            depth -= 1
    return start, len(lines)


def section_counts(study_dir, files):
    """쪽마다 번호 붙은 절(## 1. …)의 마지막 번호. 장 번호로도 찾을 수 있게 담는다."""
    counts = {}
    for f in files:
        nums = [int(m.group(1)) for _, raw, fenced in scan_lines(open(os.path.join(study_dir, f), encoding="utf-8").read().split("\n"), 0)
                if not fenced and (m := RE_SECTION.match(raw))]
        if nums:
            counts[f] = max(nums)
            if re.match(r"\d\d-", f):
                counts[int(f[:2])] = max(nums)
    return counts


def check_section_refs(fname, body, ctx, add):
    """"3절", "5장 2절"이 정말 있는 절인지 본다. 절을 옮기거나 합쳤을 때 남는 실수다."""
    counts = ctx.get("sections", {})

    def check(ln, text, here):
        for m in RE_SECTION_REF.finditer(text):
            where = m.group(1)
            if where is None:
                last, name = counts.get(here), "이 장" if here == fname else here
            elif where.startswith("@"):
                last, name = counts.get(where[1:-1]), where[1:-1]
            else:
                last, name = counts.get(int(where[:-1])), where
            for no in re.findall(r"\d+", m.group(2)):
                if last and not 1 <= int(no) <= last:
                    add("WARN", ln, "section-ref", f"{name}의 {no}절이라고 했는데 그 장의 절은 {last}개다")

    for ln, raw, fenced in body:
        if fenced or raw.startswith("#") or "절" not in raw:
            continue
        raw = RE_INLINE_CODE.sub("", raw)

        def swap(m):
            if m.group(2) != ctx["slug"]:
                return "@@"
            target = (m.group(3) or "README") + ".md"
            check(ln, re.sub(r"\d{1,3}장", "", m.group(1)), target)
            return f"@{target}@"

        check(ln, visible(RE_STUDY_LINK.sub(swap, raw)), fname)


def lint_file(fname, lines, ctx):
    """파일 하나를 점검한다. 항목과, 스터디 단위 점검에 쓸 요약을 돌려준다."""
    issues = []

    def add(level, line, rule, msg, span=None):
        issues.append({"level": level, "file": fname, "line": line, "rule": rule, "msg": msg,
                       "span": span})

    slug, root, public = ctx["slug"], ctx["root"], ctx["public"]
    fm, start = split_frontmatter(lines)
    is_readme = fname == "README.md"
    # 번호로 시작하지 않는 쪽(부록, 시험 안내)은 장의 틀을 따지지 않는다
    is_appendix = not is_readme and not re.match(r"\d\d-", fname)
    is_chapter = not is_readme and not is_appendix

    if fm is None:
        add("ERROR", 1, "frontmatter", "frontmatter가 없다")
        fm, start = {}, 0
    for k in FM_KEYS:
        if k not in fm:
            add("ERROR", 1, "frontmatter", f"frontmatter '{k}' 누락")
    if not is_readme:
        for k in CHAPTER_FM_KEYS:
            if k not in fm:
                add("WARN", 1, "frontmatter", f"frontmatter '{k}' 누락")
    if len(fm.get("description", "")) > MAX_DESCRIPTION:
        add("WARN", 1, "desc-long", f"description이 {len(fm['description'])}자다. 한두 문장({MAX_DESCRIPTION}자 이내)으로 줄인다")

    head = lines[start:start + 6]
    if not any(l.startswith("# ") for l in head):
        if any("<Header" in l for l in head):
            add("WARN", start + 1, "h1", "h1 대신 <Header />를 쓴다. 새 장은 # 제목을 쓴다")
        else:
            add("ERROR", start + 1, "h1", "frontmatter 직후 h1(# 제목)이 없다")
    if is_chapter and not any(re.match(r"^:::\s*details\s+확인 문제", l) or re.match(r"^## 면접 질문\s*$", l)
                              or RE_QUIZ.match(l) for l in lines):
        add("WARN", 0, "self-check", "풀어 볼 문제(::: quiz)나 면접 질문(## 면접 질문)이나 확인 문제(::: details 확인 문제)가 없다")

    # 줄표는 frontmatter와 코드 블록 안까지 본다. 코드 주석도 독자가 읽는 글이다
    for i, line in enumerate(lines):
        if RE_DASH.search(line):
            add("ERROR", i + 1, "dash", "줄표(U+2014)를 쓰지 않는다. 콜론, 쉼표, 마침표, 괄호로 바꾸거나 문장을 나눈다")

    body = list(scan_lines(lines, start))
    light_refs, prev_img, frames = 0, None, 0
    prev_blank = True
    in_objective, objectives = False, []
    for ln, raw, fenced in body:
        if fenced:
            prev_blank = False
            continue
        text = RE_INLINE_CODE.sub("", raw)
        stripped = text.strip()
        if RE_BR.search(text):
            add("ERROR", ln, "br", "<br/>는 Vue 컴파일 에러를 낸다. <br>로 바꾼다")
        if RE_MUSTACHE.search(text):
            add("ERROR", ln, "mustache", "본문의 {{ 는 Vue 보간으로 해석된다. 코드 블록이나 인라인 코드로 감싼다")
        if broken_bold(raw):
            add("ERROR", ln, "bold-break", "굵게 표시가 별표 그대로 보인다. 굵게 안쪽이 기호로 끝나고(또는 시작하고) "
                                           "바로 글자가 붙었다. 기호를 굵게 밖으로 빼거나 <strong>을 쓴다")
        if RE_CALLOUT.search(text):
            add("ERROR", ln, "callout", "GitHub callout(> [!TIP])은 렌더링되지 않는다. ::: tip 컨테이너를 쓴다")
        if RE_KO_ANCHOR.search(text):
            add("ERROR", ln, "ko-anchor", "한글 앵커 링크는 동작하지 않는다(제목 id가 자모로 풀린다). "
                                          "같은 장은 '3절'처럼 글로 가리키고 다른 장은 장 경로만 링크한다")
        if stripped == "---":
            add("WARN", ln, "hr", "frontmatter 밖의 --- 수평선은 지운다")
        if RE_TASK.search(text):
            add("WARN", ln, "task", "체크박스(- [ ])는 렌더링되지 않는다. 일반 목록으로 쓴다")
        if not stripped.startswith((">", "|")) and RE_HONORIFIC.search(RE_QUOTED.sub("", text)):
            add("WARN", ln, "honorific", "경어체 문장이다. 해라체(~이다, ~한다)로 쓴다")

        if re.match(r"^:::\s*info\s+학습 목표", stripped):
            in_objective = True
        elif in_objective and re.match(r"^:::\s*$", stripped):
            in_objective = False
        elif in_objective and RE_LIST.match(raw):
            item = visible(RE_LIST.match(raw).group(3))
            objectives.append(ln)
            if RE_OBJECTIVE_VERB.search(item) or "이해하고" in item:
                add("WARN", ln, "objective-verb", "학습 목표가 '안다, 이해한다'류다. 달성했는지 확인할 수 있는 동사"
                                                  "(설명할 수 있다, 계산할 수 있다, 고를 수 있다)로 쓴다")

        if prev_blank and RE_FRAME.match(stripped):
            frames += 1
            add("WARN", ln, "frame-opener", "'이 절에서는 …'으로 시작하는 예고 문장이다. 절은 내용으로 바로 시작한다")
        if re.match(r"^####+ .*\(심화\)\s*$", stripped):
            add("WARN", ln, "deep-heading", "(심화)는 ##나 ### 제목에만 붙인다. #### 제목은 왼쪽 네비에 나오지 않는다")
        if RE_ANALOGY_LIMIT.search(text):
            add("WARN", ln, "analogy-limit", "비유의 한계를 알리는 문장이다. 비유를 평가하지 말고 지운다. 비유만 믿으면 "
                                             "잘못 짐작할 실제 동작이 있을 때만 그 동작을 바로 쓴다")
        prev_blank = not stripped or stripped.startswith("#")

        for m in RE_IMG.finditer(raw):
            alt, src = m.group(1), m.group(2)
            if not os.path.isfile(os.path.join(public, src.lstrip("/"))):
                add("ERROR", ln, "image", f"이미지 파일이 없다: {src}")
            if src.endswith("-light.png"):
                light_refs += 1
                prev_img = (ln, src)
            elif src.endswith("-dark.png"):
                if not prev_img or prev_img[1] != src.replace("-dark.png", "-light.png") \
                        or prev_img[0] != ln - 1:
                    add("WARN", ln, "image-pair", f"-dark.png 바로 윗줄에 짝 -light.png가 없다: {src}")
                prev_img = None
            if not src.endswith("-dark.png") and len(alt) > MAX_ALT:
                add("WARN", ln, "alt-long", f"alt가 {len(alt)}자다. 한 문장({MAX_ALT}자 이내)으로 줄이고 설명은 본문에 쓴다")
        for m in RE_LINK.finditer(text):
            if not resolve_link(root, m.group(1)):
                level, why = missing_level(ctx, m.group(1))
                add(level, ln, "link", f"깨진 내부 링크: {m.group(1)}{why}")
        for m in RE_CHAPTER_LINK.finditer(text):
            named = re.findall(r"(?<![\d~])(\d{1,2})장", m.group(1))
            if len(named) == 1 and int(named[0]) != int(m.group(2)):
                add("ERROR", ln, "chapter-number", f"링크 글자는 {named[0]}장인데 {int(m.group(2))}장 파일을 가리킨다. "
                                                   "장 번호가 밀렸을 때 생기는 실수다")
        for m in RE_RFC_LINK.finditer(text):
            add("WARN", ln, "rfc-link", f"RFC 주소는 https://www.rfc-editor.org/rfc/rfcNNNN.html 꼴로 쓴다: {m.group(0)}")

    check_section_refs(fname, body, ctx, add)

    # 컨테이너 짝. 바깥과 안쪽의 콜론 수가 같으면 안쪽이 닫힐 때 바깥도 닫혀, 남은 :::가 글자로 보인다
    stack = []
    for ln, raw, fenced in body:
        m = None if fenced else re.match(r"^\s*(:{3,})\s*(.*)$", raw)
        if not m:
            continue
        colons, rest = len(m.group(1)), m.group(2).strip()
        if rest:
            if stack and colons >= stack[-1][0]:
                add("ERROR", ln, "container-nest", "컨테이너 안에 콜론 수가 같은 컨테이너를 열었다. "
                                                   "바깥 컨테이너를 :::: 네 개로 열고 닫는다")
            stack.append((colons, ln))
        elif stack and stack[-1][0] <= colons:
            stack.pop()
        else:
            add("ERROR", ln, "container-nest", "짝이 없는 닫는 줄이다. 화면에 글자 그대로 보인다")
    for colons, ln in stack:
        add("ERROR", ln, "container-nest", "닫지 않은 컨테이너다. 문서 끝까지 한 상자로 묶인다")

    # 예고 문장은 한두 번이면 넘어간다. 틀로 굳었을 때만 알린다
    if frames < 3:
        issues = [i for i in issues if i["rule"] != "frame-opener"]

    if is_chapter and objectives and not 2 <= len(objectives) <= MAX_OBJECTIVES:
        add("WARN", objectives[0], "objective-count",
            f"학습 목표가 {len(objectives)}개다. 2~{MAX_OBJECTIVES}개로 쓴다. 넘으면 장이 너무 큰지 본다")

    if any(re.match(r"^\s*```mermaid", l) for l in lines):
        add("WARN", 0, "mermaid", "mermaid 펜스가 있다. 새 다이어그램은 matplotlib PNG로 그린다")
    if is_chapter and light_refs < 2:
        add("WARN", 0, "diagram-count", f"다이어그램이 {light_refs}개다. 장마다 2개 이상을 권장한다")

    quizzes = parse_quizzes(body)
    check_quizzes(quizzes, fname, any("<QuizExam" in l for l in lines), add)
    quiz_lines = {n for q in quizzes for n in range(q["line"], q["end"] + 1)}

    tables = parse_tables(body)
    check_tables([t for t in tables if t["line"] not in quiz_lines], add)
    table_lines = {n for t in tables for n in range(t["line"], t["end"] + 1)}

    sentence_count = Counter()
    if is_chapter:
        iv = interview_span(lines)
        body_len = len(lines) - ((iv[1] - iv[0]) if iv else 0) - len(quiz_lines)
        if body_len > MAX_CHAPTER_LINES:
            add("WARN", 0, "chapter-long", f"본문이 {body_len}줄이다(면접 질문과 시험 문제 제외). {MAX_CHAPTER_LINES}줄을 넘으면 "
                                           "주제 경계에서 장을 둘로 나눌지 본다")
    if not is_readme:  # 문체는 부록도 본다
        units = prose_units(body, table_lines | quiz_lines)
        chars = sum(len(u[3]) for u in units)
        sents = [s for u in units for s in sentences(u[3])]
        for s in sents:
            if len(s) >= 12 and re.search(r"[가-힣]", s):
                sentence_count[s] += 1
        if chars >= MIN_PROSE_FOR_DENSITY:
            per = 10000 / chars
            joined = RE_INLINE_CODE.sub("", "\n".join(u[2] for u in units))
            counts = {
                "dot-density": len(re.findall(r"[가-힣A-Za-z0-9)]·[가-힣A-Za-z0-9(]", joined)),
                "bold-density": len(re.findall(r"<strong>|\*\*(?=\S).+?(?<=\S)\*\*", joined)),
                "arrow-density": joined.count("→"),
            }
            for rule, (limit, msg) in DENSITY.items():
                if counts[rule] * per > limit:
                    add("WARN", 0, rule, msg.format(n=round(counts[rule] * per), limit=limit))
            items = [u for u in units if u[1]]
            lead = [u for u in items if re.match(r"^(<strong>|\*\*)", u[2])]
            if len(lead) >= 5 and len(lead) > 0.2 * len(items):
                add("WARN", lead[0][0], "bold-lead-list",
                    f"목록 항목 {len(items)}개 중 {len(lead)}개가 굵은 머리말로 시작한다. 문단이나 소제목으로 푼다")
            leads = [s for s in sents if RE_LEAD_FRAME.search(s)]
            if is_chapter and len(leads) > MAX_LEAD_FRAMES:
                add("WARN", 0, "lead-frame", f"'이렇다', '다음과 같다'로 끝나는 문장이 {len(leads)}번이다(기준 {MAX_LEAD_FRAMES}). "
                                             "표나 그림이 말하는 것을 적은 문장으로 바꾼다")
            long_s = [s for s in sents if width(s) > 80]
            if len(sents) >= 30 and len(long_s) > 0.15 * len(sents):
                add("WARN", 0, "long-sentence", f"문장의 {len(long_s) / len(sents):.0%}가 80자(영문은 반 글자)를 넘는다. "
                                                "한 문장에 한 생각만 담고 나눈다")

    summary = {"fm": fm, "is_readme": is_readme, "sentences": sentence_count, "is_chapter": is_chapter,
               "quizzes": quizzes}
    return issues, summary


def missing_level(ctx, url):
    """없는 쪽을 가리키는 링크의 수준. 집필 중이라도 목차(toc.md)에 없는 이름이면 잘못 적은 것이다."""
    own = f"/study/{ctx['slug']}/"
    if not ctx["pending"] or not url.startswith(own):
        return "ERROR", ""
    name = url[len(own):].split("#")[0]
    if ctx["planned"] and name and name not in ctx["planned"]:
        return "ERROR", " (목차에 없는 파일 이름이다)"
    return "WARN", ""


def planned_pages(root, slug):
    """목차에 적힌 파일 이름. 목차가 없으면 빈 집합이다."""
    path = os.path.join(root, ".claude", "study", slug, "toc.md")
    if not os.path.isfile(path):
        return set()
    return set(re.findall(r"(?<![\w/-])(\d\d-[a-z0-9]+(?:-[a-z0-9]+)*|[a-z]+(?:-[a-z]+)+)(?![\w-])", open(path, encoding="utf-8").read()))


def resolve_link(root, url):
    url = url.split("#")[0].split("?")[0]
    if url.endswith(".html"):
        url = url[:-5]
    if url.startswith("/study/"):
        base = os.path.join(root, "docs", "_study", url[len("/study/"):])
    else:
        base = os.path.join(root, "docs", "_posts", url[len("/posts/"):])
    if url.endswith("/"):
        return os.path.isfile(os.path.join(base, "README.md")) or \
            os.path.isfile(os.path.join(base, "index.md"))
    return os.path.isfile(base + ".md")


def lint_study(root, slug, pending=False):
    study_dir = os.path.join(root, "docs", "_study", slug)
    ctx = {"slug": slug, "root": root, "pending": pending,
           "public": os.path.join(root, "docs", ".vuepress", "public"), "planned": planned_pages(root, slug)}
    issues = []

    def add(level, f, line, rule, msg):
        issues.append({"level": level, "file": f, "line": line, "rule": rule, "msg": msg, "span": None})

    files = sorted(f for f in os.listdir(study_dir) if f.endswith(".md"))
    ctx["sections"] = section_counts(study_dir, files)
    chain, repeated, chapters = {}, defaultdict(lambda: [0, 0]), 0
    stems, picks = {}, Counter()
    for fname in files:
        with open(os.path.join(study_dir, fname), encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        found, summary = lint_file(fname, lines, ctx)
        issues.extend(found)
        for q in summary["quizzes"]:
            if q["choices"]:
                picks[q["answer"]] += 1
            key = re.sub(r"\W+", "", q["stem"])
            if len(key) >= 20 and key in stems:
                add("WARN", fname, q["line"], "quiz-same", f"{stems[key]}의 문제와 물음이 똑같다")
            stems.setdefault(key, fname)
        if not summary["is_readme"]:
            page = f"/study/{slug}/{fname[:-3]}"
            chain[page] = (summary["fm"].get("prev"), summary["fm"].get("next"))
        if summary["is_chapter"]:
            chapters += 1
            for s, n in summary["sentences"].items():
                repeated[s][0] += n
                repeated[s][1] += 1

    own = f"/study/{slug}/"
    for page, (prev, nxt) in chain.items():
        fname = page.rsplit("/", 1)[-1] + ".md"
        for kind, target in (("prev", prev), ("next", nxt)):
            if not target or target in ("false", "null"):
                continue
            if target.startswith("/") and not resolve_link(root, target):
                level, why = missing_level(ctx, target)
                add(level, fname, 1, "chain", f"{kind} 대상이 없다: {target}{why}")
        if nxt and nxt in chain and chain[nxt][0] != page:
            add("WARN", fname, 1, "chain", f"next={nxt} 인데 그쪽 prev={chain[nxt][0]}")

    # 정답 번호가 한쪽으로 쏠리면 모르고 찍어도 맞는다
    total = sum(picks.values())
    if total >= 40:
        for no in "1234":
            share = picks[no] / total
            if not 0.15 <= share <= 0.35:
                add("WARN", "(스터디 전체)", 0, "quiz-balance", f"객관식 {total}문제 가운데 답이 {no}번인 것이 {share:.0%}다. 네 번호에 고르게 나눈다")

    # 같은 문장이 여러 장에 되풀이되면 틀로 굳은 안내 문구다
    need_files = max(3, int(chapters * 0.3))
    top = sorted(((n, k, s) for s, (n, k) in repeated.items() if n >= 5 and k >= need_files), reverse=True)
    for n, k, s in top[:5]:
        add("WARN", "(스터디 전체)", 0, "repeat-sentence",
            f"같은 문장이 {k}개 장에 {n}번 나온다: \"{s[:60]}\". 안내 문구는 소개 페이지에 한 번만 쓴다")

    cfg = os.path.join(root, "docs", ".vuepress", "config.mjs")
    if os.path.isfile(cfg):
        text = open(cfg, encoding="utf-8").read()
        if f"'/study/{slug}/':" not in text:
            add("ERROR", "config.mjs", 0, "sidebar", f"sidebar에 '/study/{slug}/' 블록이 없다")
        else:
            for fname in files:
                link = f"/study/{slug}/{fname[:-3]}"
                if fname != "README.md" and f"'{link}'" not in text:
                    add("WARN", "config.mjs", 0, "sidebar", f"sidebar에 {link} 링크가 없다")

    for fname, rule, what in (("study-areas.js", f"slug: '{slug}'", "공부하기 목록의 분야에 이 스터디가 없다"),
                              ("study-figures.js", None, "공부하기 목록에 쓸 그림이 없어 기본 그림이 나온다")):
        path = os.path.join(root, "docs", ".vuepress", "data", fname)
        if not os.path.isfile(path):
            continue
        text = open(path, encoding="utf-8").read()
        found = rule in text if rule else re.search(rf"^  '?{re.escape(slug)}'?: `", text, re.M)
        if not found:
            add("WARN", fname, 0, "study-index", what)

    check_glossary(root, slug, add)
    return issues, len(files)


def check_glossary(root, slug, add):
    gdir = os.path.join(root, "docs", ".vuepress", "data", "glossary")
    index = os.path.join(gdir, "scopes.js")
    if not os.path.isfile(index):
        return
    m = re.search(r"\{\s*id:\s*'([^']+)',\s*prefix:\s*'_study/" + re.escape(slug) + r"/',\s*page:\s*'([^']+)'",
                  open(index, encoding="utf-8").read())
    if not m:
        add("WARN", "glossary/scopes.js", 0, "glossary",
            f"용어 사전이 등록되지 않았다(prefix '_study/{slug}/'). 본문 용어에 팝업 풀이가 뜨지 않는다")
        return
    gid, page = m.group(1), m.group(2)
    if not resolve_link(root, page):
        add("ERROR", "glossary/scopes.js", 0, "glossary", f"사전 페이지가 없다: {page}")
    data = os.path.join(gdir, f"{gid}.js")
    if not os.path.isfile(data):
        add("ERROR", "glossary/scopes.js", 0, "glossary", f"사전 파일이 없다: data/glossary/{gid}.js")
        return
    if f"'./{gid}.js'" not in open(os.path.join(gdir, "index.js"), encoding="utf-8").read():
        add("ERROR", "glossary/index.js", 0, "glossary", f"사전을 불러오는 줄이 없다: import … from './{gid}.js'. 본문에 점선이 생기지 않는다")
    seen = {}
    for i, line in enumerate(open(data, encoding="utf-8").read().split("\n")):
        d = re.match(r"\s*(?:\{\s*)?id:\s*'([^']+)'", line)
        if d and seen.setdefault(d.group(1), i + 1) != i + 1:
            add("ERROR", f"glossary/{gid}.js", i + 1, "glossary", f"id가 겹친다: {d.group(1)}({seen[d.group(1)]}줄에도 있다)")
        s = re.search(r"\bsee:\s*'([^']+)'", line)
        if s and s.group(1).startswith("/study/") and not resolve_link(root, s.group(1)):
            add("ERROR", f"glossary/{gid}.js", i + 1, "glossary", f"see 경로가 없는 장을 가리킨다: {s.group(1)}")


def changed_lines(root, slug, ref):
    """ref 이후 바뀐 줄. {파일명: 줄번호 집합}, 새 파일은 None(전체)."""
    rel = f"docs/_study/{slug}"

    def git(*args):
        return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True).stdout

    changed, cur = {}, None
    for line in git("diff", "-U0", "--no-color", ref, "--", rel).split("\n"):
        if line.startswith("+++ "):
            cur = os.path.basename(line[6:]) if line.startswith("+++ b/") else None
            if cur:
                changed.setdefault(cur, set())
        elif line.startswith("@@") and cur:
            m = re.search(r"\+(\d+)(?:,(\d+))?", line)
            a, n = int(m.group(1)), int(m.group(2) or 1)
            if changed[cur] is not None:
                changed[cur].update(range(a, a + n))
    for line in git("diff", "--name-status", ref, "--", rel).split("\n"):
        if line.startswith("A\t"):
            changed[os.path.basename(line[2:])] = None
    for line in git("ls-files", "--others", "--exclude-standard", "--", rel).split("\n"):
        if line.endswith(".md"):
            changed[os.path.basename(line)] = None
    return changed


def keep_changed(issue, changed):
    f = issue["file"]
    if f not in changed:
        return False
    if changed[f] is None:
        return True
    if issue["span"]:
        return any(issue["span"][0] <= n <= issue["span"][1] for n in changed[f])
    return issue["line"] in changed[f]


def report(slug, issues, nfiles, full):
    groups = defaultdict(list)
    for it in sorted(issues, key=lambda x: (x["file"], x["line"], x["rule"])):
        groups[(it["file"], it["rule"])].append(it)
    for (f, rule), items in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[1][0]["line"])):
        shown = items if full else items[:3]
        for it in shown:
            loc = f"{f}:{it['line']}" if it["line"] else f
            print(f"[{it['level']}] {loc} ({rule}) {it['msg']}")
        if len(items) > len(shown):
            print(f"        같은 항목 {len(items) - len(shown)}건 더 있다: {f} ({rule}). --full 로 모두 본다")
    errors = sum(1 for i in issues if i["level"] == "ERROR")
    warns = len(issues) - errors
    by_rule = Counter(i["rule"] for i in issues)
    print(f"\n{slug}: 파일 {nfiles}개, ERROR {errors}, WARN {warns}")
    if by_rule:
        print("종류별: " + ", ".join(f"{r} {n}" for r, n in by_rule.most_common()))
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--root", default=None)
    ap.add_argument("--pending", action="store_true")
    ap.add_argument("--changed", nargs="?", const="HEAD", default=None, metavar="REF")
    ap.add_argument("--only", nargs="+", default=None, metavar="FILE")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()

    root = args.root or find_root(os.getcwd()) or find_root(os.path.dirname(os.path.abspath(__file__)))
    if not root:
        sys.exit("저장소 루트(docs/.vuepress가 있는 디렉토리)를 찾지 못했다. --root로 지정한다.")
    study_root = os.path.join(root, "docs", "_study")

    if args.all:
        total = 0
        for slug in sorted(d for d in os.listdir(study_root) if os.path.isdir(os.path.join(study_root, d))):
            issues, nfiles = lint_study(root, slug)
            errors = sum(1 for i in issues if i["level"] == "ERROR")
            total += errors
            top = ", ".join(f"{r} {n}" for r, n in Counter(i["rule"] for i in issues).most_common(5))
            print(f"{slug}: 파일 {nfiles}, ERROR {errors}, WARN {len(issues) - errors}" + (f" | {top}" if top else ""))
        sys.exit(1 if total else 0)

    if not args.slug:
        ap.error("slug를 주거나 --all을 쓴다")
    if not os.path.isdir(os.path.join(study_root, args.slug)):
        sys.exit(f"스터디 디렉토리가 없다: {os.path.join(study_root, args.slug)}")

    issues, nfiles = lint_study(root, args.slug, args.pending)
    if args.changed:
        changed = changed_lines(root, args.slug, args.changed)
        issues = [i for i in issues if keep_changed(i, changed)]
        print(f"{args.changed} 이후 바뀐 파일 {len(changed)}개의 바뀐 줄만 본다\n")
    if args.only:
        only = {os.path.basename(f) for f in args.only}
        issues = [i for i in issues if i["file"] in only]
    sys.exit(1 if report(args.slug, issues, nfiles, args.full) else 0)


if __name__ == "__main__":
    main()
