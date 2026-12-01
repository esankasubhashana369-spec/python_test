# from proxmint import free_proxies, proxy_urls
#
# proxies = free_proxies(protocol="http", limit=20)
#
# for proxy in proxies:
#     print(proxy)

import requests

proxy_ip = "45.55.139.13"
proxy_port = 5533

proxy = f"http://{proxy_ip}:{proxy_port}"

proxies = {
    "http": proxy,
    "https": proxy
}

url = "https://riyasewana.com/"

response = requests.get(
    url,
    proxies=proxies,
    timeout=30
)

print(response.status_code)
print(response.text)
