# copenhagen_networks

The Copenhagen Networks Study interaction data (calls, SMS, Bluetooth proximity)

| | |
|---|---|
| Domain | social contact |
| Design | observational (smartphone sensing of a university student cohort) |
| Size | 750 units (people or conversations), 55,472 events |
| Source | https://doi.org/10.6084/m9.figshare.7267433 |
| License | none stated on figshare (commercial_ok: `unknown`) |
| Access | open download (figshare) |
| In this repo | no (license or size): `python3 -I scripts/build.py copenhagen_networks` fetches and builds it |
| Cite | Sapiezynski P, Stopczynski A, Lassen DD, Lehmann S. Interaction data from the Copenhagen Networks Study. Scientific Data 6, 315 (2019). doi:10.1038/s41597-019-0325-x |

## In the standard format

| Kind | Events |
|---|---|
| behavior | 45,560 |
| person | 713 |
| edge | 9,199 |

Each unit is observed for a median of 27 days. 

**behavior: name, unit, source, window**

- `social.proximity_contacts, people, sensor, day`: 18,371
- `social.sms, messages, log, day`: 14,013
- `social.calls, calls, log, day`: 13,176

**edge: relation**

- `close_proximity`: 7,881
- `sms`: 697
- `call`: 621

## What a reader must know

First-year students at the Technical University of Denmark given study phones; this public release covers 4 weeks (28 days). Timestamps are seconds from the start of the release window; day = timestamp // 86400 (the release does not say whether second 0 is midnight; study_day is on every row). unit = participant id; t = study_day minus the participant's first study day with any data. Rows are written for every participant-day with at least one Bluetooth scan record (the phone was on and logging), so zeros there are real zeros: social.proximity_contacts = distinct other participants seen in Bluetooth range that day (bt_symmetric lists each pair once per 5-minute bin; both people are credited), with close_contacts (distinct participants at RSSI >= -75 dBm), contact_bins (5-minute bins with any participant nearby), scan_bins (bins with any record, a measure of logging coverage) and outside_device_bins (bins with non-participant devices only, user B = -2). social.calls and social.sms rows are written for the same days, only for people who appear at least once in calls.csv / sms.csv (others may have had logging off for that channel): value = calls placed + received (missed calls, duration -1, count in value; fields outgoing, incoming, missed, minutes of answered calls) and SMS sent + received (outgoing, incoming), distinct_contacts = distinct other participants. Calls and texts with people outside the study are not in the release (both ends are participant ids). Days with calls/SMS but no Bluetooth record are added too (scan_bins 0). Schema v2 adds person rows (gender) and explicit dyadic edge rows for calls, SMS, and sustained close Bluetooth proximity (>= 6 close 5-min bins = 30+ min over the 28-day window). Facebook friendships are left out.

## What it shows

- **Tomorrow's behavior (T5)** 14,919 person-days, 700 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.856, ridge on lags 0.89.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
