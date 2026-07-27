# Kundli

Vedic astrology charts and plain-language insight, without needing a jyotish
acharya. Enter birth date, time and place; explore your chart across past,
present and future.

See [the plan](../../.claude/plans/make-a-plan-for-encapsulated-lagoon.md) for
scope and milestones.

## Layout

```
apps/engine     FastAPI + Skyfield/NASA JPL — chart computation
apps/web        Next.js 16 + React 19 + Tailwind v4 — the app
docs/           engine validation findings
```

## Running it

Two processes. The engine in Docker, the web app with pnpm:

```bash
pnpm install
pnpm engine:up          # docker compose up -d --build engine
pnpm dev                # Next.js on :3000
```

The browser never calls the engine directly — every request goes through a
Next.js route handler in `apps/web/app/api/`, so the engine stays private and
there is one place to add caching and rate limiting.

Whole stack containerised instead: `docker compose --profile full up --build`.

## Screens

| Route | What it does |
|---|---|
| `/` | Birth details, place typeahead, saved people |
| `/chart` | Big three, birth-star profile, chart highlights, per-planet readings, Rasi chart (North/South toggle), 12 houses, divisional charts |
| `/timeline` | Vimshottari dasha timeline with a proportional band and date scrubber |
| `/today` | Daily panchang, Rahu Kalam, Abhijit Muhurat for any date and place |
| `/learn` | Searchable glossary of every term the app uses |
| `/report` | Print-optimised full report — "Download PDF" opens the browser's print dialog |

### The PDF report

`/report` is a paginated document; the browser's own print engine produces the
PDF via **Save as PDF**. That was chosen over server-side rendering because the
report is text plus SVG — both of which the browser already renders correctly,
giving selectable text and true vector charts. WeasyPrint would drag cairo and
pango into the image, and ReportLab would mean hand-drawing the charts.

`/report?print=1` opens the print dialog automatically once data and glossary
have loaded. The print stylesheet forces the light palette (dark backgrounds
print grey and waste ink), keeps `print-color-adjust: exact` so the planet
colours survive Chrome's default background stripping, expands every collapsed
reference block, hides interactive controls, and sets page breaks so cards,
tables rows and charts never split across pages.

It is laid out as a document rather than a web page dump: a full-bleed cover, CSS
counter-numbered sections, stat tiles, pull quote, numbered findings, and a
running footer. The footer uses `position: fixed`, which Chrome repeats on every
printed page — `@page` margin boxes are not supported, so there is no reliable
way to get real page numbers.

## Planet colours are validated, not chosen by eye

The nine graha hues are a categorical palette, checked with the dataviz
validator in both light and dark modes against all five criteria (lightness
band, chroma floor, CVD separation, normal-vision floor, surface contrast).

Hues are assigned against the **Vimshottari sequence**, because that is the order
the dasha band renders in — those are the pairs that physically sit adjacent.

The first attempt failed three checks: Saturn and Rahu were both indigo and only
**7.5 ΔE apart for normal vision** (they were indistinguishable in the timeline,
where they are also adjacent-length periods), Moon read as grey, and Jupiter fell
below 3:1 contrast. Re-run `scripts/validate_palette.js` before touching these.

Colour is never the sole encoding regardless — every mark carries its planet name
or two-letter abbreviation.

## The insight layer

`jyotish/interpretation.py` turns computed positions into readings. Two rules
hold it together:

**Composed, not hand-written per combination.** Nine planets across twelve signs
and twelve houses is 216 combinations; hand-writing those yields either filler or
an unmaintainable corpus. Each planet carries a *function*, each sign a *style*,
each house an *arena*, and readings are built from those plus computed dignity
and retrograde status — which is what keeps them specific.

**Nothing is model-generated.** Every sentence traces to a computed placement, so
a reading can be wrong about astrology but never wrong about your chart. The LLM
narration layer in the plan sits on top of this, not in place of it.

Tone is enforced by test: tendencies not fates, strengths and costs together, and
no medical, legal or financial instruction.

Saved people live in `localStorage` for now — the shape matches the future
Supabase row, so migrating is a straight copy.

## Accuracy

Positions come from NASA JPL DE421 via Skyfield. The engine owns its own
ayanamsa, Panchanga and Vimshottari implementations rather than delegating them —
see [docs/ayanamsa-findings.md](docs/ayanamsa-findings.md) for the validation
that forced that decision. Default ayanamsa is **Lahiri**, the Government of
India standard, so results line up with AstroSage and JHora.

## Running the engine

```bash
docker compose up --build engine
curl localhost:8000/health
```

Ephemeris and star-catalogue data (~70MB) are baked in at image build time, so
there is no cold-start download.

```bash
curl -X POST localhost:8000/v1/chart -H 'content-type: application/json' -d '{
  "birth_date": "2000-03-14",
  "birth_time": "04:25:00",
  "latitude": 26.9124,
  "longitude": 75.7873,
  "place_label": "Jaipur"
}'
```

## Tests

```bash
docker run --rm -v "$PWD/apps/engine:/app" -w /app python:3.12-slim \
  bash -c "pip install -q -r requirements.txt pytest && pytest tests -q"
```
