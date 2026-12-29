/* The entry point and the sampler: the flux at the speed xi, from the three speeds of estimate.c. */
#include "join.h"

static double carried(const wave_state *q, int dim, int i)
{
    return q->u[dim] * q->u[i];
}

static int before(double at, double speed)
{
    if (at <= speed)
        return 1;
    return 0;
}

static double blend(const wave_state *a, const wave_state *b, int dim, int i, double sl, double sr)
{
    return (sr * carried(a, dim, i) - sl * carried(b, dim, i) + sl * sr * (b->u[i] - a->u[i])) / (sr - sl);
}

static void sample(const wave_state *left, const wave_state *right, int dim, double sl, double sm, double sr, double at,
                   wave_flux *out)
{
    int other = (dim + 1) % 2;

    if (before(at, sl)) {
        out->f[0] = carried(left, dim, 0);
        out->f[1] = carried(left, dim, 1);
    } else if (at >= sr) {
        out->f[0] = carried(right, dim, 0);
        out->f[1] = carried(right, dim, 1);
    } else {
        out->f[dim] = blend(left, right, dim, dim, sl, sr);
        if (before(at, sm))
            out->f[other] = sm * left->u[other];
        else
            out->f[other] = sm * right->u[other];
    }
}

void face_flux(const wave_state *ql, const wave_state *qr, int dim, double xi, wave_flux *flux)
{
    double sl;
    double sm;
    double sr;

    estimate(ql, qr, dim, &sl, &sm, &sr);
    sample(ql, qr, dim, sl, sm, sr, xi, flux);
}
