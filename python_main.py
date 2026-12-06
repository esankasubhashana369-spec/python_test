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
    global driver

    driver = init_driver()

    driver.get("https://patpat.lk/en/sri-lanka/vehicle/car/all/all/all/new?sort=updated_at&direction=desc&page=1")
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

# def getSoup_cf_driver(url):
#     response = scraper.get(url,headers=driver_headers)
#     print(response.status_code, url)
#     soup= BeautifulSoup(response.content, 'html.parser')
#     return soup

def getSoup_cf_driver(url):
    try:
        driver.get(url)
        time.sleep(2)

        print(driver.current_url, url)

        soup = BeautifulSoup(driver.page_source, "html.parser")
        return soup

    except Exception as e:
        print(f"Driver error: {e}")
        return BeautifulSoup("", "html.parser")


def getSoup(url):
    response = session.get(url,headers=headers)
    soup= BeautifulSoup(response.content, 'html.parser')
    return soup

def getSoup_cf(url):
    response = scraper.get(url,headers=cf_headers)
    soup= BeautifulSoup(response.content, 'html.parser')
    return soup

def getSoup_with_json(url):
    response = session.get(url,headers=headers)
    return response.json()

def cartivate_process():
    page_number = 1
    while True:
        url = f"https://cartivatemotors.lk/wp-admin/admin-ajax.php?action=filter_archive_listing_ajax&queryData=page={page_number}&condition=new&currentTax=condition&currentTerm=new&layoutArchiveListing=grid&columnLayout=4"
        json_content = getSoup_with_json(url)
        json_content = json_content.get("html")
        if not json_content:
            break
        html_content = BeautifulSoup(json_content,"html.parser")
        table_content = html_content.find_all("div",class_="cards-item")
        data_extraction_process(table_content)
        page_number += 1

def data_extraction_process(all_items):
    for sin_item in all_items:
        try:
            title = sin_item.find("h3",class_="tfcl-listing-title").get_text(strip=True)
            image = sin_item.find("div",class_="images").find("img")["src"]
            price = sin_item.find("span",class_="sale_price").get_text(strip=True)
            url = sin_item.find("h3",class_="tfcl-listing-title").find("a")["href"]
            site = "Cartivate"
            id = url.split("listing/")[-1].rstrip("/")
            brand = get_brand_name(title)
            data_append_to_list(id, title, image, price, url, site,brand)
        except Exception as e:
            print(f"{e}")

def get_brand_name(text: str) -> str:
    text = text.lower()

    brands = {
        "toyota": "Toyota",
        "nissan": "Nissan",
        "suzuki": "Suzuki",
        "honda": "Honda",
        "mazda": "Mazda",
        "mitsubishi": "Mitsubishi",
        "hyundai": "Hyundai",
        "kia": "KIA",
        "ford": "Ford",
        "bmw": "BMW",
        "benz": "Mercedes-Benz",
        "mercedes": "Mercedes-Benz",
        "audi": "Audi",
        "volkswagen": "Volkswagen",
        "vw": "VW",
        "tesla": "Tesla",
        "daihatsu": "Daihatsu",
        "perodua": "Perodua",
    }

    for key, value in brands.items():
        if key in text:
            return value

    return "Other"

def format_price(price):
    price = str(price).strip()
    price = re.sub(r'^(LKR|Rs\.?)\s*', '', price, flags=re.I)
    return f"Rs. {price}" if price else ""

def data_append_to_list(id,title,image,price,url,site, brand = "Other"):
    data.append({
        "id":id,
        "title": title,
        "image": image,
        "price": format_price(price),
        "url": url,
        "site": site,
        "date": today_date,
        "brand": brand,
    })

    print("id :",id)
    print("title :", title)
    print("image :", image)
    print("price :", price)
    print("url :", url)
    print("site :", site)
    print("date :", today_date)
    print("brand :", brand)
    print()

def autodirect_process():
    url = f"https://api.autodirect.lk/api/vehicle/find?offset=0&limit=500"
    json_content = getSoup_with_json(url)
    all_items  = json_content.get("data")

    for sin in all_items:
        try:
            id = str(sin["id"])
            title = f"{sin["make"]} {sin["model"]} {sin["variant"]} {sin["yom"]}"
            image = sin["photoUrl"]

            pre_price = sin["price"]
            price_value = float(pre_price) * 1_000_000
            price = f"LKR {price_value:,.0f}"

            url = f"https://www.autodirect.lk/cardetails/{sin["make"]}-{sin["model"]}-id-{sin["id"]}"
            site = "Autodirect"
            brand = get_brand_name(title)
            data_append_to_list(id, title, image, price, url, site,brand)
        except Exception as e:
            print(f"{e}")

def suzuki_process():
    url = "https://www.suzuki.lk/vehicles/"
    first_soup = getSoup(url)
    table_content = first_soup.find("div",class_="elementor-element-5796001")
    all_items = table_content.find_all("span", string = re.compile(r"Explore More"))

    for sin_item in all_items:
        try:
            url = sin_item.find_parent("a",class_="elementor-button-link")["href"]
            title = sin_item.find_previous("span", class_="elementor-heading-title elementor-size-default").get_text()
            car_details = getSoup(url)
            price_tag = car_details.find("p", string = lambda text: text and "Mn" in text)
            price_text = price_tag.get_text(strip=True)
            match = re.search(r"(\d+(\.\d+)?)\s*Mn", price_text)
            pre_price = float(match.group(1))
            price_value = float(pre_price) * 1_000_000
            price = f"LKR {price_value:,.0f}"

            image = sin_item.find_previous("img",attrs={"height":"180"})["src"]
            id = f"suzuki-id-{url.split("/")[-2]}"
            site = "Suzuki"
            brand = "Suzuki"

            data_append_to_list(id, title, image, price, url, site, brand)

        except Exception as e:
            print(f"{e}")

def nissan_process():
    mag_url = "https://www.nissanlk.com/nissan-magnite/"
    first_soup = getSoup(mag_url)
    all_items = first_soup.find("div",class_="elementor-element-58aecd1").find_all("div",class_="elementor-image-box-content")
    for sin_item in all_items:
        try:
            title = sin_item.find("h3",class_="elementor-image-box-title").get_text()
            price = sin_item.find("p",class_="elementor-image-box-description").get_text()
            url = mag_url
            site = "Nissan"
            brand = "Nissan"
            id = f"nissan-id-{title}"

            try:
                pre_image_tag = first_soup.find("h2", string=lambda text: text and "ONE CAR. ONE WORLD." in text)
                image = pre_image_tag.find_next("img")["src"]
            except Exception as e:
                image = "https://www.nissanlk.com/wp-content/uploads/front-left-side-47.jpg"

            data_append_to_list(id, title, image, price, url, site, brand)
        except Exception as e:
            print(f"{e}")

def perodua_process():
    main_url = "https://www.peroduasl.lk/"
    json_url = "https://api.perodua.candyfactorylk.com/api/vehicle"
    price_json = getSoup_with_json(json_url)

    soup = getSoup(main_url)

    all_items = soup.find_all("div",class_="vehicle")

    for sin_ele in all_items:
        try:
            link_tag = sin_ele.find("a")
            if link_tag:
                title = sin_ele.a["title"].replace(" Details","")
                id = f"perodua-id-{link_tag["href"].replace("/", "")}"
                url = urljoin(main_url, link_tag["href"])
                site = "Perodua"
                brand = "Perodua"

                car_details = getSoup(url)
                pre_image = car_details.find("div", class_="vehicle-color-list-item-wrap").find("img")
                image = urljoin(main_url, pre_image["src"])
                price = get_price(price_json,link_tag["href"])

                data_append_to_list(id, title, image, price, url, site, brand)
        except Exception as e:
            print(f"{e}")

def autostream_process():
    url = "https://backend.autostream.lk/listings?condition=new&status=approved"
    base_url = "https://www.autostream.lk/listing/"

    current_soup = getSoup_with_json(url)
    for sin in current_soup:
        price = sin["price"]
        if float(price) == 0:
            continue
        if price != 0:
            title = sin["title"]
            id = f"autostream-id-{sin["id"]}"
            url = f"{base_url}{sin["id"]}/{sin["make"].lower().replace(" ","-")}-{sin["model"].lower().replace(" ","-")}"
            site = "Auto Stream"
            brand = get_brand_name(title)
            image = sin["imageUrls"][0] if sin["imageUrls"] else ""
            price = f"LKR {float(price):,.0f}"

            data_append_to_list(id, title, image, price, url, site, brand)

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

        brand = get_brand_name(title)
        site = "Riyasewana"

        data_append_to_list(id, title, image, price, url, site, brand)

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

def riyasewana_process():
    global driver
    try:
        driver = get_initiated_driver()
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

def extract_ikman_vehicle_data(all_items):
    for sin in all_items:
        try:
            title = sin.find("h2").get_text(strip=True)
            price = sin.find("div", class_="price--3SnqI").find("span").get_text(strip=True)

            image = sin.find("a").find("img")["src"]

            car_link = sin.find("a", class_="card-link--3ssYv")["href"]
            url = f"https://ikman.lk{car_link}"
            id = url.rsplit("/")[-1]

            brand = get_brand_name(title)
            site = "Ikman"

            data_append_to_list(id, title, image, price, url, site, brand)
        except Exception as e:
            print(f"{e}")

def process_car(page_num):
    content_url = f"https://ikman.lk/en/ads/sri-lanka/cars?sort=date&order=desc&buy_now=0&urgent=0&page={page_num}&numeric.model_year.minimum=2024&numeric.model_year.maximum=2027&enum.condition=new"
    current_soup = getSoup_cf(content_url)

    ul_tag = current_soup.find('ul', class_="list--3NxGO")
    all_li_tags = ul_tag.find_all("li", class_="normal--2QYVk gtm-normal-ad") if ul_tag else []

    all_cars[page_num] = all_li_tags

def ikman_process():
    try:
        content_url = "https://ikman.lk/en/ads/sri-lanka/cars?sort=date&order=desc&buy_now=0&urgent=0&page=1&numeric.model_year.minimum=2024&numeric.model_year.maximum=2027&enum.condition=new"
        current_soup = getSoup_cf(content_url)

        span_tag_text = current_soup.find("span", class_="ads-count-text--1UYy_").get_text(strip=True)
        total_ads = int(re.search(r'of ([\d,]+) ads', span_tag_text).group(1).replace(',', ''))

        total_pages = (total_ads + 24) // 25
        total_pages = total_pages // 2

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(process_car, page) for page in range(1, total_pages + 1)]

            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as error:
                    print(f"Thread error: {error}")

        all_li_tags = [
            li
            for page in sorted(all_cars)
            for li in all_cars[page]
        ]

        extract_ikman_vehicle_data(all_li_tags)

    except Exception as e:
        print(e)


def get_price(json_data,href_tag):
    slug = href_tag.split("/")[-1]

    for item in json_data:
        if item.get("slug") == slug:
            return item.get("price")
    return None

def patpat_process():
    global driver
    try:
        if driver is None:
            driver = get_initiated_driver()

        url = "https://patpat.lk/en/sri-lanka/vehicle/car/all/all/all/new?sort=updated_at&direction=desc&page=1"

        current_soup = getSoup_cf_driver(url)

        print(current_soup)

        div_tag = current_soup.find("div", class_="w-full h-full flex flex-col mb-[2rem] md:mb-[1.2rem]")
        all_item = div_tag.find_all("div", class_="block mb-[1.2rem] sm:mb-0 md:mb-[1rem]")

        for sin in all_item:
            try:
                title_tag = sin.find("h2")
                title = title_tag.get_text(strip=True)
                next_div_tag = title_tag.find_next_sibling("div")
                span_tag = next_div_tag.find("span").get_text(strip=True)
                if not "rs" in span_tag.lower():
                    continue
                price = span_tag

                a_div_tag = sin.find("div", class_="w-full h-full")
                image = a_div_tag.find("img")["src"]
                url = a_div_tag.find_parent("a")["href"]
                id = url.rsplit("/")[-1]

                brand = get_brand_name(title)
                site = "Patpat"

                data_append_to_list(id, title, image, price, url, site, brand)
            except Exception as error:
                print(f"{error}")
    except Exception as e:
        print(f"{e}")

    finally:
        if driver:
            driver.quit()
            driver = None
            print("Chrome driver closed.")


def load_existing_data(file_path):
    today = date.today().isoformat()

    if not os.path.exists(file_path):
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        return []

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned_data = []

    for item in data:
        if item.get("date") == today:
            cleaned_data.append(item)
        else:
            cleaned_data.append({
                "id": item.get("id"),
                "price": item.get("price"),
                "date": item.get("date")
            })

    return cleaned_data

def filter_last_100_days(data):
    today = datetime.today().date()
    limit_date = today - timedelta(days=50)

    filtered = [
        item for item in data
        if datetime.strptime(item["date"], "%Y-%m-%d").date() >= limit_date
    ]

    return filtered

def remove_duplicates_by_id_date(data_list):
    unique_map = {}

    for item in data_list:
        key = f"{item.get('id')}_{item.get('date')}"
        unique_map[key] = item

    return list(unique_map.values())

def remove_old_missing_ids(existing_data, today_data):
    today_ids = {item.get("id") for item in today_data}

    return [
        item for item in existing_data
        if item.get("id") in today_ids
    ]

def main():
    try:
        file_path = f"src/data/vehicles.json"

        existing_data = load_existing_data(file_path)

        # try:
        #     print("Processing Autostream site...")
        #     autostream_process()
        # except Exception as e:
        #     print(f"{e}")
        #
        # try:
        #     print("Processing Riyasewana site...")
        #     riyasewana_process()
        # except Exception as e:
        #     print(f"{e}")

        try:
            print("Processing Patpat site...")
            patpat_process()
        except Exception as e:
            print(f"{e}")

        # try:
        #     print("Processing ikman site...")
        #     ikman_process()
        # except Exception as e:
        #     print(f"{e}")
        #
        # try:
        #     print("Processing Cartivate site...")
        #     cartivate_process()
        # except Exception as e:
        #     print(f"{e}")
        #
        # try:
        #     print("Processing Autodirect site...")
        #     autodirect_process()
        # except Exception as e:
        #     print(f"{e}")
        #
        # try:
        #     print("Processing Suzuki site...")
        #     suzuki_process()
        # except Exception as e:
        #     print(f"{e}")
        #
        # try:
        #     print("Processing Nissan site...")
        #     nissan_process()
        # except Exception as e:
        #     print(f"{e}")
        #
        # try:
        #     print("Processing Peradua site...")
        #     perodua_process()
        # except Exception as e:
        #     print(f"{e}")

        random.shuffle(data)

        existing_data = remove_old_missing_ids(existing_data, data)

        merged_data = existing_data + data

        merged_data = remove_duplicates_by_id_date(merged_data)

        merged_data = filter_last_100_days(merged_data)

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(merged_data, file, ensure_ascii=False, indent=4)

    except Exception as e:
        print(f"{e}")

if __name__ == "__main__":
    main()
