/* Three speeds for two states. The middle one weights the left side twice, so that swapping the states is visible. */
#include "join.h"

static const double WIDTH = 0.5;

static double larger(double a, double b)
{
    if (a > b)
        return a;
    return b;
}

void estimate(const wave_state *left, const wave_state *right, int dim, double *sl, double *sm, double *sr)
{
    double vl = left->u[dim];
    double vr = right->u[dim];
    double w = WIDTH * larger(left->c, right->c);

    *sm = (2.0 * vl + vr) / 3.0;
    if (vl > vr) {
        *sl = vr - w;
        *sr = vl + w;
    } else {
        *sl = vl - w;
        *sr = vr + w;
    }
}
