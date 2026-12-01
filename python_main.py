
import asyncio
import shutil
import os

from patchright.async_api import async_playwright
from bs4 import BeautifulSoup

url = "https://riyasewana.com/search/cars/2025-2026/brand-new"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
USER_DATA_DIR = os.path.join(SCRIPT_DIR, "patchright-profile")


async def load_driver():
    async with async_playwright() as p:

        context = await p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=True,
            channel="chrome",
            viewport={"width": 1920, "height": 1080},
        )

        try:
            page = context.pages[0] if context.pages else await context.new_page()

            await page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=60000
            )

            # Wait for the page to load
            await page.wait_for_timeout(5000)

            # Wait for Cloudflare challenge if present
            timeout = 60
            start_time = asyncio.get_event_loop().time()

            while True:
                title = await page.title()

                if "Just a moment" not in title:
                    break

                if asyncio.get_event_loop().time() - start_time >= timeout:
                    print("Page loading timeout")
                    break

                await asyncio.sleep(1)

            # Wait for page content
            await page.wait_for_load_state("domcontentloaded")

            # Get HTML directly from browser
            html = await page.content()

            print("HTML extracted successfully!")

            return html

        finally:
            await context.close()
            shutil.rmtree(USER_DATA_DIR, ignore_errors=True)


def main():
    html = asyncio.run(load_driver())

    # Parse browser HTML using BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")

    print(soup.prettify())


if __name__ == "__main__":
    main()
