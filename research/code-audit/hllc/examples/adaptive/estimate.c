/* Written by us from the equations of the Riemann problem, as a test of judge.py: speeds from an estimated star
   pressure, chosen among a linear one, two rarefactions and two shocks. Used with ../struct/face.c. */
#include <math.h>
#include "gas.h"

void estimate(const gas_state *ql, const gas_state *qr, int dim, float *sl, float *sm, float *sr)
{
  float ul = ql->u[dim];
  float ur = qr->u[dim];
  float al = sqrtf(GAMMA * ql->p / ql->rho);
  float ar = sqrtf(GAMMA * qr->p / qr->rho);
  float low = ql->p;
  float high = qr->p;
  float ps = 0.5f * (ql->p + qr->p) - 0.125f * (ur - ul) * (ql->rho + qr->rho) * (al + ar);
  float left;
  float right;
  float ml;
  float mr;
  if (low > high) {
    low = qr->p;
    high = ql->p;
  }
  if (ps < low) {
    float z = (GAMMA - 1.0f) / (2.0f * GAMMA);
    ps = powf((al + ar - 0.5f * (GAMMA - 1.0f) * (ur - ul)) / (al / powf(ql->p, z) + ar / powf(qr->p, z)), 1.0f / z);
  } else if (ps > high) {
    float gl = sqrtf(2.0f / (GAMMA + 1.0f) / ql->rho / (ps + (GAMMA - 1.0f) / (GAMMA + 1.0f) * ql->p));
    float gr = sqrtf(2.0f / (GAMMA + 1.0f) / qr->rho / (ps + (GAMMA - 1.0f) / (GAMMA + 1.0f) * qr->p));
    ps = (gl * ql->p + gr * qr->p - (ur - ul)) / (gl + gr);
  } else if (high > 2.0f * low) {
    ps = high;
  }
  left = ul - al;
  right = ur + ar;
  if (ps > ql->p) left = ul - al * sqrtf(1.0f + (GAMMA + 1.0f) / (2.0f * GAMMA) * (ps / ql->p - 1.0f));
  if (ps > qr->p) right = ur + ar * sqrtf(1.0f + (GAMMA + 1.0f) / (2.0f * GAMMA) * (ps / qr->p - 1.0f));
  if (ur - ar < left) left = ur - ar;
  if (ul + al > right) right = ul + al;
  ml = ql->rho * (left - ul);
  mr = qr->rho * (right - ur);
  *sl = left;
  *sr = right;
  *sm = (qr->p - ql->p + ml * ul - mr * ur) / (ml - mr);
}
