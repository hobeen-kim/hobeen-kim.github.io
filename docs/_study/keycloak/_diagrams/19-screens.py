"""CH19 화면 그림 넷. 시험 서버에서 찍은 화면을 두 칸씩 붙인다.

    python3 19-screens.py {찍은 화면이 있는 폴더}

폴더에 있어야 하는 파일(shot.mjs로 로그인 화면의 .pf-v5-c-login__container를 --pad 30으로 자른 것과
Mailpit의 /view/{메일 ID}.html). 저마다 -light.png, -dark.png가 있다.
  f-r-before  기본 테마
  f-r-css     3절의 파일 둘만 얹은 테마
  f-r-css6    남은 파란색까지 고친 테마(어두운 화면의 색은 아직 없다)
  f-r-dark    어두운 화면의 색까지 더한 테마
  f-r-new     로고와 문구까지 넣은 테마. Passkey를 켰다
  f-r-old     위와 같은 테마에 26.0.8의 login.ftl을 복사해 넣은 것. Passkey를 켰다
  s-mail-before, s-mail-after  비밀번호 찾기 메일. 기본 테마와 saessak 테마
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

from _common import OUT_DIR, PALETTES

SRC = sys.argv[1]
FONT = ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", 27)
W, GAP, TOP = 720, 36, 62


def pair(name, left, right, modes, crop=None):
    """left, right는 (라벨, 파일). modes는 블로그 테마마다 어느 화면을 쓸지."""
    for theme, mode in modes.items():
        P = PALETTES[theme]
        panels = []
        for label, f in (left, right):
            im = Image.open(os.path.join(SRC, f"{f}-{mode}.png")).convert("RGB")
            if crop:
                im = im.crop((0, 0, im.width, crop))
            panels.append((label, im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)))
        h = max(im.height for _, im in panels)
        out = Image.new("RGB", (W * 2 + GAP + 4, TOP + h + 4), P["bg"])
        d = ImageDraw.Draw(out)
        for i, (label, im) in enumerate(panels):
            x = 2 + i * (W + GAP)
            d.text((x + W / 2, TOP / 2 - 2), label, font=FONT, fill=P["text"], anchor="mm")
            out.paste(im, (x, TOP))
            d.rectangle((x - 1, TOP - 1, x + W, TOP + im.height), outline=P["edge"])
        path = os.path.join(OUT_DIR, f"{name}-{theme}.png")
        out.quantize(220, dither=Image.Dither.NONE).save(path, optimize=True)
        print(path, out.size, os.path.getsize(path) // 1024, "KB")


same, dark_only = {"light": "light", "dark": "light"}, {"light": "dark", "dark": "dark"}
own = {"light": "light", "dark": "dark"}
pair("19-first-theme", ("기본 화면", "f-r-before"), ("파일 둘을 더한 뒤", "f-r-css"), same)
pair("19-dark-mode", ("밝은 화면의 색만 정한 테마", "f-r-css6"), ("어두운 화면의 색도 정한 테마", "f-r-dark"), dark_only)
pair("19-old-template", ("템플릿을 덮지 않은 테마", "f-r-new"), ("26.0에서 login.ftl을 복사한 테마", "f-r-old"), own)
pair("19-mail", ("기본 메일", "s-mail-before"), ("테마를 입힌 메일", "s-mail-after"), same, crop=430)
