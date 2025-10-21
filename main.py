import os
import time
import json
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv

load_dotenv()

# Configurable via environment variables
SAUCE_URL = os.getenv("SAUCE_URL", "https://www.saucedemo.com/")
USERNAME = os.getenv("SAUCE_USERNAME", "standard_user")
PASSWORD = os.getenv("SAUCE_PASSWORD", "secret_sauce")
PRODUCT_TO_FIND = os.getenv("PRODUCT_TO_FIND", "Sauce Labs Backpack")
HEADLESS = os.getenv("HEADLESS", "1") != "0"   # set HEADLESS=0 to run headed
RETRY_COUNT = int(os.getenv("RETRY_COUNT", "3"))
RETRY_DELAY = float(os.getenv("RETRY_DELAY", "1.5"))
SCREENSHOT_ON_ERROR = os.getenv("SCREENSHOT_ON_ERROR", "1") != "0"


def retry(fn, retries=3, delay=1.0, name="operation"):
    last_exc = None
    for attempt in range(1, retries + 1):
        try:
            return fn()
        except Exception as e:
            last_exc = e
            print(f"[warn] {name} attempt {attempt}/{retries} failed: {e}")
            if attempt < retries:
                time.sleep(delay * attempt)
    raise last_exc


def run_robot(product_name=PRODUCT_TO_FIND):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        context = browser.new_context()
        page = context.new_page()
        try:
            # Go to login page (with retry)
            def goto_login():
                page.goto(SAUCE_URL, timeout=15000)
                # wait for username input to be visible
                page.wait_for_selector("input#user-name", timeout=10000)
            retry(goto_login, retries=RETRY_COUNT, delay=RETRY_DELAY, name="goto_login")
            print("[info] Opened login page")

            # Fill credentials and login
            page.fill("input#user-name", USERNAME)
            page.fill("input#password", PASSWORD)
            page.click("input#login-button")

            # Wait for inventory page to load
            def wait_inventory():
                page.wait_for_selector("div.inventory_list", timeout=10000)
            retry(wait_inventory, retries=RETRY_COUNT, delay=RETRY_DELAY, name="wait_inventory")
            print("[info] Logged in and inventory loaded")

            # Find the product card by product name
            product_locator = page.locator(f".inventory_item:has(.inventory_item_name:text('{product_name}'))")
    
            # Read product name and price
            if hasattr(product_locator, "locator"):  # it's a Locator
                name_text = product_locator.locator(".inventory_item_name").inner_text().strip()
                price_text = product_locator.locator(".inventory_item_price").inner_text().strip()
            else:  # ElementHandle fallback
                name_text = product_locator.query_selector(".inventory_item_name").inner_text().strip()
                price_text = product_locator.query_selector(".inventory_item_price").inner_text().strip()

            # Print a clear final result
            result = {
                "success": True,
                "product": name_text,
                "price": price_text,
                "message": f"Success! Product '{name_text}' found with price {price_text}"
            }
            print(json.dumps(result, indent=2))
            return result

        except Exception as e:
            print(f"[error] Automation failed: {e}")
            return {"success": False, "error": str(e)}
        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    product = os.getenv("PRODUCT_TO_FIND", PRODUCT_TO_FIND)
    run_robot(product_name=product)
