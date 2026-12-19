# AMC A-List Triple Feature Planner

A Streamlit app that builds 3-movie itineraries at a single AMC theatre.

## Modes
- **Custom**: enter a ZIP and date. Check which nearby theatres to consider, pick one from the dropdown, check the movies you're willing to see (at least 3). You get every valid 3-movie plan.
- **Auto**: just a ZIP and date. Every nearby theatre is checked, with a summary (count and best plan per theatre), and you can browse every itinerary for any theatre.

## Timing rules (sidebar)
- A movie starts **25 minutes after its listed showtime** (adjustable). A 6:00 PM show starts at 6:25 PM.
- The next movie's real start must come after the previous movie ends, plus an optional break.
- Each plan has 3 different movies. Plans are sorted by least waiting.
- There are also settings for the longest allowed wait, sold-out showtimes, the earliest showtime and the latest end time.

## Data
- **Live**: uses the official AMC API (`api.amctheatres.com`, vendor key in the `X-AMC-Vendor-Key` header). Request a key at https://developers.amctheatres.com, then set `AMC_VENDOR_KEY` in `.streamlit/secrets.toml`, as an env var, or in the sidebar.
- **Demo**: with no key, the app makes up theatres and showtimes so you can try it out.
- Theatres are matched by ZIP code plus a radius around it (default 10 miles). ZIP-to-location lookup uses `pgeocode`, which downloads a small dataset the first time it runs.

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
pytest tests        # planner unit tests
```
