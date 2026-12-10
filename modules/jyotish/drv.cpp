// Sidereal (Lahiri) positions via the Swiss Ephemeris sources shipped in AstroFAIT.
// pos prints one line per point: NAME LON LAT SPEED RETFLAG (sidereal ecliptic longitude and
// ecliptic latitude in degrees, longitude speed in degrees per day, swe_calc_ut return flag),
// then the angles as NAME VALUE 0 0 0: Asc and MC (sidereal longitudes), RAMC (right ascension
// of the MC, degrees), Obliquity (true obliquity of the ecliptic), Ayanamsa.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "swephexp.h"
static int usage(void) {
  fprintf(stderr, "usage: drv EPHEPATH pos JDUT LAT LON | drv EPHEPATH sat JD0 JD1 STEP\n");
  return 2;
}
static int num(const char *s, double *v) {
  char *end; *v = strtod(s, &end);
  return end != s && *end == 0;
}
int main(int argc, char **argv) {
  // usage: drv EPHEPATH pos JDUT LAT LON | drv EPHEPATH sat JD0 JD1 STEP
  char err[256]; double x[6], a3, a4, a5;
  if (argc != 6 || (strcmp(argv[2], "pos") && strcmp(argv[2], "sat"))) return usage();
  if (!num(argv[3], &a3) || !num(argv[4], &a4) || !num(argv[5], &a5)) {
    fprintf(stderr, "ERR non-numeric argument\n"); return usage();
  }
  swe_set_ephe_path(argv[1]);
  swe_set_sid_mode(SE_SIDM_LAHIRI, 0, 0);
  int fl = SEFLG_SWIEPH | SEFLG_SIDEREAL | SEFLG_SPEED;
  if (!strcmp(argv[2], "pos")) {
    double jd = a3, lat = a4, lon = a5;
    int ids[] = {SE_SUN, SE_MOON, SE_MARS, SE_MERCURY, SE_JUPITER, SE_VENUS, SE_SATURN, SE_MEAN_NODE, SE_TRUE_NODE};
    const char *nm[] = {"Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","RahuMean","RahuTrue"};
    for (int i = 0; i < 9; i++) {
      int r = swe_calc_ut(jd, ids[i], fl, x, err);
      if (r < 0) { fprintf(stderr, "ERR %s\n", err); return 1; }
      printf("%s %.6f %.6f %.6f %d\n", nm[i], x[0], x[1], x[3], r);
    }
    double cusps[13], ascmc[10];
    if (swe_houses_ex(jd, SEFLG_SIDEREAL, lat, lon, 'W', cusps, ascmc) < 0) { fprintf(stderr, "ERR houses failed\n"); return 1; }
    printf("Asc %.6f 0 0 0\n", ascmc[0]);
    printf("MC %.6f 0 0 0\n", ascmc[1]);
    printf("RAMC %.6f 0 0 0\n", ascmc[2]);
    if (swe_calc_ut(jd, SE_ECL_NUT, 0, x, err) < 0) { fprintf(stderr, "ERR %s\n", err); return 1; }
    printf("Obliquity %.6f 0 0 0\n", x[0]);
    printf("Ayanamsa %.6f 0 0 0\n", swe_get_ayanamsa_ut(jd));
  } else {
    double j0 = a3, j1 = a4, st = a5;
    if (!(st > 0)) { fprintf(stderr, "ERR STEP must be positive\n"); return usage(); }
    for (double jd = j0; jd <= j1; jd += st) {
      int r = swe_calc_ut(jd, SE_SATURN, fl, x, err);
      if (r < 0) { fprintf(stderr, "ERR %s\n", err); return 1; }
      if (!(r & SEFLG_SWIEPH)) { fprintf(stderr, "ERR not using Swiss ephemeris files at JD %.2f: %s\n", jd, err); return 1; }
      printf("%.2f %.5f\n", jd, x[0]);
    }
  }
  return 0;
}
