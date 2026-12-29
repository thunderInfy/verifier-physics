/* Invented formulas in float, double and both, with powers. They are not a gas and not a published method. */
#include <math.h>

typedef struct {
    float speed;
    double depth; /* 4 bytes of padding before it */
    float limit;
} probe;

typedef struct {
    float load;
    double sum;
} reading;

static const float RATE = 5.0 / 3.0 - 1.0; /* 2/3; as a float it is off by 2e-8 */

/* Continuous at the branch. The condition is on a rounded value. */
void settle(const probe *p, reading *o)
{
    float q = p->speed * RATE + 0.1f;
    double t = p->depth * p->speed;

    if (q > p->limit)
        o->load = 0.5 * q + 0.25f * p->limit;
    else
        o->load = 0.25f * q + 0.5 * p->limit;
    o->sum = t + o->load;
}

/* Continuous: at r = s both arms have the same two powers. */
void grown(float r, double s, double *o)
{
    if (r > s)
        o[0] = pow(r, 1.0 / 3.0) * powf(s, -5.0f / 7.0f);
    else
        o[0] = pow(s, 1.0 / 3.0) / pow(r, 5.0 / 7.0);
}

/* A jump at r = s, of the size of the power itself. */
void dropped(float r, float s, float *o)
{
    if (r > s)
        o[0] = 2.0f * powf(r, 1.0f / 3.0f);
    else
        o[0] = powf(s, 1.0f / 3.0f);
}

/* No jump at r = s, but that needs r^(1/3) r^(2/3) = r, which free symbols do not know. */
void split(float r, float s, float *o)
{
    if (r > s)
        o[0] = powf(r, 1.0f / 3.0f) * powf(r, 2.0f / 3.0f);
    else
        o[0] = s;
}
