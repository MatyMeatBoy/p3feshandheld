/* Storage for the software EE/VU0 register model (port/include/ps2_vu0.h). */
#include "../include/ps2_vu0.h"

P3Q p3_vf[32] = {[0] = {.f = {0.0f, 0.0f, 0.0f, 1.0f}}};
P3Q p3_acc;
float p3_q;
P3Q p3_gpr[32];
P3Q p3_fpr[32];
