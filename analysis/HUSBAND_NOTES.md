# Married life for the girl: findings, nothing built yet (2026-12-15)
- Routine tables {chooser, count, schedules**}; dump with analysis/sched.py, disassemble with analysis/dis.sh.
  FoMT: Rick F1A80, Cliff F2AF8, Doctor F3010, Kai F6FF8, Gray F7294. MFoMT: Rick FA2A8, Cliff FB3E0, Doctor FBC28, Kai FF6B8, Gray FFB88.
- MFoMT choosers: Rick 3DD2C, Cliff 3E004, Doctor 3E264, Kai 3EBE4, Gray 3ECBC.
- Plan: append the MFoMT schedules (locations >= 58: -6) to the FoMT tables, patch chooser to: girl ? hers : original.
  Unmarried Kai keeps kai_select (beach.s), so residency keeps working.
- FoMT bits (GameData): home-all-day flag ==1: Kai 216B>>5&3, Cliff u16 216B>>7&3, Doctor 216C>>1&3, Rick 216C>>3&3, Gray 216C>>5&3.
  "No schedule" bits in 21CA: Rick 2, Kai 3, Gray 4, Doctor 5, Cliff 6. Cliff's job: MF 2199>>6 = 2181&3, MF 219A>>2&3 = 2181>>4&3, MF 218E bit2 = 2175 bit4.
- Sprites: bachelor vtables Rick E7158, Gray E7018, Doctor E6CD8, Cliff E6C18, Kai E6B18; entry +30 = created, +3C = update.
  MFoMT Rick: created 35FF4, update 35FD8, refresh 35F78 (in bed when place 1D and y <= 55, or home-all-day flag). Anims 22F bed, 213 walk, 217 idle (MF ids; use romance.ANIM).
- Ladies' choosers call 080A01F8 (3DBC6 3E11E 3E396 3E5AC 3E882) for the Winter Thanksgiving visit: return 0 for a girl.
- Status screen spouse picture: MFoMT jump table 653D0; FoMT func_0805FF14.

# Special bachelors: Won, the Gourmet, the Kappa (study 2026-12-18; Seth: build all three, Kappa lives at the farm, his full requirements)
- More Friends: proposal flags 389 Won / 400 Gourmet / 378 Kappa (2 = engaged), married 390 / 401 / 379; wedding dispatch in MF 1051 (ours 983):
  861 Won, 859 Gourmet, 860 Kappa. Proposals: Won's talk 1086 -> 858, Gourmet's talk 1075 -> 856 (needs 5 Cooking Festival wins,
  MF 687 >= 5, and 690), Kappa 857 (year >= 5, love 60000, 671 Mayor told (MF 147), 332==5, 340 Kappa Gem (827), 365 shipped all,
  372 all fish, 376/377 all mine items, 166 large bed). Feather: flag 25 == 1, love >= 60000, nobody else engaged.
- MF married scenes 862-922 (anniversaries, pregnancy 901-906, births, child 907-917, "done working?" 874-900 from 177, bed 920 from 351,
  lunches 921/922). Dispatchers already in her game: 177 (=168), 367 (=358), 1051 (=983): unmapped scripts become 0, so adding the
  scenes to romance.NEW switches them on.
- Character numbers: names/portraits (Proc02D) Won 29, Gourmet 30, Goddess 31, Kappa 32. Entities (info list 0x3D9AC + 4*(e-3)):
  29 Won (info F597C, vtable E6A58, talk 1016 = MF 1086), 30 a Harvest Sprite (name 33), 31 Goddess, 32 the child. No Gourmet or
  Kappa entity here. MF entities: 29 Won (FE1B0), 30 Gourmet (FC344, stand 1693, talk 1075), 32 not the Kappa.
- MF Won chooser 0803E834: married: storm 2 (home), Fall 13 -> 3, festival 4, else 5 (shop, home 18:02, bed 21:01); single 1.
  MF Gourmet routines: 1 single (nowhere, 18:00-20:00 location 6), 2 married at home.
- Sprites here: Won 2135-2142 (stand 4, walk 4), Gourmet 1657-1664, Kappa 2046-2053 (walk 2 frames). MF in bed: Won 2191-2202, Gourmet
  1705-1716. Kappa has no bed art: draw it (as goddess_bed.py).
- Love records (0x080A0878) and the old one (0x080A01F8) exist only for the five ladies and the Goddess: love u16 at +20, bits +22/+23.
  Person records (0x080A06B0, 1..42): friendship +8, day bits +9/+10. Script commands 0x82-0x87 go through these with null checks.
- Character list (creation switch 0x1A924) has places 0-93; puppy_hook handles more (puppy is 99). Free IWRAM: 0x03000EF0-0x03004FE0
  stayed zero in all states sampled.
- Built (2026-12-18): script entities are found by number in the scene list (0x0801FD00, no bound); a character away from the
  farmer's map has location 564 (GetEntityLocation). Entity +0x3C = today's routine, +0x42 talk script, +0x44/+0x46 stand/walk.
  NPC update 0x08034F00(e, minutes): over 2 minutes it reselects the routine and places him by the clock.
- The feather on a person: 0x0802FAF0 takes ids 1-42 only. Flag 51/52 handlers 0x0804677A/0x080467E4 read the lady's record.
  get_flag handles 0-589; above goes to romance.s's EXTRA_TABLE. More Friends' Cooking Festival wins (687) = rings' counter.
- The weddings end in MF 1056 (= our 988, the day's end): the save keys must wait for the next morning.
- Test saves from fomt.sav carry the boy's family (child, counter G+0x2144 = 60): sbgirl.py clears them; with the counter at
  60 the birth scene (MF 904) starts the first morning after the wedding.
- Sprite colours (2026-12-18): 16 OBJ palettes. The church takes a layout with shared colours only when GameData+0x2158 is 371
  (0801B8FC; the engine's flag setter 080456C8 writes a marriage flag's number there when set to 1, 0xFFFF otherwise). The
  Kappa's wedding (More Friends' flag 379, ours 674, set by romance.s's extra-flag path) writes 371 there itself, else the
  seven Harvest Sprites took a palette each and the Kappa and the bride got others' colours. attach(..., 5, ...) (wives at
  home) also costs palettes: the Gourmet and the Kappa use 4 away from home.
