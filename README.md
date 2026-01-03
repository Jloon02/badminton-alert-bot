# Badminton Alert Bot

A small scraper that watches a City/club PerfectMind session page and sends Discord webhook alerts when classes matching your keywords become available or when the number of spots increases.

## Features
- Parses class rows and date markers on the page, associates date/time with each class.
- Sends Discord notifications including name, date, time and spots left.
- Persists state between runs to avoid repeated alerts for the same availability.

## Requirements
- Python 3.9+
- pip
- Playwright (for browser automation)

## Quick setup
1. Open a terminal in the project root:
   - cd \badminton_alert_bot

2. Create and activate a virtual environment:
   - poetry install

3. Install Playwright browsers:
   - python -m playwright install chromium

## Configuration
Edit `config.py` in the project root and set the following values:
- SESSION_PAGE_URL — the page URL to monitor
- DISCORD_WEBHOOK_URL — your Discord webhook URL
- TARGET_KEYWORDS — list of keywords to match class names (e.g. `["Badminton", "Volleyball"]`)
- CHECK_INTERVAL_SECONDS — polling interval (seconds)

Example (config.py):
```python
# filepath: [config.py](http://_vscodecontentref_/0)
SESSION_PAGE_URL = "https://example.perfectmind.com/Classes"
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/..."
TARGET_KEYWORDS = ["Badminton"]
CHECK_INTERVAL_SECONDS = 60
```

## Run
- Single check, visible browser and debug output: `python bot\watcher.py --once --debug`

- Run continuously in foreground:
`python bot\watcher.py`

- Run as module: `python -m bot.watcher`

When --debug is used the browser will be visible and extra debug lines are printed.

## Testing notifications
Quick test from the project root:

```bash
python -c "from bot.notifier import notify; notify('<WEBHOOK_URL>', {'name':'Test','date':'Jan 1','time':'10:00 am','spots_left':3,'url':'https://example'})"
```
Replace `<WEBHOOK_URL>` with your discord webhook URL.

## Behavior notes
- The parser associates date markers (e.g. div.marker-row) with following class rows so each program includes the correct date.
- Notifications are only sent when:
    - A class becomes available (was unavailable -> now available), or
    - The numeric spots_left increases compared to the last saved state.
- State is persisted by bot.state so messages are not repeated every poll.

## Troubleshooting
- No browser opens / Playwright errors: run python -m playwright install chromium.
- No notifications: verify DISCORD_WEBHOOK_URL and that TARGET_KEYWORDS match class names.
- Inspect parsed programs by running with --once --debug and checking console output.
- Check bot/state.py to see where state is stored.

## Extending
Improve Discord formatting by using embeds (see bot/notifier.py).
Add logging to file or configure as a Windows Scheduled Task / service for background execution.