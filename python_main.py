from proxmint import free_proxies, proxy_urls

proxies = free_proxies(protocol="http", limit=20)

for proxy in proxies:
    print(proxy)

import requests

proxy_ip = "20.235.56.94"
proxy_port = 8080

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
