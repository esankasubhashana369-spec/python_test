import asyncio
import shutil
from patchright.async_api import async_playwright
from bs4 import BeautifulSoup
import requests
import os
import cloudscraper

session = cloudscraper.create_scraper()

#session = requests.session()

url = "https://patpat.lk/en/sri-lanka/vehicle/car/all/all/all/new?sort=updated_at&direction=desc&page=1"
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36",}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
USER_DATA_DIR = os.path.join(SCRIPT_DIR, "patchright-profile")

async def get_chrome_user_agent():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            channel="chrome"
        )
        page = await browser.new_page()
        user_agent = await page.evaluate("navigator.userAgent")
        await browser.close()
        return user_agent.replace("Headless", "")

async def wait_for_checkbox_or_timeout(page, timeout_ms=30000):
    try:
        frame = page.frame_locator("iframe[src*='challenges.cloudflare.com']")
        await frame.locator("input[type=checkbox]").wait_for(
            state="visible", timeout=timeout_ms
        )
        return frame
    except Exception:
        return None

async def load_driver():
    async with async_playwright() as p:
        user_agent = await get_chrome_user_agent()
        headers["User-Agent"] = user_agent

        context = await p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=True,
            channel="chrome",
            viewport={"width": 1920, "height": 1080},
            user_agent=user_agent,
        )

        try:
            page = context.pages[0] if context.pages else await context.new_page()
            await page.goto(url, wait_until="domcontentloaded")

            await page.screenshot(path="/tmp/step1.png")

            frame = await wait_for_checkbox_or_timeout(page, timeout_ms=30000)
            if frame is not None:
                try:
                    await frame.locator("input[type=checkbox]").click(timeout=5000)
                except Exception:
                    pass

                try:
                    await page.wait_for_selector(
                        "iframe[src*='challenges.cloudflare.com']",
                        state="detached",
                        timeout=20000,
                    )
                except Exception:
                    pass

            timeout = 60
            start_time = asyncio.get_event_loop().time()

            while True:
                title = await page.title()

                if "Just a moment" not in title:
                    await asyncio.sleep(1)
                    break

                if asyncio.get_event_loop().time() - start_time >= timeout:
                    print("Timeout waiting for Cloudflare challenge")
                    break

                await asyncio.sleep(1)

            try:
                await page.wait_for_load_state("load", timeout=20000)
            except Exception:
                pass

            try:
                await page.wait_for_load_state("networkidle", timeout=15000)
            except Exception:
                pass

            cookies = await context.cookies()
            cookie = "; ".join(f"{c['name']}={c['value']}" for c in cookies)
            headers["Cookie"] = cookie

            print("Cookies updated!")

            await page.screenshot(path="/tmp/step2.png")

        finally:
            await context.close()

    shutil.rmtree(USER_DATA_DIR, ignore_errors=True)

def get_soup(url):
    response = session.get(url,headers=headers)
    print(f"Status code: {response.status_code}")
    soup= BeautifulSoup(response.content, 'html.parser')
    return soup

def main():
    driver_soup = asyncio.run(load_driver())

    print("========== DRIVER SOUP ==========")
    print(driver_soup)

    soup = get_soup(url)
    print("========== REQUEST SOUP ==========")
    print(soup)

if __name__ == '__main__':
    main()
