"""Harvest Moon DS content for the DS build (python3 mod/build.py --ds -> build/fomt-plus-ds.gba).

Seth's plan (2026-12-18): DS locations, characters, dialogue, events and items that work without a touch screen
(no touch minigames, no 101 Harvest Sprites). Each addition lives here and goes into the main build only after
Seth has tested it in the DS build.
"""
from . import trail

ADDITIONS = [trail.remove_lake_stone, trail.add_trail]          # each: add(rom, place) -> None, applied in this order


def add(rom, place):
    for addition in ADDITIONS:
        addition(rom, place)
