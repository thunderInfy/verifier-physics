/* Our own example: linear advection with minmod slopes, four cells. ?: inside expressions, branches in a called
   function. The sign of the speed is asked twice, so half of the paths are impossible. */
#include <math.h>

typedef struct { double a; } params;
typedef struct { double um; double u0; double u1; double u2; } cells;
typedef struct { double d; double e; } pair;
typedef struct { double f; } flux;

static void minmod(const pair *p, flux *out)
{
  if (p->d * p->e <= 0.0) {
    out->f = 0.0;
    return;
  }
  if (fabs(p->d) < fabs(p->e))
    out->f = p->d;
  else
    out->f = p->e;
}

void advection_minmod(const params *p, const cells *c, flux *out)
{
  pair s;
  flux m;
  s.d = p->a > 0.0 ? c->u0 - c->um : c->u2 - c->u1;
  s.e = c->u1 - c->u0;
  minmod(&s, &m);
  out->f = p->a * (p->a > 0.0 ? c->u0 + 0.5 * m.f : c->u1 - 0.5 * m.f);
}
