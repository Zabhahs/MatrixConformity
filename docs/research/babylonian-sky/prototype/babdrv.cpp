// Babylonian-frame positions as JSON, for the sphere generator (babsphere.py).
// usage: babdrv EPHEPATH SIDMODE JD_UT JD_LO JD_HI [LAT LON]
//   JD_UT: the reading moment (noon of the civil day when the time is unknown)
//   JD_LO..JD_HI: the window the birth can lie in (equal to JD_UT when the time is known)
//   LAT LON (east +): only when the place is known; adds RAMC, Asc, MC
#include <stdio.h>
#include <stdlib.h>
#include "swephexp.h"
static char serr[256];
static const int ids[] = {SE_SUN, SE_MOON, SE_MERCURY, SE_VENUS, SE_MARS, SE_JUPITER, SE_SATURN};
static const char *nm[] = {"Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"};
static const char *NS[] = {"etPsc","beAri","alAri","etTau","alTau","beTau","zeTau","etGem","muGem","gaGem","alGem","beGem",
  "etCnc","thCnc","gaCnc","deCnc","epLeo","alLeo","rhLeo","thLeo","beVir","gaVir","alVir","al-2Lib","beLib","deSco","be-1Sco",
  "alSco","thOph","beCap","gaCap","deCap"};
int main(int argc, char **argv) {
  if (argc != 6 && argc != 8) { fprintf(stderr, "usage: babdrv EPHEPATH SIDMODE JD_UT JD_LO JD_HI [LAT LON]\n"); return 2; }
  swe_set_ephe_path(argv[1]); int mode = atoi(argv[2]); swe_set_sid_mode(mode, 0, 0);
  double jd = atof(argv[3]), j0 = atof(argv[4]), j1 = atof(argv[5]);
  int fl = SEFLG_SWIEPH | SEFLG_SIDEREAL | SEFLG_SPEED; double x[6], aya, attr[20];
  swe_get_ayanamsa_ex_ut(jd, SEFLG_SWIEPH, &aya, serr);
  swe_calc_ut(jd, SE_ECL_NUT, 0, x, serr); double eps = x[0];
  printf("{\"sid_mode\":%d,\"sid_name\":\"%s\",\"jd_ut\":%.6f,\"window\":[%.6f,%.6f],\"ayanamsa\":%.6f,\"obliquity\":%.6f,\n", mode, swe_get_ayanamsa_name(mode), jd, j0, j1, aya, eps);
  printf("\"bodies\":{");
  for (int i = 0; i < 7; i++) {
    int r = swe_calc_ut(jd, ids[i], fl, x, serr); if (r < 0) { fprintf(stderr, "ERR %s\n", serr); return 1; }
    double lo[6], hi[6]; swe_calc_ut(j0, ids[i], fl, lo, serr); swe_calc_ut(j1, ids[i], fl, hi, serr);
    printf("%s\"%s\":{\"lon\":%.5f,\"lat\":%.5f,\"speed\":%.5f,\"lon_lo\":%.5f,\"lon_hi\":%.5f,\"swieph\":%s}", i ? "," : "", nm[i], x[0], x[1], x[3], lo[0], hi[0], (r & SEFLG_SWIEPH) ? "true" : "false");
  }
  swe_pheno_ut(jd, SE_MOON, SEFLG_SWIEPH, attr, serr);
  printf("},\n\"moon_illum\":%.4f,\n\"stars\":[", attr[1]);
  int first = 1;
  for (int i = 0; i < 32; i++) {
    char s[64]; snprintf(s, sizeof s, ",%s", NS[i]); double mag = 0;
    if (swe_fixstar2_ut(s, jd, SEFLG_SWIEPH | SEFLG_SIDEREAL, x, serr) < 0) { printf("%s{\"id\":\"%s\",\"missing\":true}", first ? "" : ",", NS[i]); first = 0; continue; }
    swe_fixstar2_mag(s, &mag, serr);
    printf("%s{\"id\":\"%s\",\"name\":\"%s\",\"lon\":%.5f,\"lat\":%.5f,\"mag\":%.2f}", first ? "" : ",", NS[i], s, x[0], x[1], mag); first = 0;
  }
  printf("]");
  if (argc == 8) {
    double lat = atof(argv[6]), lon = atof(argv[7]), cusps[13], ascmc[10];
    swe_houses_ex(jd, SEFLG_SIDEREAL, lat, lon, 'W', cusps, ascmc);
    printf(",\n\"place\":{\"lat\":%.4f,\"lon\":%.4f,\"asc\":%.5f,\"mc\":%.5f,\"ramc\":%.5f}", lat, lon, ascmc[0], ascmc[1], ascmc[2]);
  }
  printf("}\n");
  return 0;
}
