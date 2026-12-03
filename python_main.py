from bs4 import BeautifulSoup
import time
import re

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import undetected_chromedriver as uc

import cloudscraper

url = "https://patpat.lk/en/sri-lanka/vehicle/car/all/all/all/new?sort=updated_at&direction=desc&page=1"

driver = None
version_main = 0
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"}

session = cloudscraper.create_scraper()

def get_user_agent():
    driver = None
    try:
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-software-rasterizer')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-infobars')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-popup-blocking')

        driver = webdriver.Chrome(options=options)
        driver.get("https://www.example.com")

        user_agent = driver.execute_script("return navigator.userAgent;")
        return user_agent.replace("Headless", "")

    except Exception as error:
        message = "⚠️ Selenium driver issue detected"
        print(f"{message} - {error}")

    finally:
        if driver:
            driver.quit()

def get_options():
    user_agent = get_user_agent()
    headers["User-Agent"] = user_agent
    chrome_version = re.search(r"Chrome/(\d+)", user_agent).group(1)

    options = uc.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--disable-software-rasterizer')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-infobars')
    options.add_argument('--disable-extensions')
    options.add_argument('--disable-popup-blocking')
    options.add_argument('--window-size=1920,1080')
    options.add_argument(f'--user-agent={user_agent}')
    return options

def init_driver():
    print("⚙️ Driver is initializing...")

    for attempt in range(10):
        try:
            driver = uc.Chrome(options=get_options(),version_main=version_main)
            return driver

        except Exception as e:
            print(f"UC error - {e}")
            current_match = re.search(r"Current browser version is (\d+)", str(e))
            support_match = re.search(r"supports Chrome version (\d+)", str(e))

            driver = None

            for match in (current_match, support_match):
                if match:
                    retry_version = int(match.group(1))
                    try:
                        print(f"Retrying with Chrome version: {retry_version}")
                        driver = uc.Chrome(options=get_options(), version_main=retry_version)
                        return driver
                    except Exception:
                        pass

            if not driver:
                raise Exception("⚠️ Failed to initialize Chrome driver")

def get_initiated_driver():
    driver = init_driver()

    driver.get(url)
    print("⏳ Driver is loading...")
    time.sleep(2)

    for _ in range(12):
        title = driver.title.lower()
        page_source = driver.page_source.lower()

        cloudflare = any(text in title or text in page_source for text in [
            "just a moment",
            "attention required",
            "verify you are human",
            "checking your browser"
        ])

        if cloudflare:
            print("⏳ Waiting for Cloudflare verification...")
            time.sleep(5)
            continue

        cookies = driver.get_cookies()
        cookie =  "; ".join(f"{cookie['name']}={cookie['value']}" for cookie in cookies)
        headers["Cookie"] = cookie

        return driver

    raise Exception("⚠️ Driver failed to load ScienceDirect or Cloudflare verification did not complete.")

def get_soup(url):
    response = session.get(url,headers=headers)
    print(f"Status code: {response.status_code}")
    soup= BeautifulSoup(response.content, 'html.parser')
    return soup

try:
    driver = get_initiated_driver()
    content = driver.page_source
    driver_soup = BeautifulSoup(content, 'html.parser')

    print("================= Driver Content =======================")
    print(driver_soup)

    print("================= Request Content =======================")
    request_soup = get_soup(url)
    print(request_soup)
except Exception as error:
    print(f"{error}")
finally:
    if driver:
        driver.quit()
        print("✅ Driver closed successfully")
