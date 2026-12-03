import time
import requests
# import cloudscraper
from bs4 import BeautifulSoup
from datetime import datetime
import certifi
import json
from urllib.parse import urljoin
import os
import json
from datetime import datetime, timedelta, timedelta
from datetime import date
import cloudscraper
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
import random
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import undetected_chromedriver as uc

driver = None
version_main = 0
driver_headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"}

session = requests.session()
scraper = cloudscraper.create_scraper()

headers = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "Priority": "u=0, i",
    "Sec-Ch-Ua": "\"Not/A)Brand\";v=\"8\", \"Chromium\";v=\"126\", \"Google Chrome\";v=\"126\"",
    "Sec-Ch-Ua-Arch": "\"x86\"",
    "Sec-Ch-Ua-Bitness": "\"64\"",
    "Sec-Ch-Ua-Full-Version": "\"126.0.6478.127\"",
    "Sec-Ch-Ua-Full-Version-List": "\"Not/A)Brand\";v=\"8.0.0.0\", \"Chromium\";v=\"126.0.6478.127\", \"Google Chrome\";v=\"126.0.6478.127\"",
    "Sec-Ch-Ua-Mobile": "?0",
    "Sec-Ch-Ua-Model": "\"\"",
    "Sec-Ch-Ua-Platform": "\"Windows\"",
    "Sec-Ch-Ua-Platform-Version": "\"15.0.0\"",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
}

cf_headers = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/jxl,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
    "Cache-Control": "max-age=0",
    "Priority": "u=0, i",
    "Sec-Ch-Ua": '"Chromium";v="158", "Not.A/Brand";v="24", "Google Chrome";v="158"',
    "Sec-Ch-Ua-Mobile": "?0",
    "Sec-Ch-Ua-Platform": '"Windows"',
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36",
}

today_date = datetime.today().strftime("%Y-%m-%d")
data = []

all_cars = {}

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

    driver.get("https://riyasewana.com/search/cars/2025-2026/brand-new")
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
        driver_headers["Cookie"] = cookie

        return driver

    raise Exception("⚠️ Driver failed to load Riyasewana or Cloudflare verification did not complete.")

def getSoup_cf_driver(url):
    response = scraper.get(url,headers=driver_headers)
    print(response.status_code, url)
    soup= BeautifulSoup(response.content, 'html.parser')
    return soup

def riyasewana_process():
    try:
        get_initiated_driver()
        current_soup = getSoup_cf_driver("https://riyasewana.com/")
        max_year_tag = current_soup.find("select", attrs={"name": "year_max"}).find_all("option")[1].get_text(strip=True)
    except Exception as e:
        print(f"{e}")
        max_year_tag = str(datetime.now().year - 1)

    try:
        content_urls = [
            f"https://riyasewana.com/search/cars/2023-{max_year_tag}/brand-new",
            f"https://riyasewana.com/search/suvs/2023-{max_year_tag}/brand-new"
        ]

        for content_url in content_urls:
            print(f"Processing: {content_url}")
            get_all_pages(content_url)
    except Exception as e:
        print(f"{e}")

def get_all_pages(content_url):
    current_soup = getSoup_cf_driver(content_url)

    ul_tag = current_soup.find('ul', class_="v-list")
    all_li_tags = ul_tag.find_all("li", class_="v-card") if ul_tag else []

    for sin_ele in all_li_tags:
        extract_vehicle_data(sin_ele)

    pagination_tag = current_soup.find("div", class_="pagination")

    if pagination_tag:
        last_page = pagination_tag.find_all("a")[-2]
        page_number = last_page.get_text(strip=True).replace("...", "")

        for page_num in range(2, int(page_number) + 1):
            page_url = f"{content_url}?page={page_num}"
            current_soup = getSoup_cf_driver(page_url)

            ul_tag = current_soup.find('ul', class_="v-list")
            all_li_tags = ul_tag.find_all("li", class_="v-card") if ul_tag else []

            for sin_ele in all_li_tags:
                extract_vehicle_data(sin_ele)

def extract_vehicle_data(sin_ele):
    try:
        title = sin_ele.find("div", class_="v-card-title").get_text(strip=True)
        price = sin_ele.find("div", class_="v-card-price").get_text(strip=True)

        if price.lower() == "negotiable":
            return

        img_link = sin_ele.find("div", class_="v-card-img").find("img")["src"]
        image = img_link.replace("//riyasewana.com/", "https://riyasewana.com/")

        url = sin_ele.find("div", class_="v-card-img").find("a")["href"]
        id = url.rsplit("/")[-1]


    except Exception as e:
        print(f"{e}")

def main():
    try:
        print("Processing Riyasewana site...")
        riyasewana_process()
    except Exception as e:
        print(f"{e}")



if __name__ == "__main__":
    main()
