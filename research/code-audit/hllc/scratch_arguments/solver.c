/* Written by us from the equations in hllc/PROPERTIES.md, as a test of judge.py. A state is an array rho, u, v, p, a flux an
   array of the same length. `work` of `face` is scratch space of the caller; `split` gives two results, u and f. */
#include <math.h>

#define GAMMA (5.0f / 3.0f)

static void speeds(const float ql[4], const float qr[4], int dim, float *sl, float *sm, float *sr)
{
  float unl = ql[1 + dim];
  float unr = qr[1 + dim];
  float al = sqrtf(GAMMA * ql[3] / ql[0]);
  float ar = sqrtf(GAMMA * qr[3] / qr[0]);
  float left = fminf(unl - al, unr - ar);
  float right = fmaxf(unl + al, unr + ar);
  float ml = ql[0] * (left - unl);
  float mr = qr[0] * (right - unr);
  *sl = left;
  *sr = right;
  *sm = (qr[3] - ql[3] + ml * unl - mr * unr) / (ml - mr);
}

static float energy(const float q[4])
{
  return q[3] / (GAMMA - 1.0f) + 0.5f * q[0] * (q[1] * q[1] + q[2] * q[2]);
}

/* the conserved variables u of the state q, and its flux f, which is made from u */
static void split(const float q[4], int dim, float u[4], float f[4])
{
  int in = 1 + dim;
  int it = 2 - dim;
  float un = q[in];
  u[0] = q[0];
  u[1] = q[0] * q[1];
  u[2] = q[0] * q[2];
  u[3] = energy(q);
  f[0] = u[in];
  f[in] = u[in] * un + q[3];
  f[it] = u[it] * un;
  f[3] = (u[3] + q[3]) * un;
}

static void copy(const float *q, float *f)
{
  f[0] = q[0];
  f[1] = q[1];
  f[2] = q[2];
  f[3] = q[3];
}

/* the flux beside the contact on the side of the state q, whose outer wave has speed s */
static void star(const float q[4], int dim, float s, float sm, float f[4])
{
  int in = 1 + dim;
  int it = 2 - dim;
  float u[4];
  float m = q[0] * (s - q[in]);
  float rs = m / (s - sm);
  float es;
  split(q, dim, u, f);
  es = rs * (u[3] / q[0] + (sm - q[in]) * (sm + q[3] / m));
  f[0] += s * (rs - u[0]);
  f[in] += s * (rs * sm - u[in]);
  f[it] += s * (rs * q[it] - u[it]);
  f[3] += s * (es - u[3]);
}

static void sample(const float ql[4], const float qr[4], int dim, float at, float sl, float sm, float sr, float f[4])
{
  float u[4];
  if (sl >= at) {
    split(ql, dim, u, f);
  } else if (sr <= at) {
    split(qr, dim, u, f);
  } else if (sm >= at) {
    star(ql, dim, sl, sm, f);
  } else {
    star(qr, dim, sr, sm, f);
  }
}

static int empties(const float ql[4], const float qr[4], int dim)
{
  float al = sqrtf(GAMMA * ql[3] / ql[0]);
  float ar = sqrtf(GAMMA * qr[3] / qr[0]);
  if (qr[1 + dim] - ql[1 + dim] >= 2.0f * (al + ar) / (GAMMA - 1.0f)) return 1;
  return 0;
}

/* the state at the face when a vacuum opens between the two states */
static void vacuum(const float ql[4], const float qr[4], int dim, float at, float w[4])
{
  int in = 1 + dim;
  int it = 2 - dim;
  float al = sqrtf(GAMMA * ql[3] / ql[0]);
  float ar = sqrtf(GAMMA * qr[3] / qr[0]);
  float ul = ql[in];
  float ur = qr[in];
  if (ul - al >= at) {
    copy(ql, w);
  } else if (ul + 2.0f * al / (GAMMA - 1.0f) > at) {
    float a = (2.0f * al + (GAMMA - 1.0f) * (ul - at)) / (GAMMA + 1.0f);
    w[0] = ql[0] * powf(a / al, 2.0f / (GAMMA - 1.0f));
    w[in] = at + a;
    w[it] = ql[it];
    w[3] = ql[3] * powf(a / al, 2.0f * GAMMA / (GAMMA - 1.0f));
  } else if (ur + ar <= at) {
    copy(qr, w);
  } else if (ur - 2.0f * ar / (GAMMA - 1.0f) < at) {
    float a = (2.0f * ar - (GAMMA - 1.0f) * (ur - at)) / (GAMMA + 1.0f);
    w[0] = qr[0] * powf(a / ar, 2.0f / (GAMMA - 1.0f));
    w[in] = at - a;
    w[it] = qr[it];
    w[3] = qr[3] * powf(a / ar, 2.0f * GAMMA / (GAMMA - 1.0f));
  } else {
    w[0] = 0.0f;
    w[1] = 0.0f;
    w[2] = 0.0f;
    w[3] = 0.0f;
  }
}

void face(const float ql[4], const float qr[4], int dim, float at, float work[4], float f[4])
{
  if (empties(ql, qr, dim)) {
    float u[4];
    vacuum(ql, qr, dim, at, work);
    split(work, dim, u, f);
  } else {
    float sl;
    float sm;
    float sr;
    speeds(ql, qr, dim, &sl, &sm, &sr);
    sample(ql, qr, dim, at, sl, sm, sr, f);
  }
}
