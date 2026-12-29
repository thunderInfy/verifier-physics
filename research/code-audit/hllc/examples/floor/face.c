/* Written by us from the equations in hllc/PROPERTIES.md, as a test of judge.py. Density and pressure have a floor. */
#include <math.h>
#include "../struct/gas.h"

#define SMALL_RHO 1.0e-3f
#define SMALL_P 1.0e-4f

static void sample(const gas_state *ql, const gas_state *qr, int dim, float sl, float sm, float sr, gas_flux *out)
{
  int other = (dim + 1) % 2;
  if (sm >= 0.0f) {
    float u = ql->u[dim];
    float v = ql->u[other];
    float e = ql->p / (GAMMA - 1.0f) + 0.5f * ql->rho * (u * u + v * v);
    out->f[0] = ql->rho * u;
    out->f[1 + dim] = ql->rho * u * u + ql->p;
    out->f[1 + other] = ql->rho * u * v;
    out->f[3] = u * (e + ql->p);
    if (sl < 0.0f) {
      float c = ql->rho * (sl - u) / (sl - sm);
      out->f[0] += sl * (c - ql->rho);
      out->f[1 + dim] += sl * (c * sm - ql->rho * u);
      out->f[1 + other] += sl * (c - ql->rho) * v;
      out->f[3] += sl * (c * (e / ql->rho + (sm - u) * (sm + ql->p / (ql->rho * (sl - u)))) - e);
    }
  } else {
    float u = qr->u[dim];
    float v = qr->u[other];
    float e = qr->p / (GAMMA - 1.0f) + 0.5f * qr->rho * (u * u + v * v);
    out->f[0] = qr->rho * u;
    out->f[1 + dim] = qr->rho * u * u + qr->p;
    out->f[1 + other] = qr->rho * u * v;
    out->f[3] = u * (e + qr->p);
    if (sr > 0.0f) {
      float c = qr->rho * (sr - u) / (sr - sm);
      out->f[0] += sr * (c - qr->rho);
      out->f[1 + dim] += sr * (c * sm - qr->rho * u);
      out->f[1 + other] += sr * (c - qr->rho) * v;
      out->f[3] += sr * (c * (e / qr->rho + (sm - u) * (sm + qr->p / (qr->rho * (sr - u)))) - e);
    }
  }
}

void face(const gas_state *ql, const gas_state *qr, int dim, gas_flux *out)
{
  gas_state a;
  gas_state b;
  float sl;
  float sm;
  float sr;
  a.rho = fmaxf(ql->rho, SMALL_RHO);
  a.u[0] = ql->u[0];
  a.u[1] = ql->u[1];
  a.p = fmaxf(ql->p, SMALL_P);
  b.rho = fmaxf(qr->rho, SMALL_RHO);
  b.u[0] = qr->u[0];
  b.u[1] = qr->u[1];
  b.p = fmaxf(qr->p, SMALL_P);
  estimate(&a, &b, dim, &sl, &sm, &sr);
  sample(&a, &b, dim, sl, sm, sr, out);
}
