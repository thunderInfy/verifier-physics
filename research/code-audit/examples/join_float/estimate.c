/* Three speeds for two states. The middle one weights the left side twice, so that swapping the states is visible. */
#include "join.h"

static const float WIDTH = 0.7;

static float larger(float a, float b)
{
    if (a > b)
        return a;
    return b;
}

void estimate(const wave_state *left, const wave_state *right, int dim, float *sl, float *sm, float *sr)
{
    float vl = left->u[dim];
    float vr = right->u[dim];
    float w = WIDTH * larger(left->c, right->c);

    *sm = (2.0 * vl + vr) / 3.0;
    if (vl > vr) {
        *sl = vr - w;
        *sr = vl + w;
    } else {
        *sl = vl - w;
        *sr = vr + w;
    }
}
