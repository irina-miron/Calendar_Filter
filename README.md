# Calendar Filter

My university's calendar feed just dumps all the events into my calendar: guest lectures, office hours, assessments, all of it. I just wanted to see my assessment dates. So I made this.

> In the calendar, all the assessments have `🎯` in the title, so that's what I filter it by.


## How it works

1. Apple Calendar subscribes to `http://localhost:8042/filtered_calendar.ics`.

2. When Apple Calendar checks for updates, the server fetches the remote feed, keeps only events whose title contains the filter string, and returns the result.

3. A launchd service (`calendarfilter.plist`) runs the server in the background and restarts it automatically on login.



## Requirements

- Python 3
- macOS (for background service)
> The server works with any calendar app that supports iCal subscriptions; the launchd setup is macOS-only, but the server itself runs anywhere.

## Setup

**1. Install dependencies**

```bash
cd Calendar_Filter
python3 -m venv venv
source venv/bin/activate
pip install icalendar requests
```

**2. Configure the script**

In `calendar_filter.py`, set your feed URL, filter string, port (if needed), and refresh interval:
```python
CALENDAR_URL = "your iCal feed URL"
FILTER = "🎯" # only events containing this string will appear
PORT = 8042 # change if this port is already in use
REFRESH_INTERVAL = 86400 # in seconds, default is 24h (60seg * 60min * 24h)
```

**3. Run the server**
```bash
source venv/bin/activate
python calendar_filter.py
```

**4. Subscribe in Apple Calendar**

File → New Calendar Subscription → enter:
```
http://localhost:8042/filtered_calendar.ics
```
> If you changed `PORT`, replace `8042` in the URL accordingly. 

**5. Run automatically in the background**

Find your venv's Python path (with the venv active):

```bash
which python3  # e.g. .../Calendar_Filter/venv/bin/python3
```
Edit `calendarfilter.plist` with that path and the script's path, then load the service:

```bash
cp calendarfilter.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/calendarfilter.plist
```
To stop it:

```bash
launchctl unload ~/Library/LaunchAgents/calendarfilter.plist
```


## Debugging

Check server logs:
```bash
cat /tmp/calendar-filter.err
```

Check if the background service is running:
```bash
launchctl list | grep calendarfilter
```

---

## Dependencies

- [`icalendar`](https://pypi.org/project/icalendar/) — parses `.ics` files
- [`requests`](https://pypi.org/project/requests/) — fetches the remote feed
