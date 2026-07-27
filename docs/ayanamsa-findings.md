# Engine validation: jyotishganit ayanamsa defect

Result of the Milestone 1 gate. **The gate did its job — it found a defect that
would have broken the app's flagship feature.**

## What we tested

True Chitra Paksha ayanamsa is *defined* by a single property: the sidereal
longitude of Spica (Chitra) is exactly 180°. That makes the library
self-checkable without any external reference — compute Spica's apparent
ecliptic longitude, subtract the library's ayanamsa, and see whether you land on
180.000.

We then compared three quantities across seven epochs:

- `spica_true` — ayanamsa implied by Spica at 180° (ground truth for True Chitra)
- `jg_exposed` — what `jyotishganit.core.astronomical.calculate_ayanamsa()` returns
- `planet_impl` — ayanamsa implied by the library's own reported planet longitudes
  (apparent tropical Sun from Skyfield, minus the sidereal Sun the library reports)

## Result

| date | spica_true | jg_exposed | planet_impl | exposed err | planet err |
|------|-----------:|-----------:|------------:|------------:|-----------:|
| 1930 | 22.87125 | 23.84467 | 22.87097 | **+3504.3″** | −1.0″ |
| 1950 | 23.15232 | 23.84453 | 23.15211 | **+2492.0″** | −0.7″ |
| 1970 | 23.43349 | 23.84438 | 23.43337 | **+1479.2″** | −0.4″ |
| 1990 | 23.71449 | 23.84424 | 23.71445 | **+467.1″** | −0.1″ |
| 2000 | 23.84605 | 23.84413 | 23.84605 | −6.9″ | +0.0″ |
| 2010 | 23.99471 | 23.84410 | 23.99475 | **−542.2″** | +0.2″ |
| 2026 | 24.21544 | 23.84399 | 24.21555 | **−1337.2″** | +0.4″ |

Two clear conclusions:

**1. Planet longitudes are correct.** `planet_impl` tracks ground truth to within
±1 arcsecond at every epoch. The library's core astronomy is sound, and its
divisional charts, Shadbala and Ashtakavarga are built on those longitudes.

**2. `calculate_ayanamsa()` is broken.** It returns an almost constant
~23.844° regardless of date — it does not accumulate precession. The error is
zero near J2000 and grows linearly at ~50″/year in both directions. This is the
signature of computing Spica in the **J2000 ecliptic frame instead of the
ecliptic of date**.

## Why this matters — it reaches the features we care most about

The broken function is not merely cosmetic. It is consumed by:

- `jyotishganit/dasha/vimshottari.py:315` — `ayanamsa = calculate_ayanamsa(t)`
- `jyotishganit/components/panchanga.py` — nakshatra, tithi and yoga all take the
  ayanamsa as a parameter

So **Vimshottari dasha and Panchanga are computed from a wrong Moon position**,
while the planets displayed on the chart are right. The two disagree internally.

Error magnitude, since dasha balance is proportional to the fraction of the
birth nakshatra the Moon has traversed (one nakshatra = 13°20′ = 48000″):

| birth year | ayanamsa error | nakshatra fraction error | dasha shift on a 20-year Venus mahadasha |
|-----------|---------------:|-------------------------:|------------------------------------------:|
| 2026 | 1337″ | 2.8% | **≈ 6.7 months** |
| 1990 | 467″ | 1.0% | ≈ 2.3 months |
| 1930 | 3504″ | 7.3% | **≈ 1.5 years** |

The dasha timeline is this app's flagship screen. Shipping it on this path would
put life-period boundaries off by months to over a year, and would misreport the
Panchanga nakshatra/tithi whenever the Moon is within ~0.37° of a boundary
(roughly 3% of births).

## Second defect: incompatible with current Skyfield

Found while building the Docker image. `calculate_birth_chart()` raises for
**every** input on a clean install:

```
File "jyotishganit/core/astronomical.py", line 130, in calculate_ascendant
    lst_hours = gmst + location.longitude.hours
skyfield.units.WrongUnitError: this angle is usually expressed in degrees, not hours
```

It reads `.hours` off a degrees-valued Skyfield `Angle`, which current Skyfield
rejects. The package pins only `skyfield>=1.45`, so pip resolves a Skyfield that
breaks it. Verified across 8 varied inputs — all fail.

This was initially invisible: the adapter wrapped the call in `try/except` and
degraded to `extras_error`, so divisional charts were silently absent rather than
erroring. A reminder that a broad `except` around a third-party call hides
exactly the failure you most need to see.

## Decision — drop the dependency

| Concern | Source |
|---|---|
| Ayanamsa (Lahiri, True Chitra, Raman, KP) | ours — `jyotish/ayanamsa.py` |
| Planet longitudes, ascendant | ours — `jyotish/astronomy.py` |
| Panchanga (tithi, nakshatra, yoga, karana, vaara) | ours — `jyotish/panchanga.py` |
| Vimshottari dasha | ours — `jyotish/dasha.py` |
| Divisional charts D1–D12 | ours — `jyotish/vargas.py` |

jyotishganit exposed **no ayanamsa parameter at all**, so Lahiri — the Government
of India standard that AstroSage and JHora display, and therefore what users
cross-check against — was never available from it regardless. Once the ayanamsa,
Panchanga and Vimshottari moved in-house, the only thing left was divisional
charts, which are pure functions of longitude and took ~120 lines.

The engine now has no jyotish dependency at all: just Skyfield over NASA JPL
data. Nothing was lost, and we no longer inherit either defect.

**Remaining gap:** Shadbala and Ashtakavarga are not implemented. Both were to
come from the library and neither is on a screen yet; they belong with the rules
layer.

## Follow-up

Worth reporting upstream as a GitHub issue against `northtara/jyotishganit`,
with the table above — the fix is likely a one-line frame correction in
`core/astronomical.py:107`. Not filed yet; needs your go-ahead since it is
outward-facing.
