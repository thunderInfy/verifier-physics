/* Written by us from the equations in hllc/PROPERTIES.md, as a test of judge.py. */
#ifndef GAS_H
#define GAS_H

#define GAMMA (5.0f / 3.0f)

typedef struct {
  float rho;
  float u[2];
  float p;
} gas_state;

typedef struct {
  float f[4]; /* mass, momentum along 0, momentum along 1, energy */
} gas_flux;

void estimate(const gas_state *ql, const gas_state *qr, int dim, float *sl, float *sm, float *sr, float *span);

#endif
