# bot/watcher.py
import time
from playwright.sync_api import sync_playwright
from config import *
from bot.state import load_state, save_state
from bot.parser import extract_programs
from bot.notifier import notify
import argparse

def main(run_once=False, debug=False):
    state = load_state()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not debug)
        page = browser.new_page()
        page.goto(SESSION_PAGE_URL, wait_until="networkidle")

        while True:
            programs = extract_programs(page)
            print(f"[DEBUG] found {len(programs)} programs") if debug else None

            for program in programs:
                print(f"[DEBUG] program: {program}") if debug else None
                if not any(k in program["name"] for k in TARGET_KEYWORDS):
                    continue

                # include date/time in key to distinguish same-named classes on different days/times
                key = program.get("name", "")
                if program.get("date"):
                    key = f"{key} | {program.get('date')} | {program.get('time', '')}"

                prev = state.get(key)
                # support older state format (boolean) and new dict format
                if isinstance(prev, dict):
                    was_available = prev.get("available", False)
                    prev_spots = prev.get("spots_left")
                else:
                    was_available = bool(prev)
                    prev_spots = None

                curr_available = program.get("available", False)
                curr_spots = program.get("spots_left")

                should_notify = False
                # notify on new opening
                if curr_available and not was_available:
                    should_notify = True
                # notify if numeric spots increased
                elif isinstance(curr_spots, int) and isinstance(prev_spots, int) and curr_spots > prev_spots:
                    should_notify = True

                if should_notify:
                    print(f"[INFO] notifying for {key} (prev_spots={prev_spots} -> curr_spots={curr_spots})") if debug else None
                    notify(DISCORD_WEBHOOK_URL, program)

                # save current snapshot for next comparison
                state[key] = {"available": curr_available, "spots_left": curr_spots}

            save_state(state)
            if run_once:
                break
            page.reload()
            time.sleep(CHECK_INTERVAL_SECONDS)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true", help="Run one iteration and exit")
    parser.add_argument("--debug", action="store_true", help="Run with visible browser and debug output")
    args = parser.parse_args()
    main(run_once=args.once, debug=args.debug)