// Sidereal (Lahiri) positions via the Swiss Ephemeris sources shipped in AstroFAIT.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "swephexp.h"
int main(int argc, char **argv) {
  // usage: drv EPHEPATH pos JDUT LAT LON | drv EPHEPATH sat JD0 JD1 STEP
  char err[256]; double x[6];
  swe_set_ephe_path(argv[1]);
  swe_set_sid_mode(SE_SIDM_LAHIRI, 0, 0);
  int fl = SEFLG_SWIEPH | SEFLG_SIDEREAL | SEFLG_SPEED;
  if (!strcmp(argv[2], "pos")) {
    double jd = atof(argv[3]), lat = atof(argv[4]), lon = atof(argv[5]);
    int ids[] = {SE_SUN, SE_MOON, SE_MARS, SE_MERCURY, SE_JUPITER, SE_VENUS, SE_SATURN, SE_MEAN_NODE, SE_TRUE_NODE};
    const char *nm[] = {"Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","RahuMean","RahuTrue"};
    for (int i = 0; i < 9; i++) {
      int r = swe_calc_ut(jd, ids[i], fl, x, err);
      if (r < 0) { fprintf(stderr, "ERR %s\n", err); return 1; }
      printf("%s %.6f %.6f %d\n", nm[i], x[0], x[3], r);
    }
    double cusps[13], ascmc[10];
    swe_houses_ex(jd, SEFLG_SIDEREAL, lat, lon, 'W', cusps, ascmc);
    printf("Asc %.6f 0 0\n", ascmc[0]);
    printf("Ayanamsa %.6f 0 0\n", swe_get_ayanamsa_ut(jd));
  } else {
    double j0 = atof(argv[3]), j1 = atof(argv[4]), st = atof(argv[5]);
    for (double jd = j0; jd <= j1; jd += st) {
      swe_calc_ut(jd, SE_SATURN, fl, x, err);
      printf("%.2f %.5f\n", jd, x[0]);
    }
  }
  return 0;
}
