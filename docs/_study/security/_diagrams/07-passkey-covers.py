"""같은 네 자리에서 Passkey를 요구하면 막히는 것과 남는 것 (light/dark PNG)."""
from importlib import import_module

from _common import diagram

places = import_module("07-login-places")

diagram("07-passkey-covers", lambda d: places.draw(d, passkey=True), **places.SIZE)
