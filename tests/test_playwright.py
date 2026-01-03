# test_playwright.py
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://cityofcoquitlam.perfectmind.com", timeout=30000)
    print("Page title:", page.title())
    browser.close()
