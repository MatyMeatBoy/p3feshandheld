# Camp recoveries 4

## Equipment-work type prep

One `CampEquipmentWork`/`CampEquipmentEntry` definition in `include/Camp/h_camp.h` now serves the equipment panel and party-status target lists. The list producers use a 0x24 record at +0x64 in the 0x2d70 allocation; the party-status wrappers forward that same layout to `0013d1a0` and `0013fca0`. The old `CampTargetList`/`CampTargetListRecord` declarations had duplicate storage with misleading names and no member accesses. `g_data.c` and the Camp system and party-status parts only change the pointer type spelling.

**+0 MATCH bytes.** Full verify against the baseline report found no function tuple changes: 14,047 rows, 9,969 MATCH, 4,075 NONMATCHING, 2 STUB, and the existing CRI size mismatch. Plausibility/callcasts/unions and both names gates passed; 41,399 resolved call relocations, 0 wrong targets; 3,136 literals, 0 differences; def-use 0; prototype lint 370 baseline calls. Configure and ninja: both SHA-1s OK. Link report: 247 eligible units, 9,094 C-linked functions, 26 existing demotions. Logs: `build/batch-prep-*` in the batch worktree.
