#include <math.h>
#include "gas.h"

static float energy(const gas_state *q)
{
  return q->p / (GAMMA - 1.0f) + 0.5f * q->rho * (q->u[0] * q->u[0] + q->u[1] * q->u[1]);
}

static void sample(const gas_state *ql, const gas_state *qr, int dim, float at, float sl, float sm, float sr,
                   float *ratio, gas_flux *out)
{
  int other = (dim + 1) % 2;
  float ul = ql->u[dim];
  float ur = qr->u[dim];
  float el = energy(ql);
  float er = energy(qr);
  float fl0 = ql->rho * ul;
  float fln = fl0 * ul + ql->p;
  float flt = fl0 * ql->u[other];
  float fl3 = ul * (el + ql->p);
  float fr0 = qr->rho * ur;
  float frn = fr0 * ur + qr->p;
  float frt = fr0 * qr->u[other];
  float fr3 = ur * (er + qr->p);

  *ratio = 1.0f;
  if (sl >= at) {
    out->f[0] = fl0;
    out->f[1 + dim] = fln;
    out->f[1 + other] = flt;
    out->f[3] = fl3;
  } else if (sr <= at) {
    out->f[0] = fr0;
    out->f[1 + dim] = frn;
    out->f[1 + other] = frt;
    out->f[3] = fr3;
  } else if (sm >= at) {
    float m = ql->rho * (sl - ul);
    float rs = m / (sl - sm);
    *ratio = rs / ql->rho;
    float es = rs * (el / ql->rho + (sm - ul) * (sm + ql->p / m));
    out->f[0] = fl0 + sl * (rs - ql->rho);
    out->f[1 + dim] = fln + sl * (rs * sm - ql->rho * ul);
    out->f[1 + other] = flt + sl * (rs * ql->u[other] - ql->rho * ql->u[other]);
    out->f[3] = fl3 + sl * (es - el);
  } else {
    float m = qr->rho * (sr - ur);
    float rs = m / (sr - sm);
    *ratio = rs / qr->rho;
    float es = rs * (er / qr->rho + (sm - ur) * (sm + qr->p / m));
    out->f[0] = fr0 + sr * (rs - qr->rho);
    out->f[1 + dim] = frn + sr * (rs * sm - qr->rho * ur);
    out->f[1 + other] = frt + sr * (rs * qr->u[other] - qr->rho * qr->u[other]);
    out->f[3] = fr3 + sr * (es - er);
  }
}

static int empties(const gas_state *ql, const gas_state *qr, int dim)
{
  float al = sqrtf(GAMMA * ql->p / ql->rho);
  float ar = sqrtf(GAMMA * qr->p / qr->rho);
  if (qr->u[dim] - ql->u[dim] >= 2.0f * (al + ar) / (GAMMA - 1.0f)) return 1;
  return 0;
}

static void vacuum(const gas_state *ql, const gas_state *qr, int dim, float at, gas_state *w, gas_flux *out)
{
  int other = (dim + 1) % 2;
  float al = sqrtf(GAMMA * ql->p / ql->rho);
  float ar = sqrtf(GAMMA * qr->p / qr->rho);
  float ul = ql->u[dim];
  float ur = qr->u[dim];
  float rho;
  float un;
  float ut;
  float p;
  if (ul - al >= at) {
    rho = ql->rho;
    un = ul;
    ut = ql->u[other];
    p = ql->p;
  } else if (ul + 2.0f * al / (GAMMA - 1.0f) > at) {
    float a = (2.0f * al + (GAMMA - 1.0f) * (ul - at)) / (GAMMA + 1.0f);
    rho = ql->rho * powf(a / al, 2.0f / (GAMMA - 1.0f));
    un = at + a;
    ut = ql->u[other];
    p = ql->p * powf(a / al, 2.0f * GAMMA / (GAMMA - 1.0f));
  } else if (ur + ar <= at) {
    rho = qr->rho;
    un = ur;
    ut = qr->u[other];
    p = qr->p;
  } else if (ur - 2.0f * ar / (GAMMA - 1.0f) < at) {
    float a = (2.0f * ar - (GAMMA - 1.0f) * (ur - at)) / (GAMMA + 1.0f);
    rho = qr->rho * powf(a / ar, 2.0f / (GAMMA - 1.0f));
    un = at - a;
    ut = qr->u[other];
    p = qr->p * powf(a / ar, 2.0f * GAMMA / (GAMMA - 1.0f));
  } else {
    rho = 0.0f;
    un = 0.0f;
    ut = 0.0f;
    p = 0.0f;
  }
  w->rho = rho;
  w->u[dim] = un;
  w->u[other] = ut;
  w->p = p;
  out->f[0] = w->rho * un;
  out->f[1 + dim] = w->rho * un * un + w->p;
  out->f[1 + other] = w->rho * un * w->u[other];
  out->f[3] = un * (energy(w) + w->p);
}

void face(const gas_state *ql, const gas_state *qr, int dim, float at, gas_state *w, float *ratio, gas_flux *out)
{
  float sl;
  float sm;
  float sr;
  float span;
  if (empties(ql, qr, dim)) {
    vacuum(ql, qr, dim, at, w, out);
  } else {
    estimate(ql, qr, dim, &sl, &sm, &sr, &span);
    sample(ql, qr, dim, at, sl, sm, sr, ratio, out);
  }
}
