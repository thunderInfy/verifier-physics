#include <math.h>
#include "gas.h"

static float energy(const gas_state *q)
{
  return q->p / (GAMMA - 1.0f) + 0.5f * q->rho * (q->u[0] * q->u[0] + q->u[1] * q->u[1]);
}

/* the flux of one state */
static void flux(const gas_state *q, int dim, gas_flux *out)
{
  int other = (dim + 1) % 2;
  float m = q->rho * q->u[dim];
  out->f[0] = m;
  out->f[1 + dim] = m * q->u[dim] + q->p;
  out->f[1 + other] = m * q->u[other];
  out->f[3] = q->u[dim] * (energy(q) + q->p);
}

/* 1 if the face lies outside the fan: then the flux is written here */
static int outside(const gas_state *ql, const gas_state *qr, int dim, float at, float sl, float sr, gas_flux *out)
{
  if (sl >= at) {
    flux(ql, dim, out);
    return 1;
  }
  if (sr <= at) {
    flux(qr, dim, out);
    return 1;
  }
  return 0;
}

static void star(const gas_state *q, int dim, float s, float sm, gas_flux *out)
{
  int other = (dim + 1) % 2;
  float un = q->u[dim];
  float ut = q->u[other];
  float e = energy(q);
  float m = q->rho * (s - un);
  float rs = m / (s - sm);
  float es = rs * (e / q->rho + (sm - un) * (sm + q->p / m));
  flux(q, dim, out);
  out->f[0] += s * (rs - q->rho);
  out->f[1 + dim] += s * (rs * sm - q->rho * un);
  out->f[1 + other] += s * (rs * ut - q->rho * ut);
  out->f[3] += s * (es - e);
}

static void sample(const gas_state *ql, const gas_state *qr, int dim, float at, float sl, float sm, float sr,
                   gas_flux *out)
{
  if (outside(ql, qr, dim, at, sl, sr, out)) return;
  if (sm >= at) {
    star(ql, dim, sl, sm, out);
  } else {
    star(qr, dim, sr, sm, out);
  }
}

static int empties(const gas_state *ql, const gas_state *qr, int dim)
{
  float al = sqrtf(GAMMA * ql->p / ql->rho);
  float ar = sqrtf(GAMMA * qr->p / qr->rho);
  if (qr->u[dim] - ql->u[dim] >= 2.0f * (al + ar) / (GAMMA - 1.0f)) return 1;
  return 0;
}

static void vacuum(const gas_state *ql, const gas_state *qr, int dim, float at, gas_flux *out)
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
  out->f[0] = rho * un;
  out->f[1 + dim] = rho * un * un + p;
  out->f[1 + other] = rho * un * ut;
  out->f[3] = un * (p / (GAMMA - 1.0f) + 0.5f * rho * (un * un + ut * ut) + p);
}

void face(const gas_state *ql, const gas_state *qr, int dim, float at, gas_flux *out)
{
  float sl;
  float sm;
  float sr;
  if (empties(ql, qr, dim)) {
    vacuum(ql, qr, dim, at, out);
  } else {
    estimate(ql, qr, dim, &sl, &sm, &sr);
    sample(ql, qr, dim, at, sl, sm, sr, out);
  }
}
