/* Our own example. Flux of linear sound waves between two cells, with arrays, doubles by value and options:
   q[0] is the pressure, q[1] the velocity, k the bulk modulus, d the density.
   Default: the upwind flux. -D CENTRAL: the mean of both fluxes. -D DAMP=x: the upwind part is scaled by x. */
#include <math.h>
#include <stdio.h>

#ifndef DAMP
#define DAMP 1.0
#endif

static void one_side(const double *q, double k, double d, double f[2])
{
  d = 1 / d;
  f[0] = k * q[1];
  f[1] = q[0];
  f[1] *= d;
}

void sound_flux(const double ql[2], const double qr[2], double k, double d, double *f, double *fastest)
{
  double c = sqrt(k / d);
  one_side(ql, k, d, f);
#ifdef CENTRAL
  f[0] += k * qr[1];
  f[1] += qr[0] / d;
#else
  double jump = qr[0] - ql[0];
  f[0] += k * qr[1] - c * (double)(jump) * DAMP;
  f[1] += qr[0] / d - c * (qr[1] - ql[1]) * DAMP;
#endif
  f[0] /= (double)2;
  f[1] /= 1.0 + 1.0;
  if (c > fastest[0])
    fastest[0] = c;
  else
    fastest[0] *= 1.0;
}
