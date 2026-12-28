# Jyotish: Dashas and Sade Sati

**Tradition of record:** Vimshottari Dasha as given in the *Brihat Parashara Hora Shastra*,
and the traditional Saturn transit doctrine of Sade Sati.

**Engine:** `modules/jyotish/`. Planet positions come from the Swiss Ephemeris sources and
data files in AstroFAIT (Astrolog 7.80), kept as a system module at `modules/astrofait/` (originally `zabhahs/astrofait`).

## Inputs

Birth date, local clock time, IANA time zone of the birth place, latitude and longitude.

The Babylonian engine runs on every birth, with or without the time and place, and complements
this reading ([`babylonian.md`](babylonian.md), "Beside Jyotish"); where only one chart can be shown,
the one with the higher fidelity leads, which with full data is this one.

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
- The birth sky's frame and the ecliptic latitudes (below). They feed the skybox
  (`docs/visualizer/skybox.md`) and are engine JSON keys, not profile dimensions.

## The facts of one day

`modules/jyotish/daily.py` gives what the daily card shows (`docs/modules/server.md` §13). Dates and
positions only, no readings of transits.

- `periods_at` in that file: the Mahadasha, Antardasha and Pratyantardasha running on a date, with their
  dates, the days left and the next Pratyantardasha. It works from the stored period lists and needs no
  driver. It gives nothing for a date outside the Mahadashas.
- `grahas_at`: the nine grahas at a Julian day, with sidereal sign, nakshatra, pada and retrograde.
- `counts_from`: each graha's sign counted from the natal Moon sign and from the lagna.

## Frame and ecliptic latitudes

The driver also prints, for the birth instant, the MC (sidereal longitude), the RAMC (right
ascension of the MC), the true obliquity of the ecliptic and each point's ecliptic latitude.
`jyotish.py` turns them into horizon coordinates with the standard ecliptic → equatorial →
horizon conversion (no refraction).

`frame`:

| Key | Meaning |
|---|---|
| `ramc_deg` | right ascension of the MC (local sidereal time in degrees) |
| `mc_lon` | sidereal longitude of the MC |
| `obliquity_deg` | true obliquity of the ecliptic |
| `asc_azimuth_deg` | azimuth of the Asc, 0 = north, 90 = east |
| `mc_altitude_deg`, `mc_azimuth_deg` | where the MC stands; its azimuth is 180 (south) or 0 (north) |
| `nonagesimal_lon` | `Asc − 90`, the ecliptic's highest point |
| `ecliptic_tilt_deg` | altitude of the nonagesimal, counted from the horizon point 90° clockwise of the Asc over the zenith, 0–180; above 90 the ecliptic culminates on the far side of the zenith (north of it for an Asc near east) |

`ecliptic_lat`: ecliptic latitude in degrees of every point in `positions`. The Asc is 0;
KetuMean is the negative of RahuMean (both 0 for the mean node).

Checked against Astrolog 7.80's own listings for the example chart below: Asc azimuth 79.4°
(Astrolog: 10°37' north of east), MC 14°27' Dhanu at altitude 19.2° (19°12'), ecliptic tilt
19.5° (the chart-sphere wireframe), latitudes Moon +1°51', Venus +1°59', Mercury +0°44' to the
arcminute; and for a southern birth (Sydney, 1985-07-13 06:30), Asc azimuth 62.0°, MC altitude
44.1° to the north, tilt 132.3°.

## Running it

```
cd modules/jyotish
./build.sh /path/to/astrofait
python3 jyotish.py --ephe /path/to/astrofait --name A --local "1990-01-01 12:00" \
    --tz America/Los_Angeles --lat 47.6 --lon -122.3 --out a.json
```

The AstroFAIT source lives in this repo at `modules/astrofait/` (copied from `zabhahs/astrofait`
commit `b28a3ab`, now maintained and tuned here; see `modules/astrofait/MODULE.md`). `build.sh` and `--ephe`
default to it. `.devcontainer/post-create.sh` runs `build.sh` and checks a chart;
`.devcontainer/start.sh` points the server at it
(`MC_JYOTISH_DRV`, `MC_JYOTISH_EPHE`). See `docs/ALPHA-QA.md`.

`--local` is the birth date and time on the local clock, `"YYYY-MM-DD HH:MM"`. `--tz` is either an
IANA zone name (`America/Los_Angeles`) or the fixed UTC offset in force at the birth, written
`UTC±HH:MM` (`UTC+05:30`, `UTC-08:00`; `UTC-8`, `+05:30` and a `GMT` prefix are also read;
`parse_tz`). An offset is applied as given, with no tz database lookup: use it for a birth before
the zone's recorded history, or to settle a time the tz database cannot place. `--asof` (default
today) takes a date or an ISO date-time with an offset, which is compared in UTC.

`resolve_local(naive, tz)` turns the local clock time into UTC through the tz database and
returns `{"status", "candidates"}`, each candidate `{fold, utc, offset}`:

| status | When | Candidates | The command line |
|---|---|---|---|
| `ok` | the time occurred once | one | uses it |
| `ambiguous` | the clocks were moved back and the time occurred twice | two, earlier (fold 0) first | refuses, naming both UTC offsets; give `--tz` as the offset that was in force |
| `nonexistent` | the clocks were moved forward over it | the readings under the offset before (fold 0) and after (fold 1) the change, and `shifted_local`, the wall time it is usually taken to mean | refuses, naming `shifted_local`; check the birth time or give `--tz` as the offset |

The exam runner (`server/examrunner/birthtime.py`) uses the same reading to store
`subject.birth.utc`, `utc_offset`, `offset_source` (`tzdb`, `tzdb_fold`, `manual`) and
`time_check` (`ok`, `ambiguous`, `nonexistent`, `manual`), and passes the engine the offset the
subject chose when the time is ambiguous.

Without an AstroFAIT build, `--drv stub/drv_stub.py` replays driver output recorded from a real
build for the three charts in `stub/fixtures.json` (Saturn interpolated from 10-day samples, so
transit dates can differ from a real run by a few days). The tests use it:

```
cd modules
python -m unittest discover -s jyotish/tests -t . -v
```

With `ASTROFAIT=/path/to/astrofait` set and `build.sh` run, the tests also check the recorded
output against the build. The driver's `pos` lines are `NAME LON LAT SPEED RETFLAG`; a driver
built before this format is refused with a message to rebuild.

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
| `jyotish.frame.ramc`, `jyotish.frame.mc`, `jyotish.frame.obliquity`, `jyotish.frame.asc_azimuth`, `jyotish.frame.ecliptic_tilt` | `frame.ramc_deg`, `.mc_lon`, `.obliquity_deg`, `.asc_azimuth_deg`, `.ecliptic_tilt_deg` |
| `jyotish.ayanamsa_deg` | `ayanamsa_deg` |
| `jyotish.periods.mahadasha`, `jyotish.periods.antardasha`, `jyotish.periods.pratyantardasha` | `mahadashas`, `antardashas_in_current_md`, `pratyantardashas_in_current_ad` |
| `jyotish.pratyantardasha_window` | `current.pratyantardasha_window` |
| `jyotish.saturn.transits`, `jyotish.saturn.sade_sati_cycles` | `saturn_transits`, `sade_sati_cycles` |

Since 2026-12-12 every reading of the chart is a key (docs/VISION.md, fifteenth statement): the rows above
from `jyotish.frame.ramc` down, and the ecliptic latitude as the `lat` field of each `jyotish.positions.<point>`
(was `ecliptic_lat`). One function maps the engine document to keys (`profile_keys` in
modules/jyotish/jyotish.py); the
ingest stores them and keeps in `extra` only the birth input the engine ran on (`birth_local`, `birth_utc`,
`lat`, `lon`: `subject.birth.*` is their one store). The gather reads a take stored before this forward
(`modules/descent/legacy.py`); nothing in the gather is named `extra`. The MC's altitude and azimuth, the
nonagesimal and the dasha balance at birth are not stored (nineteenth statement: made from the values above,
read by nothing).

**What a new take stores (2026-12-13, docs/design/essence.md, Build plan group 2).** The sky's first readings:
the positions (the seven planets, Rahu mean and true, the ascendant), `jyotish.frame.ramc`, `mc` and `obliquity`,
`jyotish.ayanamsa_deg`, the three period lists and Saturn's transits. Its observation records `readings_version`
(the version of modules/jyotish/readings.py) and `birth_observation`, a pointer to the `subject.birth`
observation the engine ran on. Not stored, worked out by `work_out` in modules/jyotish/readings.py when the vessel is opened:
`jyotish.lagna`, `moon_sign`, `janma_nakshatra`, `jyotish.positions.KetuMean`, `jyotish.frame.asc_azimuth` and
`ecliptic_tilt` (from the birth latitude, read through the pointer), and `jyotish.saturn.sade_sati_cycles`. The
six dated readings (`jyotish.mahadasha`, `antardasha`, `pratyantardasha`, `sade_sati_phase`, `dhaiya`,
`pratyantardasha_window`) are worked out too and a new take no longer stores them (X17 of docs/OPEN-ITEMS.md,
decided by delegation): they come out for the take's own date, equal to what the engine gave, or for a later date
when the profile is read as of it. The export's values no longer list them for an earlier take or for the take's
own date; its readings block gives the value on the export's date, and an export read back gives them equal.
Undo: "chart readings stay in the export". A take that points to the birth observation keeps no copy of the
birth input in `extra` (`BIRTH_INPUT` in modules/jyotish/jyotish.py: `birth_local`, `birth_utc`, `lat`, `lon`; X18, undo "chart takes
keep the birth copy"). A take without a pointer keeps the copy, and its frame angles are worked out from it.
A take stored before this keeps every value it stored, and opens as before.
