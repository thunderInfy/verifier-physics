/* Our own small example for the audit tool: the scheme of shallow.c with arrays, a double and an option.
   Read with -D HALF=0.5; another value of HALF gives a wrong pressure. */
#include <math.h>
#include <stdbool.h>

static inline bool state_ok(const double u[2]) { return u[0] > 0.0; }
static inline bool params_ok(double g) { return g > 0.0; }

static inline void sw_flux(double g, const double u[2], double *f0, double *f1)
{
  double v = u[1] / u[0];
  *f0 = u[1];
  *f1 = u[1] * v + HALF * g * u[0] * u[0];
}

static inline void sw_speeds(double g, const double u[2], double *lo, double *hi)
{
  double v = u[1] / u[0];
  double c = sqrt(g * u[0]);
  *lo = v - c;
  *hi = v + c;
}

static inline void outer(const double l[2], const double r[2], double g, double *lo, double *hi)
{
  double llo, lhi, rlo, rhi;
  sw_speeds(g, l, &llo, &lhi);
  sw_speeds(g, r, &rlo, &rhi);
  *lo = fmin(llo, rlo);
  *hi = fmax(lhi, rhi);
}

/* The two waves of the interface: a_i + b_i = r[i] - l[i]. */
static inline void split(const double l[2], const double r[2], double g, double *a0, double *a1, double *b0, double *b1)
{
  double lo, hi, fl0, fl1, fr0, fr1;
  outer(l, r, g, &lo, &hi);
  sw_flux(g, l, &fl0, &fl1);
  sw_flux(g, r, &fr0, &fr1);
  double d0 = r[0] - l[0];
  double d1 = r[1] - l[1];
  double mid = 0.5 * (lo + hi);
  double w0 = (mid * d0 - (fr0 - fl0)) / (hi - lo);
  double w1 = (mid * d1 - (fr1 - fl1)) / (hi - lo);
  *a0 = 0.5 * d0 + w0;
  *a1 = 0.5 * d1 + w1;
  *b0 = 0.5 * d0 - w0;
  *b1 = 0.5 * d1 - w1;
}

static inline void to_left(const double l[2], const double r[2], double g, double out[2])
{
  double lo, hi, a0, a1, b0, b1;
  split(l, r, g, &a0, &a1, &b0, &b1);
  outer(l, r, g, &lo, &hi);
  out[0] = a0 * fmin(lo, 0.0) + b0 * fmin(hi, 0.0);
  out[1] = a1 * fmin(lo, 0.0) + b1 * fmin(hi, 0.0);
}

static inline void to_right(const double l[2], const double r[2], double g, double out[2])
{
  double lo, hi, a0, a1, b0, b1;
  split(l, r, g, &a0, &a1, &b0, &b1);
  outer(l, r, g, &lo, &hi);
  out[0] = a0 * fmax(lo, 0.0) + b0 * fmax(hi, 0.0);
  out[1] = a1 * fmax(lo, 0.0) + b1 * fmax(hi, 0.0);
}
