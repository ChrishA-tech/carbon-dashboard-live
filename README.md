# Carbon Dashboard - Live

Interactive dashboard of live GB carbon intensity and generation mix.
`index.html` fetches the live API in the browser, so it works as a static
GitHub Pages site with no stored data. `dashboard.py` produces the same
summary as JSON from the command line.

## Data source and retrieval

- Sources: https://api.carbonintensity.org.uk/intensity and
  https://api.carbonintensity.org.uk/generation
- Fetched live at view time in the browser and at run time in Python.
  Retrieval timestamp is written to `outputs/summary.json`.
- If the live fetch fails, the dashboard shows an error. No fallback or
  sample data is displayed.

## Verified results

Live run on 2026-12-18, period 17:00 to 17:30 UTC: forecast 99, actual 124
gCO2/kWh, index moderate, forecast error +25, renewable share 66.5 percent,
wind 60 percent of generation. Unit tests: 2 passed.

## Error handling

- Python fetch retries with backoff, then raises a named SourceError.
- Schema drift in either API response raises SourceError with the cause.
- Browser dashboard checks HTTP status and shows a plain error state.

## Error analysis and limitations

- Actual intensity can lag the period; when actual is pending the dashboard
  says pending instead of inventing a number.
- Renewable share counts wind, solar, hydro and biomass. Nuclear is low
  carbon but not counted as renewable here, which is stated plainly.
- One half-hour period is a snapshot, not a trend.

## Run

```bash
python3 dashboard.py
python3 -m unittest discover -s tests -v
```

Open `index.html` in a browser, or publish the repository with GitHub Pages.
Python standard library only. MIT licence.
