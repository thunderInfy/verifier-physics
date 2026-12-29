/* An invented problem in two files, to test joining separately read functions: two transported components and a width.
   It is not a gas and not a published method. */
#ifndef JOIN_H
#define JOIN_H
#include <stddef.h>

typedef struct {
    double u[2];
    double c;
} wave_state;

typedef struct {
    double f[2];
} wave_flux;

void estimate(const wave_state *left, const wave_state *right, int dim, double *sl, double *sm, double *sr);
void face_flux(const wave_state *ql, const wave_state *qr, int dim, double xi, wave_flux *flux);

#endif
