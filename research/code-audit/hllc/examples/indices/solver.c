/* Written by us from the equations in hllc/PROPERTIES.md, as a test of judge.py. A state is an array rho, u, v, p. The
   functions differ in how they get the direction: as an index into that array, as the two indices of the normal and the
   transverse velocity, or not at all because they get the normal velocities themselves.
   FIRST is the value of `dim` that means "along u" at the entry; the next integer means "along v". */
#include <math.h>

#ifndef FIRST
#define FIRST 0
#endif
#define GAMMA (5.0f / 3.0f)

/* a state in the frame of the face: normal and transverse velocity */
typedef struct {
  float rho, un, ut, p;
} rotated;

static void speeds(float rl, float unl, float pl, float rr, float unr, float pr, float *sl, float *sm, float *sr)
{
  float al = sqrtf(GAMMA * pl / rl);
  float ar = sqrtf(GAMMA * pr / rr);
  float left = fminf(unl - al, unr - ar);
  float right = fmaxf(unl + al, unr + ar);
  float ml = rl * (left - unl);
  float mr = rr * (right - unr);
  *sl = left;
  *sr = right;
  *sm = (pr - pl + ml * unl - mr * unr) / (ml - mr);
}

static float energy(const float q[4])
{
  return q[3] / (GAMMA - 1.0f) + 0.5f * q[0] * (q[1] * q[1] + q[2] * q[2]);
}

/* in, it: where the normal and the transverse component are, in a state and in a flux */
static void sample(const float ql[4], const float qr[4], int in, int it, float at, float sl, float sm, float sr,
                   float f[4])
{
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

/* k: where the normal velocity is in a state */
static int empties(const float ql[4], const float qr[4], int k)
{
  float al = sqrtf(GAMMA * ql[3] / ql[0]);
  float ar = sqrtf(GAMMA * qr[3] / qr[0]);
  if (qr[k] - ql[k] >= 2.0f * (al + ar) / (GAMMA - 1.0f)) return 1;
  return 0;
}

static void vacuum(const float ql[4], const float qr[4], int k, float at, rotated *w)
{
  int other = 3 - k;
  float al = sqrtf(GAMMA * ql[3] / ql[0]);
  float ar = sqrtf(GAMMA * qr[3] / qr[0]);
  float ul = ql[k];
  float ur = qr[k];
  if (ul - al >= at) {
    w->rho = ql[0];
    w->un = ul;
    w->ut = ql[other];
    w->p = ql[3];
  } else if (ul + 2.0f * al / (GAMMA - 1.0f) > at) {
    float a = (2.0f * al + (GAMMA - 1.0f) * (ul - at)) / (GAMMA + 1.0f);
    w->rho = ql[0] * powf(a / al, 2.0f / (GAMMA - 1.0f));
    w->un = at + a;
    w->ut = ql[other];
    w->p = ql[3] * powf(a / al, 2.0f * GAMMA / (GAMMA - 1.0f));
  } else if (ur + ar <= at) {
    w->rho = qr[0];
    w->un = ur;
    w->ut = qr[other];
    w->p = qr[3];
  } else if (ur - 2.0f * ar / (GAMMA - 1.0f) < at) {
    float a = (2.0f * ar - (GAMMA - 1.0f) * (ur - at)) / (GAMMA + 1.0f);
    w->rho = qr[0] * powf(a / ar, 2.0f / (GAMMA - 1.0f));
    w->un = at - a;
    w->ut = qr[other];
    w->p = qr[3] * powf(a / ar, 2.0f * GAMMA / (GAMMA - 1.0f));
  } else {
    w->rho = 0.0f;
    w->un = 0.0f;
    w->ut = 0.0f;
    w->p = 0.0f;
  }
}

/* the flux of one state, given by its normal and its transverse velocity; f has fixed axes */
static void put(int axis, float rho, float un, float ut, float p, float f[4])
{
  int other = (axis + 1) % 2;
  f[0] = rho * un;
  f[1 + axis] = rho * un * un + p;
  f[1 + other] = rho * un * ut;
  f[3] = un * (p / (GAMMA - 1.0f) + 0.5f * rho * (un * un + ut * ut) + p);
}

void face(const float ql[4], const float qr[4], int dim, float at, float f[4])
{
  int axis = dim - FIRST;
  int in = axis + 1;
  int it = 2 - axis;
  if (empties(ql, qr, in)) {
    rotated w;
    vacuum(ql, qr, in, at, &w);
    put(axis, w.rho, w.un, w.ut, w.p, f);
  } else {
    float sl;
    float sm;
    float sr;
    speeds(ql[0], ql[in], ql[3], qr[0], qr[in], qr[3], &sl, &sm, &sr);
    sample(ql, qr, in, it, at, sl, sm, sr, f);
  }
}
