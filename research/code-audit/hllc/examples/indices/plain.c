/* Written by us from the equations in hllc/PROPERTIES.md, as a test of judge.py. The solver of solver.c, operation by
   operation, but every function gets whole states with fixed axes and the direction argument of the entry. */
#include <math.h>

#define GAMMA (5.0f / 3.0f)

/* rho, u, v, p */
typedef struct {
  float q[4];
} state4;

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

static void sample(const float ql[4], const float qr[4], int dim, float at, float sl, float sm, float sr, float f[4])
{
  int in = 1 + dim;
  int it = 2 - dim;
  float ul = ql[in];
  float ur = qr[in];
  float el = energy(ql);
  float er = energy(qr);
  float fl0 = ql[0] * ul;
  float fln = fl0 * ul + ql[3];
  float flt = fl0 * ql[it];
  float fl3 = ul * (el + ql[3]);
  float fr0 = qr[0] * ur;
  float frn = fr0 * ur + qr[3];
  float frt = fr0 * qr[it];
  float fr3 = ur * (er + qr[3]);

  if (sl >= at) {
    f[0] = fl0;
    f[in] = fln;
    f[it] = flt;
    f[3] = fl3;
  } else if (sr <= at) {
    f[0] = fr0;
    f[in] = frn;
    f[it] = frt;
    f[3] = fr3;
  } else if (sm >= at) {
    float m = ql[0] * (sl - ul);
    float rs = m / (sl - sm);
    float es = rs * (el / ql[0] + (sm - ul) * (sm + ql[3] / m));
    f[0] = fl0 + sl * (rs - ql[0]);
    f[in] = fln + sl * (rs * sm - ql[0] * ul);
    f[it] = flt + sl * (rs * ql[it] - ql[0] * ql[it]);
    f[3] = fl3 + sl * (es - el);
  } else {
    float m = qr[0] * (sr - ur);
    float rs = m / (sr - sm);
    float es = rs * (er / qr[0] + (sm - ur) * (sm + qr[3] / m));
    f[0] = fr0 + sr * (rs - qr[0]);
    f[in] = frn + sr * (rs * sm - qr[0] * ur);
    f[it] = frt + sr * (rs * qr[it] - qr[0] * qr[it]);
    f[3] = fr3 + sr * (es - er);
  }
}

static int empties(const float ql[4], const float qr[4], int dim)
{
  float al = sqrtf(GAMMA * ql[3] / ql[0]);
  float ar = sqrtf(GAMMA * qr[3] / qr[0]);
  if (qr[1 + dim] - ql[1 + dim] >= 2.0f * (al + ar) / (GAMMA - 1.0f)) return 1;
  return 0;
}

static void vacuum(const float ql[4], const float qr[4], int dim, float at, state4 *w)
{
  int in = 1 + dim;
  int it = 2 - dim;
  float al = sqrtf(GAMMA * ql[3] / ql[0]);
  float ar = sqrtf(GAMMA * qr[3] / qr[0]);
  float ul = ql[in];
  float ur = qr[in];
  if (ul - al >= at) {
    w->q[0] = ql[0];
    w->q[in] = ul;
    w->q[it] = ql[it];
    w->q[3] = ql[3];
  } else if (ul + 2.0f * al / (GAMMA - 1.0f) > at) {
    float a = (2.0f * al + (GAMMA - 1.0f) * (ul - at)) / (GAMMA + 1.0f);
    w->q[0] = ql[0] * powf(a / al, 2.0f / (GAMMA - 1.0f));
    w->q[in] = at + a;
    w->q[it] = ql[it];
    w->q[3] = ql[3] * powf(a / al, 2.0f * GAMMA / (GAMMA - 1.0f));
  } else if (ur + ar <= at) {
    w->q[0] = qr[0];
    w->q[in] = ur;
    w->q[it] = qr[it];
    w->q[3] = qr[3];
  } else if (ur - 2.0f * ar / (GAMMA - 1.0f) < at) {
    float a = (2.0f * ar - (GAMMA - 1.0f) * (ur - at)) / (GAMMA + 1.0f);
    w->q[0] = qr[0] * powf(a / ar, 2.0f / (GAMMA - 1.0f));
    w->q[in] = at - a;
    w->q[it] = qr[it];
    w->q[3] = qr[3] * powf(a / ar, 2.0f * GAMMA / (GAMMA - 1.0f));
  } else {
    w->q[0] = 0.0f;
    w->q[in] = 0.0f;
    w->q[it] = 0.0f;
    w->q[3] = 0.0f;
  }
}

static void put(const state4 *w, int dim, float f[4])
{
  int in = 1 + dim;
  int it = 2 - dim;
  float un = w->q[in];
  float ut = w->q[it];
  f[0] = w->q[0] * un;
  f[in] = w->q[0] * un * un + w->q[3];
  f[it] = w->q[0] * un * ut;
  f[3] = un * (w->q[3] / (GAMMA - 1.0f) + 0.5f * w->q[0] * (un * un + ut * ut) + w->q[3]);
}

void face(const float ql[4], const float qr[4], int dim, float at, float f[4])
{
  if (empties(ql, qr, dim)) {
    state4 w;
    vacuum(ql, qr, dim, at, &w);
    put(&w, dim, f);
  } else {
    float sl;
    float sm;
    float sr;
    speeds(ql, qr, dim, &sl, &sm, &sr);
    sample(ql, qr, dim, at, sl, sm, sr, f);
  }
}
