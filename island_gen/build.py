"""Сборка одного острова из модуля isles/iNNN.py."""
import importlib, os, sys
from api import Isle
from plan import ISLANDS

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
STAGES = ("stage1_island", "stage2_buildings", "stage3_decor", "stage4_secrets", "stage5_extra")


def module_path(n):
    return os.path.join(HERE, "isles", f"i{n:03d}.py")


def available():
    return [n for n in range(1, 101) if os.path.exists(module_path(n))]


def build(n):
    mod = importlib.import_module(f"isles.i{n:03d}")
    I = Isle(n, ISLANDS[n - 1])
    for k, st in enumerate(STAGES, 1):
        I.stage = k
        getattr(mod, st)(I)
    I.bridge = getattr(mod, "BRIDGE", None)
    I.name = getattr(mod, "NAME", ISLANDS[n - 1]["title"])
    return I
