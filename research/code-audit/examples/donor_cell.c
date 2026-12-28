/* Our own example: water carried through a face from the cell it leaves; cells may be dry (h = 0). The second operand
   of && and || would divide by zero there. It jumps where one side stops flowing while the other flows in. */

typedef struct { double h; double m; } state;
typedef struct { double f; } flux;

void donor_cell(const state *l, const state *r, flux *out)
{
  if (l->h != 0.0 && l->m / l->h > 0.0) {
    out->f = l->m;
  } else {
    if (!(r->h == 0.0 || r->m / r->h >= 0.0))
      out->f = r->m;
    else
      out->f = 0.0;
  }
}
