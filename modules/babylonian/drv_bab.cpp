// Babylonian sky driver: the Swiss Ephemeris sources kept in AstroFAIT (modules/astrofait), built
// by build.sh. Every command prints one JSON object on stdout. See docs/modules/babylonian.md.
//
// usage: drv_bab EPHEPATH COMMAND ARGS... [moshier]
//   pos    JDUT SIDMODE [LAT LON]  the 7 bodies (sidereal lon, lat, speeds), obliquity, ayanamsa,
//                                  Moon phase; with LAT LON also the RAMC
//   window JD0 JD1 SIDMODE         the 7 bodies' sidereal longitudes at both ends of a window
//   stars  JDUT SIDMODE            the 32 Normal Stars (sidereal lon, lat, magnitude)
//   rise   JD0 JD1 LAT LON         Sun and Moon rise and set times in [JD0, JD1]
//   months JD0 JD1 LAT LON         lunations in [JD0, JD1]: conjunction, first crescent evening,
//                                  na morning, last crescent (KUR) morning, full moon
//   seas   JD0 JD1 LAT LON         solstices and equinoxes in [JD0, JD1], with sunset at LAT LON
//   ecl    JD0 JD1 [LAT LON]       lunar and solar eclipses in [JD0, JD1]: type, magnitude,
//                                  visibility and Jupiter's presence at Babylon, visibility at LAT LON
//   hel    JD LAT LON              first and last visibility of the five planets (swe_heliacal_ut)
//                                  within 40 days of the day of JD, and whether each is visible in
//                                  the night before or after that day
// JD arguments are Julian days (UT); LAT north positive, LON east positive. A trailing "moshier"
// computes with the Moshier ephemeris (no files; used for ancient dates); otherwise the .se1 files
// in EPHEPATH are used and each command reports "eph":"swiss" only if they were.
//
// The star file: the driver searches its own directory before EPHEPATH, where build.sh puts
// sefstars.txt from AstroFAIT with the theta Cancri record of data/stars_bab.txt appended.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <limits.h>
#include <unistd.h>
#include "swephexp.h"

static const double BAB_LAT = 32.54, BAB_LON = 44.42;  // Babylon
static const int BID[] = {SE_MOON, SE_SUN, SE_JUPITER, SE_VENUS, SE_MERCURY, SE_SATURN, SE_MARS};
static const char *BNM[] = {"Moon", "Sun", "Jupiter", "Venus", "Mercury", "Saturn", "Mars"};
// The Normal Stars, Sachs-Hunger Diaries I 17-19 order (docs/research/babylonian-sky/horoscopes.md 5.1)
static const char *NS[] = {"etPsc","beAri","alAri","etTau","alTau","beTau","zeTau","etGem","muGem","gaGem",
  "alGem","beGem","etCnc","thCnc","gaCnc","deCnc","epLeo","alLeo","rhLeo","thLeo","beVir","gaVir","alVir",
  "al-2Lib","beLib","deSco","be-1Sco","alSco","thOph","beCap","gaCap","deCap"};
// Heliacal events: swe_heliacal_ut (Swiss Ephemeris swehel, modules/astrofait/swehel.cpp), Schaefer's
// visibility-limit model as implemented by Reijs and Koch, naked eye, with the upstream defaults for the
// atmosphere (pressure 1013.25 hPa at eye height 0 m, 15 C, relative humidity 40%, extinction from these)
// and the observer (age 36, Snellen ratio 1). Event types per planet: Mercury and Venus have a morning
// apparition (morning first .. morning last) and an evening one (evening first .. evening last); the
// outer planets one apparition, morning first .. evening last.
static const int PID[] = {SE_JUPITER, SE_VENUS, SE_MERCURY, SE_SATURN, SE_MARS};
static const char *PNM[] = {"Jupiter", "Venus", "Mercury", "Saturn", "Mars"};
static const int HTY[4] = {SE_MORNING_FIRST, SE_MORNING_LAST, SE_EVENING_FIRST, SE_EVENING_LAST};
static const char *HNM[4] = {"morning_first", "morning_last", "evening_first", "evening_last"};
static int32 EPH = SEFLG_SWIEPH;
static char serr[AS_MAXCH];

static int usage(void) {
  fprintf(stderr, "usage: drv_bab EPHEPATH pos JDUT SIDMODE [LAT LON] | window JD0 JD1 SIDMODE | stars JDUT SIDMODE |\n"
                  "       rise JD0 JD1 LAT LON | months JD0 JD1 LAT LON | seas JD0 JD1 LAT LON | ecl JD0 JD1 [LAT LON] |\n"
                  "       hel JD LAT LON   [moshier]\n");
  return 2;
}
static int num(const char *s, double *v) { char *e; *v = strtod(s, &e); return e != s && *e == 0; }
static void fail(const char *what) { fprintf(stderr, "ERR %s: %s\n", what, serr); exit(1); }
static const char *eph(int32 ret) { return (ret & SEFLG_MOSEPH) ? "moshier" : (ret & SEFLG_SWIEPH) ? "swiss" : "other"; }
static double norm(double a) { a = fmod(a, 360); return a < 0 ? a + 360 : a; }
static double sdiff(double a, double b) { double d = norm(a - b); return d > 180 ? d - 360 : d; }

// tropical apparent geocentric longitude
static double tlon(double jd, int ipl) {
  double x[6]; if (swe_calc_ut(jd, ipl, EPH, x, serr) < 0) fail("calc"); return x[0];
}
// true (airless) altitude of a body's centre at geopos
static double alt(double jd, int ipl, double *geo) {
  double x[6], az[3];
  if (swe_calc_ut(jd, ipl, EPH | SEFLG_EQUATORIAL, x, serr) < 0) fail("calc");
  swe_azalt(jd, SE_EQU2HOR, geo, 1013.25, 10, x, az);
  return az[1];
}
// next rise (SE_CALC_RISE) or set (SE_CALC_SET) after jd; -1 when there is none (polar day or night)
static double rs(double jd, int ipl, int what, double *geo) {
  double t = 0; int r = swe_rise_trans(jd, ipl, NULL, EPH, what, geo, 1013.25, 10, &t, serr);
  if (r == ERR) fail("rise_trans");
  return r == -2 ? -1 : t;
}
// local mean-time civil date (as the JD of its 0h UT, shifted) of an instant at longitude lon
static double lmt0(double jd, double lon) { return floor(jd + 0.5 + lon / 360) - 0.5 - lon / 360; }

// Yallop (1997) q at the best time between sunset and moonset (evening) or moonrise and sunrise (morning)
static double yallop(double tb, double *geo) {
  double xs[6], xm[6], am = alt(tb, SE_MOON, geo), as = alt(tb, SE_SUN, geo);
  swe_set_topo(geo[0], geo[1], geo[2]);
  if (swe_calc_ut(tb, SE_SUN, EPH | SEFLG_TOPOCTR | SEFLG_EQUATORIAL, xs, serr) < 0) fail("calc");
  if (swe_calc_ut(tb, SE_MOON, EPH | SEFLG_TOPOCTR | SEFLG_EQUATORIAL, xm, serr) < 0) fail("calc");
  double d2r = M_PI / 180, c = sin(xs[1] * d2r) * sin(xm[1] * d2r) + cos(xs[1] * d2r) * cos(xm[1] * d2r) * cos((xs[0] - xm[0]) * d2r);
  double arcl = acos(c > 1 ? 1 : c < -1 ? -1 : c);
  double sd = asin(1737.4 / (xm[2] * 149597870.7)) / d2r * 60;  // topocentric semi-diameter, arcmin
  double w = sd * (1 - cos(arcl)), arcv = am - as;
  return (arcv - (11.8371 - 6.3226 * w + 0.7319 * w * w - 0.1018 * w * w * w)) / 10;
}
static const double QMIN = -0.014;  // Yallop class B or better: visible to the naked eye in perfect conditions

// conjunction (target 0) or opposition (180) of Moon and Sun near jd: secant refinement
static double syzygy(double jd, double target) {
  for (int i = 0; i < 30; i++) {
    double d = sdiff(tlon(jd, SE_MOON) - tlon(jd, SE_SUN), target);
    if (fabs(d) < 1e-7) break;
    jd -= d / 12.19;
  }
  return jd;
}

static void cmd_pos(double jd, int mode, int place, double lat, double lon) {
  double x[6], aya, attr[20]; int32 ret = 0;
  swe_set_sid_mode(mode, 0, 0);
  swe_get_ayanamsa_ex_ut(jd, EPH, &aya, serr);
  if (swe_calc_ut(jd, SE_ECL_NUT, 0, x, serr) < 0) fail("obliquity");
  printf("{\"jd\":%.6f,\"sid_mode\":%d,\"sid_name\":\"%s\",\"ayanamsa\":%.6f,\"obliquity\":%.6f,\"bodies\":{",
         jd, mode, swe_get_ayanamsa_name(mode), aya, x[0]);
  for (int i = 0; i < 7; i++) {
    int32 r = swe_calc_ut(jd, BID[i], EPH | SEFLG_SIDEREAL | SEFLG_SPEED, x, serr);
    if (r < 0) fail("calc");
    if (i == 0) ret = r;
    printf("%s\"%s\":{\"lon\":%.6f,\"lat\":%.6f,\"speed\":%.6f,\"lat_speed\":%.6f}", i ? "," : "", BNM[i], x[0], x[1], x[3], x[4]);
  }
  if (swe_pheno_ut(jd, SE_MOON, EPH, attr, serr) < 0) fail("pheno");
  printf("},\"moon_illuminated\":%.4f,\"moon_elongation\":%.4f", attr[1], attr[2]);
  if (place) {
    double cusps[13], ascmc[10];
    if (swe_houses_ex(jd, 0, lat, lon, 'W', cusps, ascmc) < 0) { strcpy(serr, "houses"); fail("houses"); }
    printf(",\"ramc\":%.6f", ascmc[2]);
  }
  printf(",\"eph\":\"%s\"}\n", eph(ret));
}

static void cmd_window(double j0, double j1, int mode) {
  double x[6]; int32 r = 0;
  swe_set_sid_mode(mode, 0, 0);
  printf("{\"jd0\":%.6f,\"jd1\":%.6f,\"bodies\":{", j0, j1);
  for (int i = 0; i < 7; i++) {
    double a, b;
    if ((r = swe_calc_ut(j0, BID[i], EPH | SEFLG_SIDEREAL, x, serr)) < 0) fail("calc"); a = x[0];
    if (swe_calc_ut(j1, BID[i], EPH | SEFLG_SIDEREAL, x, serr) < 0) fail("calc"); b = x[0];
    printf("%s\"%s\":[%.6f,%.6f]", i ? "," : "", BNM[i], a, b);
  }
  printf("},\"eph\":\"%s\"}\n", eph(r));
}

static void cmd_stars(double jd, int mode) {
  double x[6], mag; swe_set_sid_mode(mode, 0, 0);
  printf("{\"jd\":%.6f,\"stars\":[", jd);
  for (int i = 0; i < 32; i++) {
    char s[64]; snprintf(s, sizeof s, ",%s", NS[i]);
    printf("%s", i ? "," : "");
    if (swe_fixstar2_ut(s, jd, EPH | SEFLG_SIDEREAL, x, serr) < 0 || swe_fixstar2_mag(s, &mag, serr) < 0) {
      printf("{\"id\":\"%s\",\"missing\":true}", NS[i]); continue;
    }
    printf("{\"id\":\"%s\",\"lon\":%.5f,\"lat\":%.5f,\"mag\":%.2f}", NS[i], x[0], x[1], mag);
  }
  printf("]}\n");
}

static void cmd_rise(double j0, double j1, double *geo) {
  const int ids[] = {SE_SUN, SE_MOON}; const char *nm[] = {"Sun", "Moon"};
  printf("{\"lat\":%.4f,\"lon\":%.4f,\"events\":[", geo[1], geo[0]); int first = 1;
  for (int i = 0; i < 2; i++)
    for (int w = SE_CALC_RISE; w <= SE_CALC_SET; w++)
      for (double t = j0; ; ) {
        double e = rs(t, ids[i], w, geo);
        if (e < 0 || e > j1) break;
        printf("%s{\"body\":\"%s\",\"event\":\"%s\",\"jd\":%.6f}", first ? "" : ",", nm[i], w == SE_CALC_RISE ? "rise" : "set", e);
        first = 0; t = e + 0.01;
      }
  printf("]}\n");
}

// first evening (after the conjunction c) on which the crescent is visible: sunset, moonset, q
static int first_crescent(double c, double *geo, double *ts, double *tm, double *q) {
  for (int k = 0; k < 5; k++) {
    double d0 = lmt0(c, geo[0]) + k, s = rs(d0, SE_SUN, SE_CALC_SET, geo);
    if (s < 0 || s < c) continue;
    double m = rs(s, SE_MOON, SE_CALC_SET, geo);
    if (m < 0 || m - s > 0.5) continue;
    double qq = yallop(s + 4.0 / 9 * (m - s), geo);
    if (qq > QMIN) { *ts = s; *tm = m; *q = qq; return 1; }
  }
  return 0;
}
// last morning (before the conjunction c) on which the waning crescent is visible: sunrise, moonrise, q
static int last_crescent(double c, double *geo, double *tr, double *tm, double *q) {
  for (int k = 0; k < 5; k++) {
    double d0 = lmt0(c, geo[0]) - k, r = rs(d0, SE_SUN, SE_CALC_RISE, geo);
    if (r < 0 || r > c) continue;
    double m = rs(r - 0.5, SE_MOON, SE_CALC_RISE, geo);
    if (m < 0 || m >= r) continue;
    double qq = yallop(r - 4.0 / 9 * (r - m), geo);
    if (qq > QMIN) { *tr = r; *tm = m; *q = qq; return 1; }
  }
  return 0;
}
// na: the first morning around the full moon f on which the Moon sets after sunrise
static int na_morning(double f, double *geo, double *tr, double *tm) {
  for (int k = -3; k <= 3; k++) {
    double d0 = lmt0(f, geo[0]) + k, r = rs(d0, SE_SUN, SE_CALC_RISE, geo);
    if (r < 0) continue;
    double ms = rs(r, SE_MOON, SE_CALC_SET, geo), mr = rs(r, SE_MOON, SE_CALC_RISE, geo);
    if (ms > 0 && (mr < 0 || ms < mr)) { *tr = r; *tm = ms; return 1; }
  }
  return 0;
}

static void cmd_months(double j0, double j1, double *geo) {
  // conjunctions from 35 days before j0 to 35 days after j1, by daily elongation steps
  double c[64]; int n = 0;
  double prev = norm(tlon(j0 - 35, SE_MOON) - tlon(j0 - 35, SE_SUN));
  for (double t = j0 - 34; t <= j1 + 35 && n < 64; t += 1) {
    double e = norm(tlon(t, SE_MOON) - tlon(t, SE_SUN));
    if (e < prev) c[n++] = syzygy(t - 0.5, 0);
    prev = e;
  }
  printf("{\"lat\":%.4f,\"lon\":%.4f,\"criterion\":\"Yallop q > %.3f\",\"lunations\":[", geo[1], geo[0], QMIN);
  for (int i = 0; i < n; i++) {
    double ts, tm, q, tr, f = syzygy(c[i] + 14.77, 180);
    printf("%s{\"conj\":%.6f,\"full\":%.6f", i ? "," : "", c[i], f);
    if (first_crescent(c[i], geo, &ts, &tm, &q)) printf(",\"first\":{\"sunset\":%.6f,\"moonset\":%.6f,\"q\":%.3f}", ts, tm, q);
    else printf(",\"first\":null");
    if (na_morning(f, geo, &tr, &tm)) printf(",\"na\":{\"sunrise\":%.6f,\"moonset\":%.6f}", tr, tm);
    else printf(",\"na\":null");
    if (last_crescent(c[i], geo, &tr, &tm, &q)) printf(",\"last_before\":{\"sunrise\":%.6f,\"moonrise\":%.6f,\"q\":%.3f}", tr, tm, q);
    else printf(",\"last_before\":null");
    printf("}");
  }
  printf("]}\n");
}

// sunset at geo on the local mean-time date of jd
static double sunset_of_day(double jd, double *geo) { return rs(lmt0(jd, geo[0]), SE_SUN, SE_CALC_SET, geo); }

static void cmd_seas(double j0, double j1, double *geo) {
  const char *nm[] = {"vernal_equinox", "summer_solstice", "autumnal_equinox", "winter_solstice"};
  printf("{\"events\":["); int first = 1;
  for (int k = 0; k < 4; k++)
    for (double t = j0; ; ) {
      double e = swe_solcross_ut(90.0 * k, t, EPH, serr);
      if (e < t) fail("solcross");
      if (e > j1) break;
      printf("%s{\"kind\":\"%s\",\"jd\":%.6f,\"sunset\":%.6f}", first ? "" : ",", nm[k], e, sunset_of_day(e, geo));
      first = 0; t = e + 300;
    }
  printf("]}\n");
}

// Jupiter above the horizon at Babylon while the eclipsed body is above it, between t0 and t1
static void presence(double t0, double t1, int body, double *bab, int *vis, int *jup) {
  *vis = *jup = 0;
  for (int i = 0; i <= 48; i++) {
    double t = t0 + (t1 - t0) * i / 48.0;
    if (alt(t, body, bab) > 0) { *vis = 1; if (alt(t, SE_JUPITER, bab) > 0) *jup = 1; }
  }
}

static void cmd_ecl(double j0, double j1, int place, double *geo) {
  double bab[3] = {BAB_LON, BAB_LAT, 0}, tret[10], attr[20], tl[10], al[20];
  printf("{\"eclipses\":["); int first = 1;
  for (double t = j0; ; ) {  // lunar
    int32 ty = swe_lun_eclipse_when(t, EPH, 0, tret, 0, serr);
    if (ty == ERR) fail("lun_eclipse_when");
    if (tret[0] > j1) break;
    swe_lun_eclipse_how(tret[0], EPH, bab, attr, serr);
    const char *kind = (ty & SE_ECL_TOTAL) ? "total" : (ty & SE_ECL_PARTIAL) ? "partial" : "penumbral";
    // contacts: umbral phase if there is one, else penumbral
    double c0 = (ty & SE_ECL_PENUMBRAL) ? tret[6] : tret[2], c1 = (ty & SE_ECL_PENUMBRAL) ? tret[7] : tret[3];
    int vis, jup; presence(c0, c1, SE_MOON, bab, &vis, &jup);
    printf("%s{\"kind\":\"lunar\",\"type\":\"%s\",\"jd\":%.6f,\"magnitude\":%.4f,\"penumbral_magnitude\":%.4f,"
           "\"begin\":%.6f,\"end\":%.6f,\"visible_babylon\":%s,\"jupiter_present\":%s,\"sunset_babylon\":%.6f",
           first ? "" : ",", kind, tret[0], attr[0], attr[1], c0, c1, vis ? "true" : "false", jup ? "true" : "false", sunset_of_day(tret[0], bab));
    if (place) {
      int32 r = swe_lun_eclipse_when_loc(tret[0] - 1, EPH, geo, tl, al, 0, serr);
      printf(",\"visible_at_place\":%s", (r != ERR && fabs(tl[0] - tret[0]) < 0.5) ? "true" : "false");
    }
    printf("}"); first = 0; t = tret[0] + 10;
  }
  for (double t = j0; ; ) {  // solar
    int32 ty = swe_sol_eclipse_when_glob(t, EPH, 0, tret, 0, serr);
    if (ty == ERR) fail("sol_eclipse_when_glob");
    if (tret[0] > j1) break;
    double gp[10]; swe_sol_eclipse_where(tret[0], EPH, gp, attr, serr);
    const char *kind = (ty & SE_ECL_TOTAL) ? "total" : (ty & SE_ECL_ANNULAR_TOTAL) ? "hybrid" : (ty & SE_ECL_ANNULAR) ? "annular" : "partial";
    // at Babylon: the local eclipse, if it is the same one
    int32 rb = swe_sol_eclipse_when_loc(tret[0] - 1, EPH, bab, tl, al, 0, serr);
    int vis = 0, jup = 0;
    if (rb != ERR && fabs(tl[0] - tret[0]) < 0.5) presence(tl[1], tl[4], SE_SUN, bab, &vis, &jup);
    printf("%s{\"kind\":\"solar\",\"type\":\"%s\",\"jd\":%.6f,\"magnitude\":%.4f,\"begin\":%.6f,\"end\":%.6f,"
           "\"visible_babylon\":%s,\"jupiter_present\":%s,\"sunset_babylon\":%.6f",
           first ? "" : ",", kind, tret[0], attr[0], tret[2], tret[3], vis ? "true" : "false", jup ? "true" : "false", sunset_of_day(tret[0], bab));
    if (place) {
      int32 r = swe_sol_eclipse_when_loc(tret[0] - 1, EPH, geo, tl, al, 0, serr);
      printf(",\"visible_at_place\":%s", (r != ERR && fabs(tl[0] - tret[0]) < 0.5 && (r & SE_ECL_VISIBLE)) ? "true" : "false");
    }
    printf("}"); first = 0; t = tret[0] + 10;
  }
  printf("]}\n");
}

// events of one type of one planet from t0 on, up to and including the first one after t1;
// returns the count (an event type the planet does not show within 5 synodic periods gives none)
static int hel_events(int p, int type, double t0, double t1, double *geo, double *out, int max) {
  int n = 0;
  for (double t = t0; n < max; ) {
    double datm[4] = {0, 0, 0, 0}, dobs[6] = {0, 0, 0, 0, 0, 0}, dret[50], g[3] = {geo[0], geo[1], geo[2]};
    char name[AS_MAXCH]; strcpy(name, PNM[p]);
    if (swe_heliacal_ut(t, g, datm, dobs, name, HTY[type], EPH, dret, serr) != OK) break;
    out[n++] = dret[0];
    if (dret[0] > t1) break;
    t = dret[0] + 1;
  }
  return n;
}
// visible at some moment of [a, b): within an apparition (first .. last) of either stream
static int visible_between(double a, double b, double ev[4][16], int *nev, int inner) {
  const int streams[2][2] = {{0, inner ? 1 : 3}, {2, 3}};  // {first, last} types
  for (int s = 0; s < (inner ? 2 : 1); s++) {
    double next = 1e99; int last = 0;
    for (int k = 0; k < 2; k++) {
      int ty = streams[s][k];
      for (int i = 0; i < nev[ty]; i++)
        if (ev[ty][i] >= a && ev[ty][i] < next) { next = ev[ty][i]; last = k; }
    }
    if (next < 1e99 && (last || next < b)) return 1;
  }
  return 0;
}

static void cmd_hel(double jd, double *geo) {
  // events from 40 days before to 41 days after the day of jd (0h local mean time); the night before
  // that day runs from local noon to local noon, [day0 - 0.5, day0 + 0.5), the night after follows it
  double day0 = lmt0(jd, geo[0]), t0 = day0 - 40, t1 = day0 + 41;
  printf("{\"lat\":%.4f,\"lon\":%.4f,\"method\":\"swe_heliacal_ut\",\"planets\":{", geo[1], geo[0]);
  for (int p = 0; p < 5; p++) {
    int inner = PID[p] == SE_VENUS || PID[p] == SE_MERCURY, nev[4] = {0, 0, 0, 0};
    double ev[4][16];
    for (int ty = 0; ty < 4; ty++)
      if (inner || ty == 0 || ty == 3) nev[ty] = hel_events(p, ty, t0, t1, geo, ev[ty], 16);
    // the events in [t0, t1), in time order
    int idx[64], ityp[64], n = 0;
    for (int ty = 0; ty < 4; ty++)
      for (int i = 0; i < nev[ty]; i++)
        if (ev[ty][i] >= t0 && ev[ty][i] < t1) { idx[n] = i; ityp[n] = ty; n++; }
    for (int i = 1; i < n; i++)
      for (int j = i; j > 0 && ev[ityp[j]][idx[j]] < ev[ityp[j - 1]][idx[j - 1]]; j--) {
        int a = idx[j]; idx[j] = idx[j - 1]; idx[j - 1] = a; a = ityp[j]; ityp[j] = ityp[j - 1]; ityp[j - 1] = a;
      }
    printf("%s\"%s\":{\"events\":[", p ? "," : "", PNM[p]);
    for (int i = 0; i < n; i++) printf("%s{\"event\":\"%s\",\"jd\":%.6f}", i ? "," : "", HNM[ityp[i]], ev[ityp[i]][idx[i]]);
    printf("],\"visible_night_before\":%s,\"visible_night_after\":%s}",
           visible_between(day0 - 0.5, day0 + 0.5, ev, nev, inner) ? "true" : "false",
           visible_between(day0 + 0.5, day0 + 1.5, ev, nev, inner) ? "true" : "false");
  }
  printf("}}\n");
}

int main(int argc, char **argv) {
  if (argc < 4) return usage();
  if (!strcmp(argv[argc - 1], "moshier")) { EPH = SEFLG_MOSEPH; argc--; }
  // the driver's own directory first (sefstars.txt with theta Cancri), then EPHEPATH
  char path[AS_MAXCH], self[PATH_MAX]; ssize_t n = readlink("/proc/self/exe", self, sizeof self - 1);
  if (n > 0) { self[n] = 0; char *sl = strrchr(self, '/'); if (sl) *sl = 0; snprintf(path, sizeof path, "%s:%s", self, argv[1]); }
  else snprintf(path, sizeof path, "%s", argv[1]);
  swe_set_ephe_path(path);
  const char *c = argv[2]; double a[6] = {0}; int na = argc - 3;
  if (na > 6) return usage();
  for (int i = 0; i < na; i++) if (!num(argv[3 + i], &a[i])) { fprintf(stderr, "ERR non-numeric argument %s\n", argv[3 + i]); return usage(); }
  double geo[3] = {a[3], a[2], 0};  // lon, lat, height
  if (!strcmp(c, "pos") && (na == 2 || na == 4)) cmd_pos(a[0], (int)a[1], na == 4, a[2], a[3]);
  else if (!strcmp(c, "window") && na == 3) cmd_window(a[0], a[1], (int)a[2]);
  else if (!strcmp(c, "stars") && na == 2) cmd_stars(a[0], (int)a[1]);
  else if (!strcmp(c, "rise") && na == 4) cmd_rise(a[0], a[1], geo);
  else if (!strcmp(c, "months") && na == 4) cmd_months(a[0], a[1], geo);
  else if (!strcmp(c, "seas") && na == 4) cmd_seas(a[0], a[1], geo);
  else if (!strcmp(c, "ecl") && (na == 2 || na == 4)) cmd_ecl(a[0], a[1], na == 4, geo);
  else if (!strcmp(c, "hel") && na == 3) { double g[3] = {a[2], a[1], 0}; cmd_hel(a[0], g); }
  else return usage();
  swe_close();
  return 0;
}
