# Assay bands: what a cut-off at 0 saves and loses, 26 December 2026

Measured with `assay-bands.py` on the job campaign's registry as it stood on the day, with the `lib/` of the pipeline's working copy at version 0.1.6 (`order.features`, `order.learned`, `order.wanted`, `states.picture`). The listings read are those with `route` filled and a state other than `scorable`, sorted by (date found, `id`); the number is learned on the earlier part and applied to the later part. A listing is wanted where `order.wanted` says so: on the shortlist, or its submission held, tried or sent, and no repeat of another row. Columns: openings saved is the band's share of all listings in the later part; wanted lost is the band's share of all wanted; the next two are the band's share of the wanted divided by its share of the scored (`value` filled), and its share of the scored divided by its share of the listings.

### Learned on the earliest 50% (30,251 listings), applied to the later 30,251

| Band | Listings | Wanted | Share of the band | Openings saved | Wanted lost | Wanted share / scored share | Scored share / listing share |
|---|---|---|---|---|---|---|---|
| below -5 | 5,853 | 9 | 0.15% | 19.3% | 1.2% | 0.17 | 0.34 |
| -5 up to 0 | 12,268 | 57 | 0.46% | 40.6% | 7.4% | 0.24 | 0.76 |
| exactly 0 | 49 | 0 | 0.00% | 0.2% | 0.0% | n/a | 0.00 |
| above 0 to 5 | 9,470 | 219 | 2.31% | 31.3% | 28.3% | 0.66 | 1.37 |
| above 5 to 10 | 1,989 | 221 | 11.11% | 6.6% | 28.5% | 2.04 | 2.12 |
| above 10 | 622 | 269 | 43.25% | 2.1% | 34.7% | 5.85 | 2.88 |
| 0 and below | 18,170 | 66 | 0.36% | 60.1% | 8.5% | 0.23 | 0.62 |
| above 0 | 12,081 | 709 | 5.87% | 39.9% | 91.5% | 1.46 | 1.57 |
| Total | 30,251 | 775 | 2.56% | | | | scored: 8,954 |

### Learned on the earliest 70% (42,351 listings), applied to the later 18,151

| Band | Listings | Wanted | Share of the band | Openings saved | Wanted lost | Wanted share / scored share | Scored share / listing share |
|---|---|---|---|---|---|---|---|
| below -5 | 3,793 | 10 | 0.26% | 20.9% | 1.6% | 0.21 | 0.37 |
| -5 up to 0 | 6,426 | 33 | 0.51% | 35.4% | 5.3% | 0.19 | 0.77 |
| exactly 0 | 12 | 0 | 0.00% | 0.1% | 0.0% | n/a | 0.00 |
| above 0 to 5 | 5,853 | 146 | 2.49% | 32.2% | 23.2% | 0.56 | 1.29 |
| above 5 to 10 | 1,334 | 155 | 11.62% | 7.3% | 24.7% | 1.76 | 1.91 |
| above 10 | 733 | 284 | 38.74% | 4.0% | 45.2% | 4.81 | 2.33 |
| 0 and below | 10,231 | 43 | 0.42% | 56.4% | 6.8% | 0.20 | 0.62 |
| above 0 | 7,920 | 585 | 7.39% | 43.6% | 93.2% | 1.43 | 1.49 |
| Total | 18,151 | 628 | 3.46% | | | | scored: 6,580 |

Same split, listings of one day in the registry's order: 0 and below 7,801 of 18,151, wanted 41 of 841 (0.53%), openings saved 43.0%, wanted lost 4.9%
