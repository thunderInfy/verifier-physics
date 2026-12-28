/* Our own example: HLL flux for shallow water with the smallest and largest one-sided speeds. Early return. */
#include <math.h>

typedef struct { double h; double m; } state;
typedef struct { double g; } params;
typedef struct { double fh; double fm; } flux;

static void physical(const params *p, const state *u, flux *out)
{
  out->fh = u->m;
  out->fm = u->m * u->m / u->h + 0.5 * p->g * u->h * u->h;
}

void shallow_hll(const params *p, const state *l, const state *r, flux *out)
{
  flux fl;
  flux fr;
  physical(p, l, &fl);
  physical(p, r, &fr);
  double cl = sqrt(p->g * l->h);
  double cr = sqrt(p->g * r->h);
  double lo = fmin(l->m / l->h - cl, r->m / r->h - cr);
  double hi = fmax(l->m / l->h + cl, r->m / r->h + cr);
  if (lo >= 0.0) {
    out->fh = fl.fh;
    out->fm = fl.fm;
    return;
  } else if (hi <= 0.0) {
    out->fh = fr.fh;
    out->fm = fr.fm;
    return;
  }
  out->fh = (hi * fl.fh - lo * fr.fh + lo * hi * (r->h - l->h)) / (hi - lo);
  out->fm = (hi * fl.fm - lo * fr.fm + lo * hi * (r->m - l->m)) / (hi - lo);
}
