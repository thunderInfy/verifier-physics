/* Our own example: the solution of the Riemann problem for Burgers' equation at x = 0. It jumps where the shock speed
   changes sign. The inner u hides the outer one. */

typedef struct { double u; } state;

void burgers_state(const state *l, const state *r, state *out)
{
  double u = l->u;
  if (l->u > r->u) {
    double u = 0.5 * (l->u + r->u);
    if (u < 0.0) {
      out->u = r->u;
      return;
    }
  } else if (l->u <= 0.0) {
    u = r->u >= 0.0 ? 0.0 : r->u;
  }
  out->u = u;
}
