/* Written by us from the equations in hllc/PROPERTIES.md, as a test of judge.py. Plain numbers, one direction, 7/5. */
#include <math.h>

static const float gam = 7.0f / 5.0f;

static void speeds(float rl, float ul, float pl, float rr, float ur, float pr, float *sl, float *sm, float *sr)
{
  float al = sqrtf(gam * pl / rl);
  float ar = sqrtf(gam * pr / rr);
  float a = ul - al;
  float b = ur + ar;
  float dl;
  float dr;
  if (ur - ar < a) a = ur - ar;
  if (ul + al > b) b = ul + al;
  dl = rl * (a - ul);
  dr = rr * (b - ur);
  *sl = a;
  *sr = b;
  *sm = (dl * ul - dr * ur + pr - pl) / (dl - dr);
}

static void euler(float r, float u, float v, float p, float *f0, float *f1, float *f2, float *f3)
{
  float e = p / (gam - 1.0f) + 0.5f * r * (u * u + v * v);
  *f0 = r * u;
  *f1 = r * u * u + p;
  *f2 = r * u * v;
  *f3 = (e + p) * u;
}

static void star(float r, float u, float v, float p, float s, float sm, float *f0, float *f1, float *f2, float *f3)
{
  float e = p / (gam - 1.0f) + 0.5f * r * (u * u + v * v);
  float c = r * (s - u) / (s - sm);
  float ps = p + r * (s - u) * (sm - u);
  *f0 = c * sm;
  *f1 = c * sm * sm + ps;
  *f2 = c * sm * v;
  *f3 = sm * (((s - u) * e - p * u + ps * sm) / (s - sm) + ps);
}

static void choose(float rl, float ul, float vl, float pl, float rr, float ur, float vr, float pr, float sl, float sm,
                   float sr, float *f0, float *f1, float *f2, float *f3)
{
  if (sm >= 0.0f) {
    if (sl >= 0.0f) euler(rl, ul, vl, pl, f0, f1, f2, f3);
    else star(rl, ul, vl, pl, sl, sm, f0, f1, f2, f3);
  } else {
    if (sr <= 0.0f) euler(rr, ur, vr, pr, f0, f1, f2, f3);
    else star(rr, ur, vr, pr, sr, sm, f0, f1, f2, f3);
  }
}

static int gap(float rl, float ul, float pl, float rr, float ur, float pr)
{
  float al = sqrtf(gam * pl / rl);
  float ar = sqrtf(gam * pr / rr);
  if (2.0f / (gam - 1.0f) * (al + ar) > ur - ul) return 1;
  return 0;
}

static void open_gap(float rl, float ul, float vl, float pl, float rr, float ur, float vr, float pr, float *r, float *u,
                     float *v, float *p)
{
  float al = sqrtf(gam * pl / rl);
  float ar = sqrtf(gam * pr / rr);
  float c;
  if (ul >= al) {
    *r = rl;
    *u = ul;
    *v = vl;
    *p = pl;
  } else if (ul + 2.0f / (gam - 1.0f) * al >= 0.0f) {
    c = 2.0f / (gam + 1.0f) + (gam - 1.0f) / (gam + 1.0f) * ul / al;
    *r = rl * powf(c, 2.0f / (gam - 1.0f));
    *u = al * c;
    *v = vl;
    *p = pl * powf(c, 2.0f * gam / (gam - 1.0f));
  } else if (ur <= -ar) {
    *r = rr;
    *u = ur;
    *v = vr;
    *p = pr;
  } else if (ur - 2.0f / (gam - 1.0f) * ar <= 0.0f) {
    c = 2.0f / (gam + 1.0f) - (gam - 1.0f) / (gam + 1.0f) * ur / ar;
    *r = rr * powf(c, 2.0f / (gam - 1.0f));
    *u = -ar * c;
    *v = vr;
    *p = pr * powf(c, 2.0f * gam / (gam - 1.0f));
  } else {
    *r = 0.0f;
    *u = 0.0f;
    *v = 0.0f;
    *p = 0.0f;
  }
}

void face(float rl, float ul, float vl, float pl, float rr, float ur, float vr, float pr, float *f0, float *f1,
          float *f2, float *f3)
{
  float sl;
  float sm;
  float sr;
  float r;
  float u;
  float v;
  float p;
  if (gap(rl, ul, pl, rr, ur, pr)) {
    speeds(rl, ul, pl, rr, ur, pr, &sl, &sm, &sr);
    choose(rl, ul, vl, pl, rr, ur, vr, pr, sl, sm, sr, f0, f1, f2, f3);
  } else {
    open_gap(rl, ul, vl, pl, rr, ur, vr, pr, &r, &u, &v, &p);
    euler(r, u, v, p, f0, f1, f2, f3);
  }
}
