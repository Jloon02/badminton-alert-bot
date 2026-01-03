# bot/notifier.py
import requests

def notify(webhook_url, program):
    """
    Send a simple Discord webhook message including name, date/time and spots left.
    Expects program to include: name, url, date, time, spots_left (int|None), spots_text.
    """
    name = program.get("name", "Unknown")
    url = program.get("url", "")
    date = program.get("date", "")
    time = program.get("time", "")
    spots_left = program.get("spots_left")
    spots_text = program.get("spots_text", "")

    # human friendly spots display: prefer numeric, else raw text
    if spots_left is not None:
        spots_display = f"{spots_left} spot(s) left" if spots_left > 0 else "Full"
    else:
        spots_display = spots_text or "Unknown"

    content = (
        f"📢 **{name}** is available!\n"
        f"Date: {date}\n"
        f"Time: {time}\n"
        f"Spots: {spots_display}\n"
        f"{url}"
    )

    payload = {"content": content}
    try:
        resp = requests.post(webhook_url, json=payload, timeout=10)
        resp.raise_for_status()
    except Exception as e:
        # keep notifier lightweight: print error so watcher debug mode can show it
        print(f"[ERROR] notify failed: {e}")
