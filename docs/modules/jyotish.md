# Jyotish: Dashas and Sade Sati

**Tradition of record:** Vimshottari Dasha as given in the *Brihat Parashara Hora Shastra*,
and the traditional Saturn transit doctrine of Sade Sati.

**Engine:** `modules/jyotish/`. Planet positions come from the Swiss Ephemeris sources and
data files in AstroFAIT (`zabhahs/astrofait`, Astrolog 7.80).

## Inputs

Birth date, local clock time, IANA time zone of the birth place, latitude and longitude.

## Chart

- Sidereal zodiac, **Lahiri** ayanamsa.
- Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu and Ketu. The mean node is used for
  the dashas. The true node is also reported.
- Lagna (ascendant), with whole-sign houses.
- Each point is reported with its sign, degree, nakshatra and pada.

The 27 nakshatras each span 13°20'. Each has four padas of 3°20'.

## Vimshottari Dasha

A 120-year cycle of nine lords in fixed order:

| Lord | Years |
|---|---|
| Ketu | 7 |
| Venus | 20 |
| Sun | 6 |
| Moon | 10 |
| Mars | 7 |
| Rahu | 18 |
| Jupiter | 16 |
| Saturn | 19 |
| Mercury | 17 |

Nakshatra lords repeat this order three times, starting with Ashwini (Ketu), Bharani (Venus),
Krittika (Sun) and so on.

1. **Starting Mahadasha:** the lord of the Moon's birth nakshatra.
2. **Balance at birth:** the part of that Mahadasha still to run equals the part of the
   nakshatra the Moon has not yet crossed.
3. **Mahadashas** then follow in the fixed order.
4. **Antardasha:** each Mahadasha is divided into nine sub-periods, starting with its own
   lord. Length = Mahadasha years × Antardasha lord's years ÷ 120.
5. **Pratyantardasha:** each Antardasha is divided the same way, starting with the
   Antardasha lord. Length = Antardasha length × Pratyantardasha lord's years ÷ 120.

The engine uses a 365.25-day year. Engines that use a 360-day year or the true node give
dates that differ by days to weeks.

## Sade Sati

Saturn's transit through three sidereal signs counted from the natal Moon sign:

| Phase | Saturn in | Length |
|---|---|---|
| Rising | 12th sign from the Moon | about 2.5 years |
| Peak | the Moon's own sign | about 2.5 years |
| Setting | 2nd sign from the Moon | about 2.5 years |

The engine scans Saturn's sidereal position day by day from birth for 90 years, or to five
years past the chosen date if that is later, and reports
each stay, including the short returns caused by retrograde motion. Stays less than 400 days
apart are joined into one cycle.

It also reports **Dhaiya** (Small Panoti): Saturn in the 4th and the 8th sign from the Moon.

## Output

- Planet table and lagna.
- All nine Mahadashas with dates. The 120-year cycle repeats; if the chosen date lies past
  the first cycle, the list continues into the next one up to the running Mahadasha.
- The Antardashas of the running Mahadasha and the Pratyantardashas of the running
  Antardasha.
- The running Mahadasha–Antardasha–Pratyantardasha for a chosen date.
- Sade Sati cycles, each phase with dates, and the Saturn status on the chosen date.

## Running it

```
cd modules/jyotish
./build.sh /path/to/astrofait
python3 jyotish.py --ephe /path/to/astrofait --name A --local "1990-01-01 12:00" \
    --tz America/Los_Angeles --lat 47.6 --lon -122.3 --out a.json
```

## Profile dimensions

The engine writes these under the `profile` key of its JSON output, taken from the other keys:

| Dimension | JSON source |
|---|---|
| `jyotish.lagna` | `lagna` |
| `jyotish.moon_sign` | `moon_sign` |
| `jyotish.janma_nakshatra` | `janma_nakshatra` |
| `jyotish.positions.<point>` | `positions.<point>` (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, RahuMean, RahuTrue, KetuMean, Asc) |
| `jyotish.mahadasha` | `current.mahadasha` |
| `jyotish.antardasha` | `current.antardasha` |
| `jyotish.pratyantardasha` | `current.pratyantardasha` |
| `jyotish.sade_sati_phase` | `saturn_status_now` when it is `rising (12th)`, `peak (1st)` or `setting (2nd)`, otherwise `none` |
| `jyotish.dhaiya` | `saturn_status_now` when it is `dhaiya (4th)` or `dhaiya (8th)`, otherwise `none` |
