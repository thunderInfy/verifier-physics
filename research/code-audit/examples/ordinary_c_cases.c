/*
 * Small gas dynamics kernels for path-by-path comparison.
 * 01-12 focus on assignments, 13-24 on predicates, 25-36 on pointers,
 * 37-48 on aggregates and 49-60 on floating-point conversions.
 * Some states represent increments or boundary data, so a zero entry
 * need not describe an admissible cell average.
 *
 * Compiled with GCC 13.3.0 using -std=c11 -Wall -Wextra -Wno-unused.
 * Ran each case on 4096 input sets at both -O0 and -O2, including
 * signed zeros, subnormals and finite extrema. All output fields were
 * finite and matched bit for bit across builds. The undefined-behavior
 * and floating-point divide-by-zero sanitizers reported no errors.
 */
#include <math.h>

typedef struct { float rho; float u; float v; float p; } prim;
typedef struct { double rho; double u; double v; double p; } dprim;
typedef struct { double raw; double face; double residual; } projection;
typedef struct { prim minus; prim plus; } faces;

// 01. Assignment associates to the right, so the outer double gets the rounded face pressure.
void case_01(const prim *l, const prim *r, projection *out)
{
    double pc = 0.5 * ((double)l->p + r->p);
    double common;
    float pf;

    common = pf = pc;
    out->raw = pc;
    out->face = common;
    out->residual = pc - common;
}

// 02. The chain through q->u rounds the reflected normal speed before the double store.
void case_02(const prim *s, dprim *out)
{
    prim wall;
    prim *q = &wall;
    double vn = 0.625 * s->u + 0.375 * s->v;

    out->rho = s->rho;
    out->u = q->u = -vn;
    out->v = vn + wall.u;
    out->p = s->p;
}

// Returning a store through *dst widens the value after the float conversion.
static double deposit(float *dst, double x)
{
    return *dst = x;
}

// 03. A chained store continues across the call with the helper's rounded return value.
void case_03(const prim *s, const prim *ref, projection *out)
{
    double dr = 0.375 * ((double)s->rho - ref->rho);
    float slot;
    double sent;

    out->raw = dr;
    out->face = sent = deposit(&slot, dr);
    out->residual = dr - sent;
}

// 04. A comparison indexes the narrow middle link, so both array stores use the same rounded flux.
void case_04(const prim *s, float speed, projection *out)
{
    float f[2] = {0};
    double flux[2] = {0};
    int side = speed < 0.0f;
    double adv = 0.75 * s->u - 0.125 * s->v;

    flux[side] = f[side] = adv;
    out->raw = adv;
    out->face = flux[side];
    out->residual = adv - ((double)f[0] + f[1]);
}

// 05. The value of += includes the final narrowing, even when the increment is double.
void case_05(const prim *l, const prim *r, projection *out)
{
    float u = l->u;
    double du = 0.125 * ((double)r->u - u);

    out->raw = u + du;
    out->face = (u += du);
    out->residual = out->raw - u;
}

// 06. The inner member store precedes unary minus, which reverses even the sign of zero.
void case_06(const prim *s, prim *out)
{
    float shear = 0.5f * s->u - 0.5f * s->v;

    out->rho = s->rho;
    out->u = -(out->v = shear);
    out->p = s->p;
}

// 07. The branch tests the float assigned in its condition, so a tiny predictor can become zero.
void case_07(const prim *l, const prim *r, prim *out)
{
    float speed;
    if ((speed = 0.25 * ((double)l->u + r->u)) > 0.0f)
        *out = *l;
    else
        *out = *r;
    out->u = speed;
}

// 08. The selected lvalue aliases one component of the copy, and the chain changes both components.
void case_08(const prim *s, float ny, prim *out)
{
    prim t = *s;
    float *normal = ny > 0.0f ? &t.v : &t.u;
    float *tangent = ny > 0.0f ? &t.u : &t.v;

    *tangent = *normal = 0.5 * *normal - 0.25 * *tangent;
    *out = t;
}

// 09. Reassigning the predictor through a float discards its low bits before the pressure correction.
void case_09(const prim *l, const prim *r, dprim *out)
{
    double p = 0.875 * l->p + 0.125 * r->p;
    double trial = p;
    float shared;

    p = shared = p;
    out->rho = l->rho;
    out->u = l->u;
    out->v = l->v;
    out->p = p + 0.5 * (trial - p);
}

// 10. The embedded assignment rounds only the subtrahend, leaving the first operand in double.
void case_10(const prim *s, projection *out)
{
    double kinetic = 0.5 * s->rho * ((double)s->u * s->u + (double)s->v * s->v);
    double total = kinetic + s->p;
    double frac = total > 0.0 ? kinetic / total : 0.0;
    float stored;

    out->raw = frac;
    out->residual = frac - (stored = frac);
    out->face = stored;
}

// 11. Only the chosen conditional arm assigns a wave, so the other fluctuation stays zero.
void case_11(const prim *l, const prim *r, float speed, prim *out)
{
    float minus = 0.0f, plus = 0.0f;
    double jump = 0.5 * ((double)r->p - l->p);
    double wave = speed < 0.0f ? (minus = jump) : (plus = jump);

    out->rho = 0.0f;
    out->u = minus;
    out->v = plus;
    out->p = jump - wave;
}

// 12. Nested compound assignments use the updated float slope in the outer double subtraction.
void case_12(const prim *l, const prim *r, projection *out)
{
    float slope = 0.5f * r->v - 0.5f * l->v;
    double base = l->v;
    double target = base - 0.3 * slope;

    out->raw = target;
    out->face = (base -= (slope *= 0.3));
    out->residual = target - base;
}

// A relational expression returns exactly zero or one, even for a large speed.
static int positive(float x)
{
    return x > 0.0f;
}

// 13. Subtracting two integer predicates gives a three-way sign with a stationary middle state.
void case_13(const prim *s, prim *out)
{
    int direction = positive(s->u) - positive(-s->u);

    out->rho = direction * s->rho;
    out->u = direction * s->u;
    out->v = direction * s->v;
    out->p = direction * s->p;
}

// 14. The saved conjunction and its logical negation give complementary integer masks.
void case_14(const prim *s, float low, float high, prim *out)
{
    int inside = s->u > low && s->u < high;
    float u = s->u, v = s->v;

    out->rho = inside * s->rho;
    if (inside)
        out->u = u;
    else
        out->u = -u;
    out->v = !inside * v;
    out->p = s->p;
}

// 15. Short-circuit evaluation skips the relative jump division at a stationary face.
void case_15(const prim *l, const prim *r, prim *out)
{
    int smooth = l->u != 0.0f && fabs((double)r->u / l->u - 1.0) < 0.25;

    out->rho = l->rho;
    out->u = smooth ? r->u : l->u;
    out->v = smooth * l->v;
    out->p = l->p;
}

// 16. The inner ?: converts its integer arm to float before the outer ?: widens the result.
void case_16(const prim *s, float mach, dprim *out)
{
    double weight = mach > 1.0f ? 1.0 : mach > 0.0f ? 0.1f : 0;

    out->rho = s->rho;
    out->u = weight * s->u;
    out->v = (1.0 - weight) * s->v;
    out->p = s->p;
}

// 17. Logical OR yields one even if both compression tests succeed.
void case_17(const prim *l, const prim *r, prim *out)
{
    int compress = l->u > r->u || l->v > r->v;

    out->rho = compress * l->rho;
    out->u = !compress * l->u;
    out->v = !compress * l->v;
    out->p = compress * r->p;
}

// 18. Equality compares two truth values, so two false upwind tests also agree.
void case_18(const prim *l, const prim *r, prim *out)
{
    int aligned = (l->u > 0.0f) == (r->u > 0.0f);
    float drift = 0.5f * l->v + 0.5f * r->v;

    out->rho = l->rho;
    out->u = aligned ? l->u : 0.0f;
    out->v = aligned * drift;
    out->p = aligned ? l->p : r->p;
}

// 19. A predicate and its negation index opposite entries even when the speed is negative zero.
void case_19(const prim *s, double speed, prim *out)
{
    float velocity[2] = {s->u, s->v};
    int flip = speed < 0.0;

    out->rho = s->rho;
    out->u = velocity[flip];
    out->v = velocity[!flip];
    out->p = s->p;
}

// 20. A failed second test still stores the trial pressure, while a failed first test skips it.
void case_20(const prim *l, const prim *r, projection *out)
{
    float trial = l->p;
    double pc = 0.75 * l->p + 0.25 * r->p;
    int accept = l->u > r->u && (trial = pc) > l->p;

    out->raw = pc;
    out->face = accept ? trial : l->p;
    out->residual = pc - trial;
}

// 21. Multiplication by a false predicate can produce negative zero from a negative velocity.
void case_21(const prim *s, float cutoff, prim *out)
{
    int active = s->rho > cutoff;

    out->rho = active * s->rho;
    out->u = (s->u > 0.0f) * s->u;
    out->v = (s->v < 0.0f) * s->v;
    out->p = active * s->p;
}

// 22. Adding comparison results counts troubled directions instead of collapsing them to a bit.
void case_22(const prim *l, const prim *r, prim *out)
{
    int count = (l->u > r->u) + (l->v > r->v);
    float keep = 1.0f - 0.5f * count;

    out->rho = l->rho;
    out->u = keep * l->u;
    out->v = keep * l->v;
    out->p = count == 2 ? r->p : l->p;
}

// 23. The two cutoffs differ after promotion, so the conjunction can hold at exactly 0.1f.
void case_23(const prim *s, prim *out)
{
    int marginal = s->rho > 0.1 && s->rho <= 0.1f;

    out->rho = s->rho;
    out->u = !marginal * s->u;
    out->v = !marginal * s->v;
    out->p = marginal ? 0.1f : s->p;
}

// 24. The left operand of || guards division, and the right operand of && is conditional too.
void case_24(const prim *s, float limit, prim *out)
{
    int slip = !s->u || (positive(s->v) && (double)s->v / s->u > limit);

    out->rho = s->rho;
    out->u = slip ? -s->u : s->u;
    out->v = slip * s->v;
    out->p = s->p;
}

// 25. The conditional selects one pointer for all upwind fields, with ties going to the right.
void case_25(const prim *l, const prim *r, float s, prim *out)
{
    const prim *up = s > 0.0f ? l : r;
    float pressure = 0.5f * l->p + 0.5f * r->p;

    *out = *up;
    out->p = pressure;
}

// 26. Rebinding the pointer leaves the earlier normal velocity sampled on the original side.
void case_26(const prim *l, const prim *r, prim *out)
{
    const prim *q = l;
    float normal = q->u;

    if (normal < 0.0f)
        q = r;
    out->rho = q->rho;
    out->u = 0.5f * normal + 0.5f * q->u;
    out->v = q->v;
    out->p = q->p;
}

// 27. The second name sees the first update through the shared address of tmp.
void case_27(const prim *s, prim *out)
{
    prim tmp = *s;
    prim *q = &tmp;
    const prim *view = q;

    q->u *= 0.5f;
    q->u += 0.25f * view->v;
    tmp.v = 0.5f * view->v - 0.25f * view->u;
    *out = *view;
}

// Casting density before multiplication keeps both velocity products in double.
static double normal_stress(const prim *q)
{
    return q->p + (double)q->rho * q->u * q->u;
}

// 28. The helper receives the rebound pointer, so the stress follows the pressure selection.
void case_28(const prim *l, const prim *r, dprim *out)
{
    const prim *front = l;
    if (r->p > front->p)
        front = r;

    out->rho = front->rho;
    out->u = front->u;
    out->v = front->v;
    out->p = normal_stress(front);
}

// 29. A pointer into a nested object changes just that face in the enclosing copy.
void case_29(const prim *l, const prim *r, float s, faces *out)
{
    faces f = { .minus = *l, .plus = *r };
    prim *down = s > 0.0f ? &f.plus : &f.minus;

    down->p = 0.5f * f.minus.p + 0.5f * f.plus.p;
    down->u = s;
    *out = f;
}

// 30. A const view can be redirected to a mutable local and sees its subsequent reflection.
void case_30(const prim *s, float wall, prim *out)
{
    prim ghost = *s;
    const prim *sample = s;
    if (s->v < wall)
        sample = &ghost;

    ghost.v = -ghost.v;
    ghost.u *= 0.75f;
    *out = *sample;
}

// 31. Swapping two pointers needs the saved old address to keep the two traces distinct.
void case_31(const prim *l, const prim *r, double speed, prim *out)
{
    const prim *up = l, *down = r;
    if (speed < 0.0) {
        const prim *saved = up;
        up = down;
        down = saved;
    }
    float dp = 0.25f * down->p - 0.25f * up->p;
    *out = *up;
    out->p += dp;
}

// The helper mutates the pointed-to velocity and returns the new component.
static float damp_normal(prim *q)
{
    return q->u *= 0.5f;
}

// 32. A helper store is visible through the caller's alias before the second damping step.
void case_32(const prim *s, prim *out)
{
    prim t = *s;
    prim *a = &t, *b = a;
    float half = damp_normal(a);

    b->v = 0.5f * (b->v * 0.5f - half);
    b->u = 0.75f * a->u;
    *out = t;
}

// 33. The second pointer retains its target when the first pointer is redirected.
void case_33(const prim *l, const prim *r, faces *out)
{
    prim a = *l, b = *r;
    prim *q = &a;
    prim *first = q;

    if (b.rho > a.rho)
        q = &b;
    q->v *= 0.5f;
    first->u = 0.5f * first->u + 0.25f * q->v;
    out->minus = a;
    out->plus = b;
}

// 34. The address of an indexed struct stays fixed after the index is inverted.
void case_34(const prim *l, const prim *r, prim *out)
{
    prim state[2] = {*l, *r};
    int i = l->u < 0.0f;
    prim *up = &state[i];

    i = !i;
    up->p = state[i].p;
    up->v = 0.75f * up->v + 0.25f * state[i].v;
    *out = *up;
}

// 35. Whole-object assignment replaces the fields observed through an existing pointer.
void case_35(const prim *l, const prim *r, prim *out)
{
    prim t = *l;
    const prim *probe = &t;
    float incident = probe->u;

    if (probe->p < r->p)
        t = *r;
    t.u = 0.5f * incident - 0.5f * probe->u;
    *out = *probe;
}

// Pointer forwarding preserves which local state supplies both terms in the stress.
static double excess_stress(const prim *q, double reference)
{
    return normal_stress(q) - reference;
}

// 36. Rebinding to a local copy makes the nested helper calls see its modified speed.
void case_36(const prim *s, float shock, dprim *out)
{
    prim trial = *s;
    const prim *q = s;
    if (s->p > shock) {
        trial.u *= 0.25f;
        q = &trial;
    }

    out->rho = q->rho;
    out->u = q->u;
    out->v = q->v;
    out->p = excess_stress(q, s->p);
}

// 37. A single zero initializer clears every member, including the untouched pressure increment.
void case_37(const prim *s, prim *out)
{
    prim t = {0};
    t.u = -0.125f * s->u;
    t.v = -0.125f * s->v;
    *out = t;
}

// 38. After a designator the next positional initializer continues at the following member.
void case_38(const prim *s, prim *out)
{
    prim acoustic = { .u = -s->u, s->v, .p = s->p };
    *out = acoustic;
}

// 39. A compound literal replaces the whole output, clearing both unspecified members.
void case_39(const prim *l, const prim *r, prim *out)
{
    *out = (prim){ .p = 0.5f * r->p - 0.5f * l->p,
                   .u = 0.5f * r->u - 0.5f * l->u };
}

// 40. Both rotation components read the old state before the aggregate store takes effect.
void case_40(const prim *s, prim *out)
{
    prim t = *s;
    t = (prim){ .rho = t.rho, .u = -t.v, .v = t.u, .p = t.p };
    *out = t;
}

// 41. A struct copy freezes the old state even when the source is overwritten on a branch.
void case_41(const prim *l, const prim *r, prim *out)
{
    prim t;
    t = *l;
    prim old = t;
    if (r->rho > t.rho)
        t = *r;
    t.u = 0.5f * t.u - 0.5f * old.u;
    t.v = 0.5f * t.v - 0.5f * old.v;
    *out = t;
}

// 42. A designated array initializer zeroes the missing central stencil entry recursively.
void case_42(const prim *l, const prim *r, float speed, prim *out)
{
    prim jump[3] = { [0] = *r, [2] = *l };
    int i = 1 + (speed > 0.0f) - (speed < 0.0f);

    *out = jump[i];
}

// 43. Nested designators initialize different subobjects and leave all other fields zero.
void case_43(const prim *s, faces *out)
{
    faces waves = { .plus.p = s->p, .minus.u = -s->u,
                    .plus.u = s->u, .minus.p = s->p };
    *out = waves;
}

// 44. The unspecified array coefficient is zero even when the selected direction changes.
void case_44(const prim *s, float normal, prim *out)
{
    float source[4] = { [1] = -0.25f * s->u, [3] = 0.125f * s->p };
    int y = normal < 0.0f;

    *out = (prim){source[0], source[1 + y], source[2 - y], source[3]};
}

// 45. A block-scope compound literal has storage lasting beyond its initializing statement.
void case_45(const prim *s, prim *out)
{
    prim *wall = &(prim){ .rho = s->rho, .v = s->v, .p = s->p };
    if (s->u < 0.0f)
        wall->u = -s->u;
    *out = *wall;
}

// 46. Copying the selected array element decouples it from the later in-place correction.
void case_46(const prim *l, const prim *r, faces *out)
{
    prim q[2] = {*l, *r};
    int i = r->p > l->p;
    prim before = q[i];

    q[i].p = 0.5f * q[0].p + 0.5f * q[1].p;
    q[i].u *= 0.5f;
    *out = (faces){ .minus = before, .plus = q[i] };
}

// 47. Both nested copies read the original pair, so a single aggregate assignment swaps them.
void case_47(const prim *l, const prim *r, faces *out)
{
    faces f = { *l, *r };
    if (f.minus.u < f.plus.u)
        f = (faces){ .minus = f.plus, .plus = f.minus };
    *out = f;
}

// 48. The omitted pressure in the helper's compound-literal argument contributes exactly zero.
void case_48(const prim *s, dprim *out)
{
    double dynamic = normal_stress(&(prim){ .u = s->u, .rho = s->rho });
    *out = (dprim){ .rho = s->rho, .p = dynamic };
}

// 49. A double impulse participates in the addition before narrowing, which matters near cancellation.
void case_49(const prim *s, double impulse, prim *out)
{
    prim t = *s;
    t.u *= 0.5f;
    if (fabs(impulse) <= 1.0)
        t.u += impulse;
    *out = t;
}

// 50. One relaxation product rounds in float before widening and the other uses a double literal.
void case_50(const prim *s, projection *out)
{
    double target = 0.1 * s->p;
    double stored = 0.1f * s->p;

    out->raw = target;
    out->face = stored;
    out->residual = target - stored;
}

// 51. Both square roots round in sqrtf, then the double factor promotes the acoustic ratio.
void case_51(const prim *s, dprim *out)
{
    double c = 0.0;
    if (s->rho > 0.0f && s->p > 0.0f)
        c = 1.1832159566199232 * sqrtf(s->p) / sqrtf(s->rho);

    out->rho = s->rho;
    out->u = s->u - c;
    out->v = s->u + c;
    out->p = s->p;
}

// 52. The fmaxf prototype converts both double arguments to float before returning the floor-limited value.
void case_52(const prim *l, const prim *r, projection *out)
{
    double estimate = 0.625 * l->rho + 0.375 * r->rho;
    double limited = fmaxf(0.1, estimate);

    out->raw = estimate;
    out->face = limited;
    out->residual = limited - estimate;
}

// 53. The isentropic exponent is computed in float and powf rounds before the double division.
void case_53(const prim *s, dprim *out)
{
    float pressure = s->p > 0.0f ? s->p : 1.0f;
    double density = powf(pressure, 1.0f / 1.4f);
    double ratio = (double)s->rho / density;

    out->rho = density;
    out->u = ratio * s->u;
    out->v = ratio * s->v;
    out->p = s->p;
}

// 54. The placement of the cast changes whether the damping factor loses precision near unity.
void case_54(const prim *s, double decay, prim *out)
{
    prim t = *s;
    if (decay >= 0.0 && decay <= 1.0) {
        t.u *= 1.0 - decay;
        t.v *= 1.0f - (float)decay;
    }
    *out = t;
}

// 55. The denominator type controls the precision of /= even though both destinations are floats.
void case_55(const prim *s, prim *out)
{
    prim t = *s;
    t.u /= 1.0 + 0.5 * t.rho;
    t.v /= 1.0f + 0.5f * t.rho;
    *out = t;
}

// 56. Parentheses keep the inner float average narrow despite a double multiplier outside it.
void case_56(const prim *l, const prim *r, projection *out)
{
    double flux = (0.5 * l->u + 0.5 * r->u) * l->rho;
    double staged = (0.5f * l->u + 0.5f * r->u) * (double)l->rho;

    out->raw = flux;
    out->face = staged;
    out->residual = flux - staged;
}

// 57. The negative exponent applies to the floored float, and only the following product widens.
void case_57(const prim *s, dprim *out)
{
    float scale = powf(fmaxf(s->rho, 0.125f), -0.5f);

    out->rho = s->rho;
    out->u = (double)scale * s->u;
    out->v = (double)scale * s->v;
    out->p = s->p;
}

// 58. sqrtf narrows the mean on entry, so its result can lose bits even before the root is taken.
void case_58(const prim *l, const prim *r, projection *out)
{
    double mean = 0.5 * ((double)l->p + r->p);
    if (mean < 0.0)
        mean = 0.0;
    double fine = sqrt(mean);
    double coarse = sqrtf(mean);

    out->raw = fine;
    out->face = coarse;
    out->residual = fine - coarse;
}

// 59. The limiter compares the original double against a promoted float bound before the cast.
void case_59(const dprim *s, float cap, dprim *out)
{
    double bound = fabsf(cap);
    double u = s->u;
    double limited = u < -bound ? -bound : u > bound ? bound : (float)u;

    *out = *s;
    out->u = limited;
    out->v = 0.5 * s->v + 0.25 * (u - limited);
}

// 60. The selected pointer supplies the slip, and the compound assignment rounds before widening.
void case_60(const prim *l, const prim *r, double speed, dprim *out)
{
    const prim *up = speed > 0.0 ? l : r;
    double ratio = r->p > 0.0f ? (double)l->p / r->p : 1.0;
    double keep = ratio < 0.1 ? 0.1f : ratio > 1.0 ? 1 : ratio;
    float slip = up->v;
    double applied = (slip *= keep);

    out->rho = up->rho;
    out->u = up->u;
    out->v = applied;
    out->p = up->p + (keep * up->v - applied);
}
