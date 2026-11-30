#ifndef SFL_CARD_H
#define SFL_CARD_H

#include "Main/Battle/Cmd/gc_pose.h"
#include "Main/Social/sfl_result.h"
#include "Utils.h"

typedef struct SflCardNode
{
    u32 flags;                          // 0x0000
    SflResultEntryHeader header;        // 0x0004. header.type: 0=persona, 1=blank, 2=root
    u32 index;                          // 0x0010
    u32 slotIndex;                      // 0x0014
    SflResultPanel panel;               // 0x0018
    u8 unk_0x618[0x994];                // 0x0618
    RwV3d spreadOffset;                 // 0x0fac. Per-leaf offset the shuffle spin applies to the pose
    u8 unk_0xfb8[0x08];                 // 0x0fb8
    struct SflCardNode *prev;           // 0x0fc0
    struct SflCardNode *next;           // 0x0fc4
    struct SflCardNode *owner;          // 0x0fc8
    GcPosePositionController posSum;    // 0x0fcc
    GcPosePositionController posRandom; // 0x1030
    GcPosePositionController posTarget; // 0x1094
    GcPoseController rotSum;            // 0x10f8
    GcPoseController rotMotion;         // 0x1168
    GcPoseController rotRandom;         // 0x11d8
    void *effectHandle;                 // 0x1248
    u32 animKind;                       // 0x124c
    s32 animTimer;                      // 0x1250
    s32 animDuration;                   // 0x1254
    s32 fadeTimer;                      // 0x1258
    s32 fadeAlpha;                      // 0x125c
    s32 alpha;                          // 0x1260
} SflCardNode;

typedef char SflCardNode_size_must_be_0x1264[
    sizeof(SflCardNode) == 0x1264 ? 1 : -1];

typedef struct SflCardNodeList
{
    SflCardNode *nodes[6];              // 0x00
    u32 count;                          // 0x18
} SflCardNodeList;

typedef struct SflCardAction
{
    u32 type;                           // 0x00
    u32 duration;                       // 0x04
    SflCardNodeList list;               // 0x08
} SflCardAction;

typedef char SflCardAction_size_must_be_0x24[
    sizeof(SflCardAction) == 0x24 ? 1 : -1];

typedef struct SflCardWork
{
    u32 flags;                          // 0x00000
    SflCardNode nodes[16];              // 0x00004
    u8 pad_0x12644[0x18];               // 0x12644
    SflCardNode *head;                  // 0x1265c
    SflCardNode *tail;                  // 0x12660
    SflCardNode *rootNodes[6];          // 0x12664
    u32 nodeCount;                      // 0x1267c
    s32 frameCounter;                   // 0x12680. Bumped every update
    s32 rootCount;                      // 0x12684
    SflCardAction actions[8];           // 0x12688
    u32 actionCount;                    // 0x127a8
    u32 selectedIndex;                  // 0x127ac
    u32 scriptDuration;                 // 0x127b0
    u32 shuffleStep;                    // 0x127b4
    u32 shuffleTimer;                   // 0x127b8
    u32 shuffleOrder[6];                // 0x127bc. Visiting order picked by bpTexShuffleNodes
    u8 globalPosPose[0x2c];             // 0x127d4
    GcPoseController globalRotPose;     // 0x12800
    u32 state;                          // 0x12870
    u32 subState;                       // 0x12874
    u32 cursorIndex;                    // 0x12878
    s32 timer;                          // 0x1287c
    s32 fadeAlpha;                      // 0x12880. Screen fade alpha, 0..256
    u32 shuffleTargetIndex;             // 0x12884
    u32 shuffleDelay;                   // 0x12888. Frames between two cards leaving the deck
    u32 shuffleDuration;                // 0x1288c
    u8 scriptBuffer[0x400];             // 0x12890. Command buffer of the shuffle script
} SflCardWork;

typedef char SflCardWork_size_must_be_0x12c90[
    sizeof(SflCardWork) == 0x12c90 ? 1 : -1];

extern SflCardWork *gSflCard; // 0x007ce354
void bpTexStartShuffle(void);
void bpTexStopShuffle(void);
void bpTexPrepareNodes(void);
void sflCardResetAllNodes(void);
void sflCardStartShuffleSpin(void);
void bpTexFinishNodeStreams(void);
u32 bpTexIsReady(void);
void bpTexBeginRender(void);
SflCardNode *bpTexGetCurrentNode(void);
void bpTexEndRender(void);
void sflCardSetNodePos(u32 index, void *outPos);
void sflCard00253560(void);
u32 sflCard002561c0(const SflCardNode *node);
u32 sflCard002561d0(const SflCardNode *node);
void sflCard00259310(void);
u32 sflCard002595c0(void);
SflCardNode *sflCard002536b0(u32 majorId, u32 minorId);
SflCardNode *sflCard002537f0(u16 cardId);
void sflCard00253920(void);
void FUN_00253a40(void);
void sflCard00255170(SflCardNode *node);
void sflCard00255190(SflCardNode *node);
void sflCard00258090(void);
void sflCard002580e0(void);
u32 sflCard002582b0(void);
void sflCard00258490(void);
u32 sflCard00258af0(void);
void sflCard00258a50(void);
void sflCard00259250(void);
u32 sflCard002592c0(void);
void sflCardInitNodePose(SflCardNode *node);
void sflCardExpandRootNode(SflCardNode *node);
void sflCard00259190(SflCardNode *owner, SflCardNode **outNodes, s32 *outCount);
void bpTexShuffleNodes(void);
void bpTexApplyActions(void);
void bpTexDumpNodes(void);
void sflCard002584e0(u32 duration);

#endif /* SFL_CARD_H */
