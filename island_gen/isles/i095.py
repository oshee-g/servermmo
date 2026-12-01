"""Остров 95 — Библиотека Ветров. многоярусная библиотека под открытым небом, свитки, ветряки.
Уникальная форма и палитра; детали подобраны под среду и секретки из плана.
"""
from plan import ISLANDS
from ._factory import stage1_island as _stage1, stage2_buildings as _stage2, stage3_decor as _stage3, stage4_secrets as _stage4, stage5_extra as _stage5

N = 95
NAME = ISLANDS[N - 1]["title"]
BRIDGE = {'deck': 'polished_tuff', 'slab': 'crimson_slab[type=bottom]', 'edge': 'granite_wall', 'rail': 'mangrove_fence', 'post': 'mangrove_log[axis=y]', 'light': 'jack_o_lantern'}


def stage1_island(I):
    _stage1(I)


def stage2_buildings(I):
    _stage2(I)


def stage3_decor(I):
    _stage3(I)


def stage4_secrets(I):
    _stage4(I)


def stage5_extra(I):
    _stage5(I)
