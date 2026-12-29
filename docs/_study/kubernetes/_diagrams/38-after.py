"""38장 3절: 폴리시를 넣은 뒤 남은 길 셋 (light/dark PNG)."""
import importlib

from _common import diagram

scene = importlib.import_module("38-flat").scene
diagram("38-after", lambda d: scene(d, True), w=10, h=4.6, ymax=46)
