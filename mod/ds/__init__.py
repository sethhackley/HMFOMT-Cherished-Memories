"""Harvest Moon DS content for the DS build (python3 mod/build.py --ds -> build/fomt-plus-ds.gba).

Seth's plan (2026-12-18): DS locations, characters, dialogue, events and items that work without a touch screen
(no touch minigames, no 101 Harvest Sprites). Each addition lives here and goes into the main build only after
Seth has tested it in the DS build.
"""
from . import ducks, interiors, mansion, mine, patches, people, places, savetail, trail, valley

BASEMENT = people.BASEMENT                                      # basement.c's -D: STORE that Lumina, Romana and Sebastian keep
CHANGES = [trail.remove_lake_stone]                             # each: change(rom, place), in this order
PLACES = [trail.add_trail, valley.add_valley, mansion.add_mansion, valley.add_more, interiors.add_interiors, people.add_people, patches.add_patches, savetail.add_savetail, ducks.add_ducks, mine.add_mine]                 # each: add(rom, builder): new places, in this order


def add(rom, place):
    for change in CHANGES:
        change(rom, place)
    b = places.Builder()
    for addition in PLACES:
        addition(rom, b)
    b.install(rom)
