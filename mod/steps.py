"""The child's first steps, staged anew (Seth, 2026-12-28: first for the valley's Griffin, Rock, Muffy and Lumina, then for everyone
"for consistency's sake"). The games have the farmer and the other parent by the table's right side, and the child come from off
the screen, beyond the table. Here the two stand further right, by the bed, and the child starts beside the table and walks to them."""
AT = (("Proc016(29, 332, 124)", "Proc016(29, 400, 124)"), ("SetEntityPosition(0, 332, 124, 3)", "SetEntityPosition(0, 400, 124, 3)"),
      ("SetEntityPosition(35, 180, 124, 3)", "SetEntityPosition(35, 332, 124, 3)"), ("Proc008(35, 245, 1)", "Proc008(35, 380, 1)"))
WIVES = {664: ("popuri", 3), 667: ("ann", 25), 670: ("elli", 21), 673: ("karen", 19), 676: ("mary", 12)}     # (this game's: gen_scripts.py) script: name, entity
HUSBANDS = {673: 26, 676: 23, 679: 20, 682: 2, 685: 7, 907: 30, 912: 29}                                       # (More Friends': romance.EDITS)
KAPPA = 910                                                                                                  # his, and the Harvest King's (king_scenes.py)


def edits(who):
    """[(old, new)] for a scene whose other parent is the entity who"""
    return [*AT, (f"SetEntityPosition({who}, 360, 124, 2)", f"SetEntityPosition({who}, 424, 124, 2)")]


def kappa():
    """his: beside her from the start, as the others, not come and gone in the dark by the child"""
    dark = "    Proc036(0, 0)\n    Proc036(0, 0)\n    Proc034(0, 1)\n"
    return [*AT, ("    SetEntityAnim(35, 627)\n    Proc035(2, 1)\n    Proc037(60)\n" + dark + "    SetEntityPosition(32, 260, 118, 0)\n    SetEntityAnim(32, 2094)\n    Proc035(0, 1)\n",
                  "    SetEntityAnim(35, 627)\n    SetEntityPosition(32, 424, 124, 2)\n    SetEntityAnim(32, 2094)\n    Proc035(2, 1)\n"),
            ("    SetEntityAnim(35, 627)\n    Proc037(30)\n    TalkOpen()\n", "    SetEntityAnim(35, 627)\n    Proc037(30)\n    SetEntityFacing(0, 3)\n    TalkOpen()\n"),
            (dark + "    Proc00F(32)\n    Proc037(30)\n    Proc035(0, 1)\n", "")]


def goddess(text):
    """hers (864, as goddess.py has it): her spell still puts the child on its feet, by the table, and then it walks to them too"""
    for old, new in (("Proc016(29, 332, 124)", "Proc016(29, 400, 124)"), ("SetEntityPosition(0, 332, 124, 3)", "SetEntityPosition(0, 400, 124, 3)"),
                     ("SetEntityPosition(35, 364, 124, 2)", "SetEntityPosition(35, 332, 124, 3)"), ("SetEntityPosition(31, 364, 148, 1)", "SetEntityPosition(31, 424, 124, 2)"),
                     ("    SetEntityFacing(0, 0)\n", "    SetEntityFacing(0, 2)\n"), ("    SetEntityFacing(0, 3)\n", "    SetEntityFacing(0, 2)\n"),
                     ("    SetEntityFacing(35, 0)\n", ""),
                     ("    TalkMessage(MESSAGE_4)\n    TalkClose()\n", "    TalkMessage(MESSAGE_4)\n    TalkClose()\n    SetEntityAnim(35, 623)\n    Proc008(35, 380, 1)\n    Proc00C(35)\n"
                      "    SetEntityAnim(35, 615)\n    Proc037(60)\n    SetEntityFacing(0, 3)\n"),
                     ("Proc08C(35, 865)", "Proc08C(35, 666)")):                  # (the wives' child's talk after: it turns back to them, not to the front)
        assert text.count(old) == 1, old; text = text.replace(old, new)
    return text
