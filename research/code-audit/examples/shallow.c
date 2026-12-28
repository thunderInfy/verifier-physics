/* Our own small example for the audit tool: shallow water, first order, two-wave interface update. */
#include <math.h>
#include <stdbool.h>

typedef struct { double h; double m; } state;
typedef struct { double g; } params;
typedef struct { double fh; double fm; } flux;
typedef struct { double lo; double hi; } speeds;
typedef struct { flux one; flux two; } waves;

static inline bool state_ok(const state *u) { double h = u->h; return h > 0.0; }
static inline bool params_ok(const params *p) { return p->g > 0.0; }

static inline void sw_flux(const params *p, const state *u, flux *out)
{
  double v = u->m / u->h;
  out->fh = u->m;
  out->fm = u->m * v + 0.5 * p->g * u->h * u->h;
}

static inline void sw_speeds(const params *p, const state *u, speeds *out)
{
  double v = u->m / u->h;
  double c = sqrt(p->g * u->h);
  out->lo = v - c;
  out->hi = v + c;
}

static inline void outer(const state *l, const state *r, const params *p, speeds *out)
{
  speeds sl;
  speeds sr;
  sw_speeds(p, l, &sl);
  sw_speeds(p, r, &sr);
  out->lo = fmin(sl.lo, sr.lo);
  out->hi = fmax(sl.hi, sr.hi);
}

static inline void split(const state *l, const state *r, const params *p, waves *out)
{
  speeds s;
  flux fl;
  flux fr;
  outer(l, r, p, &s);
  sw_flux(p, l, &fl);
  sw_flux(p, r, &fr);
  double dh = r->h - l->h;
  double dm = r->m - l->m;
  double width = s.hi - s.lo;
  double mid = 0.5 * (s.lo + s.hi);
  double wh = (mid * dh - (fr.fh - fl.fh)) / width;
  double wm = (mid * dm - (fr.fm - fl.fm)) / width;
  out->one.fh = 0.5 * dh + wh;
  out->one.fm = 0.5 * dm + wm;
  out->two.fh = 0.5 * dh - wh;
  out->two.fm = 0.5 * dm - wm;
}

static inline void to_left(const state *l, const state *r, const params *p, flux *out)
{
  waves w;
  speeds s;
  split(l, r, p, &w);
  outer(l, r, p, &s);
  out->fh = w.one.fh * fmin(s.lo, 0.0) + w.two.fh * fmin(s.hi, 0.0);
  out->fm = w.one.fm * fmin(s.lo, 0.0) + w.two.fm * fmin(s.hi, 0.0);
}

static inline void to_right(const state *l, const state *r, const params *p, flux *out)
{
  waves w;
  speeds s;
  split(l, r, p, &w);
  outer(l, r, p, &s);
  out->fh = w.one.fh * fmax(s.lo, 0.0) + w.two.fh * fmax(s.hi, 0.0);
  out->fm = w.one.fm * fmax(s.lo, 0.0) + w.two.fm * fmax(s.hi, 0.0);
}
