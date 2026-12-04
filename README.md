# Tractable Network

A monthly gathering for the probabilistic circuits community.

Website: https://tractablenetwork.github.io/

## Update the site

Edit `build_pc_site.py` to update page content or the schedule. Add confirmed presenting labs and topics to `PRESENTATIONS`, keyed by month. Run:

```sh
python3 build_pc_site.py
```

Commit the regenerated `index.html` and `schedule.json` together with the source changes. The page is self-contained, with its logo embedded, and has no runtime dependencies.

## GitHub Pages

Publish from the root of the `main` branch. `.nojekyll` keeps the site as plain static files.
