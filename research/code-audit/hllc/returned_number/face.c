#include <math.h>
#include "gas.h"

static float energy(const gas_state *q)
{
  return q->p / (GAMMA - 1.0f) + 0.5f * q->rho * (q->u[0] * q->u[0] + q->u[1] * q->u[1]);
}

/* writes the flux of the state and returns its total energy density */
static float phys(const gas_state *q, int dim, gas_flux *out)
{
  int other = (dim + 1) % 2;
  float m = q->rho * q->u[dim];
  float e = energy(q);
  out->f[0] = m;
  out->f[1 + dim] = m * q->u[dim] + q->p;
  out->f[1 + other] = m * q->u[other];
  out->f[3] = q->u[dim] * (e + q->p);
  return e;
}

static void star(const gas_state *q, int dim, float s, float sm, gas_flux *out)
{
  int other = (dim + 1) % 2;
  float e = phys(q, dim, out);
  float un = q->u[dim];
  float ut = q->u[other];
  float m = q->rho * (s - un);
  float rs = m / (s - sm);
  float es = rs * (e / q->rho + (sm - un) * (sm + q->p / m));
  out->f[0] += s * (rs - q->rho);
  out->f[1 + dim] += s * (rs * sm - q->rho * un);
  out->f[1 + other] += s * (rs * ut - q->rho * ut);
  out->f[3] += s * (es - e);
}

static void sample(const gas_state *ql, const gas_state *qr, int dim, float at, float sl, float sm, float sr,
                   gas_flux *out)
{
  if (sl >= at) {
    phys(ql, dim, out);
  } else if (sr <= at) {
    phys(qr, dim, out);
  } else if (sm >= at) {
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

static void vacuum(const gas_state *ql, const gas_state *qr, int dim, float at, gas_state *w)
{
  int other = (dim + 1) % 2;
  float al = sqrtf(GAMMA * ql->p / ql->rho);
  float ar = sqrtf(GAMMA * qr->p / qr->rho);
  float ul = ql->u[dim];
  float ur = qr->u[dim];
  if (ul - al >= at) {
    w->rho = ql->rho;
    w->u[dim] = ul;
    w->u[other] = ql->u[other];
    w->p = ql->p;
  } else if (ul + 2.0f * al / (GAMMA - 1.0f) > at) {
    float a = (2.0f * al + (GAMMA - 1.0f) * (ul - at)) / (GAMMA + 1.0f);
    w->rho = ql->rho * powf(a / al, 2.0f / (GAMMA - 1.0f));
    w->u[dim] = at + a;
    w->u[other] = ql->u[other];
    w->p = ql->p * powf(a / al, 2.0f * GAMMA / (GAMMA - 1.0f));
  } else if (ur + ar <= at) {
    w->rho = qr->rho;
    w->u[dim] = ur;
    w->u[other] = qr->u[other];
    w->p = qr->p;
  } else if (ur - 2.0f * ar / (GAMMA - 1.0f) < at) {
    float a = (2.0f * ar - (GAMMA - 1.0f) * (ur - at)) / (GAMMA + 1.0f);
    w->rho = qr->rho * powf(a / ar, 2.0f / (GAMMA - 1.0f));
    w->u[dim] = at - a;
    w->u[other] = qr->u[other];
    w->p = qr->p * powf(a / ar, 2.0f * GAMMA / (GAMMA - 1.0f));
  } else {
    w->rho = 0.0f;
    w->u[dim] = 0.0f;
    w->u[other] = 0.0f;
    w->p = 0.0f;
  }
}

void face(const gas_state *ql, const gas_state *qr, int dim, float at, gas_flux *out)
{
  float sl;
  float sm;
  float sr;
  if (empties(ql, qr, dim)) {
    gas_state w;
    vacuum(ql, qr, dim, at, &w);
    phys(&w, dim, out);
  } else {
    estimate(ql, qr, dim, &sl, &sm, &sr);
    sample(ql, qr, dim, at, sl, sm, sr, out);
  }
}
