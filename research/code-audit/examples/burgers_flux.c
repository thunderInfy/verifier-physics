/* Our own example: Godunov flux for Burgers' equation, f(u) = u^2/2. Nested if / else if. Continuous. */
#include <math.h>

typedef struct { double u; } state;
typedef struct { double f; } flux;

void burgers_flux(const state *l, const state *r, flux *out)
{
  double fl = 0.5 * l->u * l->u;
  double fr = 0.5 * r->u * r->u;
  if (l->u > r->u) {
    double s = 0.5 * (l->u + r->u);
    if (s > 0.0)
      out->f = fl;
    else
      out->f = fr;
  } else if (l->u > 0.0) {
    out->f = fl;
  } else if (r->u < 0.0) {
    out->f = fr;
  } else {
    out->f = 0.0;
  }
}
