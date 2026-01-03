# bot/parser.py
def extract_programs(page):
    import re

    programs = []

    # select both date markers and class rows in document order so we can
    # associate the most recent date marker with following class rows.
    combined = page.locator(
        "tr.bm-marker-row, div.marker-row, div.bm-grid-header, "
        "tr.bm-class.row, tr.bm-class-row, div.bm-class-row"
    )
    total = combined.count()
    current_date = ""  # updated when we hit a marker element

    for i in range(total):
        el = combined.nth(i)
        cls = (el.get_attribute("class") or "").lower()
        text = el.inner_text().strip() if el.count() else ""

        # If this element is a date marker / header, update current_date
        if "marker-row" in cls or "marker" in cls or "bm-grid-header" in cls:
            # marker elements often contain the date text we want to attach to
            current_date = text
            continue

        # Otherwise treat as a class row and parse program info, attaching current_date
        # title/link: prefer group-item-link anchor, fall back to event-description
        title = el.locator(".bm-group-item-link a, .bm-event-description a, .bm-group-item-link, .bm-event-description").first
        name = title.inner_text().strip() if title.count() else ""
        href = title.get_attribute("href") if title.count() else None
        url = f"https://cityofcoquitlam.perfectmind.com{href}" if href else ""

        # time (may be inside the row)
        time_loc = el.locator(".bm-group-item-desc, .bm-event-time, .bm-time, .bm-event-meta").first
        time_text = time_loc.inner_text().strip() if time_loc.count() else ""

        # spots text is in .bm-spots-left-label (may contain "Full" or "6 spot(s) left")
        spots_loc = el.locator(".bm-spots-left-label, .bm-spots-left-label span, .bm-spots-left").first
        spots_text = spots_loc.inner_text().strip() if spots_loc.count() else ""

        # determine availability and numeric spots left
        spots_left = None
        available = False
        if spots_text:
            if "full" in spots_text.lower():
                spots_left = 0
                available = False
            else:
                m = re.search(r"(\d+)", spots_text)
                if m:
                    spots_left = int(m.group(1))
                    available = spots_left > 0
                else:
                    # unknown number but doesn't say "Full" -> assume available
                    available = True
        else:
            # fallback: check for explicit "Register" CTA
            available = el.locator("text=Register").count() > 0

        programs.append({
            "name": name,
            "available": available,
            "url": url,
            "date": current_date,
            "time": time_text,
            "spots_text": spots_text,
            "spots_left": spots_left,
        })

    return programs