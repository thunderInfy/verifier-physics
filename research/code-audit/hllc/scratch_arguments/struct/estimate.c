#include <math.h>
#include "gas.h"

void estimate(const gas_state *ql, const gas_state *qr, int dim, float *sl, float *sm, float *sr, float *span)
{
  float al = sqrtf(GAMMA * ql->p / ql->rho);
  float ar = sqrtf(GAMMA * qr->p / qr->rho);
  float left = fminf(ql->u[dim] - al, qr->u[dim] - ar);
  float right = fmaxf(ql->u[dim] + al, qr->u[dim] + ar);
  float ml = ql->rho * (left - ql->u[dim]);
  float mr = qr->rho * (right - qr->u[dim]);
  *span = right - left; /* for the time step of the caller */
  *sl = left;
  *sr = right;
  *sm = (qr->p - ql->p + ml * ql->u[dim] - mr * qr->u[dim]) / (ml - mr);
}
