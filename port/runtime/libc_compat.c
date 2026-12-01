/* Symbols the game expects from CodeWarrior's runtime that the host's shared libc/libm do not
 * export under the same name. */
#include <math.h>

double __sqrt(double x) { return sqrt(x); }
