# lsapp

LSApp: Large dataset of Sequential mobile App usage

| | |
|---|---|
| Domain | digital media use |
| Design | observational (Android app-usage log during a mobile-search diary study) |
| Size | 292 units (people or conversations), 5,898 events |
| Source | https://github.com/aliannejadi/LSApp |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download (GitHub) |
| In this repo | no (license or size): `python3 -I scripts/build.py lsapp` fetches and builds it |
| Cite | Aliannejadi M, Zamani H, Crestani F, Croft WB. Context-Aware Target Apps Selection and Recommendation for Enhancing Personal Mobile Assistants. ACM Transactions on Information Systems 39(3), 29 (2021). |

## In the standard format

| Kind | Events |
|---|---|
| behavior | 5,898 |

Each unit is observed for a median of 5 days. 

**behavior: name, unit, source, window**

- `digital.app_sessions, sessions, log, day`: 2,949
- `digital.app_minutes, minutes, log, day`: 2,949

## What a reader must know

292 Android users recruited online (2018) ran the uSearch app (a search diary) for at least 24 hours, mean ~15 days; their app usage was logged for 87 apps only (the dataset is restricted to these apps, so totals are a lower bound on phone use). unit = user_id; t = calendar-day index since the user's first logged day; one row pair per user per active calendar day (timestamps as logged, presumably phone-local; days with no rows are either no use or the app not running, which the log cannot tell apart). digital.app_sessions = phone-use sessions started that day (the dataset's session_id; README: 76,247 sessions, mean 5:26 min); field app_launches = foreground switches to a different app (raw Opened events are not launches: an app logs Opened/Closed pairs every few seconds while in use). digital.app_minutes = minutes of phone-use sessions started that day (first to last logged event of each session; mean 5.3 min per session, the README says 5:26), split in by_category by the app last Opened in the session at each moment; by_category = minutes per hand-coded category (social, messaging, calls_contacts, email, browser_search, video_music, games, rewards_surveys, shopping_finance, tools; the coding of all 87 apps is in the adapter), launches_by_category likewise on the sessions row. Sessions and their minutes are credited to the day the session starts; a gap inside a session counts at most 3 h. Session spans leave out time in an app before its first logged event and after its last one, so minutes are a lower bound. No license is stated in the repository.

## What it shows

- **Tomorrow's behavior (T5)** 1,629 person-days, 141 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.827, ridge on lags 0.837.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
