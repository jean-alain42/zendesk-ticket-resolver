import os
import sys
import time
from playwright.sync_api import sync_playwright

PROFILE_DIR = os.path.expanduser('~/.gemini/skills/zendesk-ticket-resolver/chrome_profile')

def get_tickets(url, login_mode=False):
    with sync_playwright() as p:
        print(f"Launching Playwright Chrome (Headless: {not login_mode})...")
        browser = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=not login_mode
        )
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        print(f"Navigating to {url}...")
        page.goto(url)
        
        if login_mode:
            print("\n*** LOGIN MODE ACTIVE ***")
            print("Please log in through the browser window that just opened.")
            print("Once you have successfully logged in and can see your Zendesk tickets, simply CLOSE the browser window.")
            print("Waiting for browser to be closed...\n")
            try:
                page.wait_for_event("close", timeout=0) # Wait indefinitely until user closes the page
            except Exception:
                pass
            print("Browser closed. Profile saved. You can now use the agent in headless mode!")
            browser.close()
            return

        # Headless mode: wait for load
        try:
            page.wait_for_load_state("domcontentloaded")
            time.sleep(10) # Give it extra time for JS to render
        except Exception:
            print("Warning: Timeout waiting for load, proceeding anyway...")
        
        # Quick check if we hit a login redirect (e.g., URL contains 'login', 'auth', or 'google.com/ServiceLogin')
        if "login" in page.url.lower() or "auth" in page.url.lower() or "signin" in page.url.lower():
            print("ERROR: Authentication required. Your session has expired or you haven't logged in.")
            print("\nPlease run the following command in your terminal to log in manually:")
            print(f"uv run --with playwright python ~/.gemini/skills/zendesk-ticket-resolver/get_zendesk_tickets.py --login {url}")
            browser.close()
            sys.exit(1)

        # Extract all the text from the page so the LLM can read it
        content = page.evaluate("document.body.innerText")
        print("\n--- TICKET CONTENT ---")
        print(content)
        browser.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: uv run --with playwright python get_zendesk_tickets.py [--login] <zendesk_url>")
        sys.exit(1)
        
    login_mode = False
    url = sys.argv[1]
    
    if sys.argv[1] == "--login":
        login_mode = True
        url = sys.argv[2] if len(sys.argv) > 2 else "https://doitintl.zendesk.com/agent/tickets"
        
    get_tickets(url, login_mode)
