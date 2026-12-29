/* The problem of examples/join in float: padding in the struct, float outputs of the estimator, and a sampling position
   that is a double and becomes a float in the call. It is not a gas and not a published method. */
#ifndef JOIN_H
#define JOIN_H
#include <stddef.h>

typedef struct {
    float c;
    double u[2];
} wave_state;

typedef struct {
    float f[2];
} wave_flux;

void estimate(const wave_state *left, const wave_state *right, int dim, float *sl, float *sm, float *sr);
void face_flux(const wave_state *ql, const wave_state *qr, int dim, double xi, wave_flux *flux);

#endif
