import cloudscraper
from bs4 import BeautifulSoup
import re
import os

out_path='Out'
if not os.path.exists(out_path):
    os.makedirs(out_path)
out_folder=os.path.join(out_path,'New.pdf')

scraper = cloudscraper.create_scraper()

def new_function(firstUrl):
    headers = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/jxl,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
        "Cache-Control": "max-age=0",
        "Cookie": (
            "_ga=GA1.1.949182320.1796304856; "
            "_fbp=fb.1.1796304856377.818008002867513782; "
            "cf_clearance=ClbZkN_08B8dMiHHDwk7EaDOt3X9GFNePM0Oi0BwSMEKNEgdim3mi-9EjTe9lgCD0_DIZg8kXOqNf5jxA9Rr6Biv9kIBW9D27MQ5wBH3sBPRp5hsjaGxC5E5_Kp6ELsJxhKo0pbZIqCMnmLyq44mGO-ipx0u6hkTuh75j2QFVXXU3-ToG1kInyDrrDsX4gbNxJz0Ykwk6wkzJFeO35iYIsyM2B4gwWDTZ8VyrKxuAhu-ojChCECpgVRejij1z0rmR4iX58ooilmqpen4rRS3i6JbMhZmvxSCJNzkZWx99az0oUQX; "
            "aws-waf-token=2ce12fc1-0404-43f7-9d3e-2ad7acfbf8f4:BgoAdiVp4iwGAgAA:XBb4miWScbF9cYjN0RwT0Jk4fmZ0CGOBDceZENFauZON+WJdWeTjTTry9UMpKPbSxDUAPG+3s2LsSA9Jn+aJqn5LKIm3fNzsC7Nz0/0JslatXnTMt3r+GHTr37Ne9uqLen4DDnUYKdROq36eFFSiauX7Q5NmyMOpm2a2UeSlxrnxSJVhmr5NSUyVPKeDFH0rPHfyN+GWhRnKesjtjs2ma7zK+YW0TIVhWxRaOrsi3kfEYf8vzrFVerDLQii91NYBncoZl0sPTEUACz7S1gvinOusEZh/PThncc6tzVUCfu5QR3gfWmX8iHqznyN1Wj2G8UNuPhmb//FJEnBj8oA0LjdMMoGc9Rtr2iYTjPaN7DjEO8VarU20Qdg4oLdfbpI=; "
            "patpat_session=eyJpdiI6IklxTUwwK25nQ2NrRUhseEdjampNd0E9PSIsInZhbHVlIjoiNG9JZWgxTU1Mbyt5ZjhTM2R5VHZkWmpyTm81d0RybUkzdGt0N0hNVkFWMUFVUGNuRXpmMW1kU3JkSjJrQXYreC9VS01vWjFRVXQ0czAwZjFFVXVkQkt0ZjhOSWZPYTVVNmQwYWl1UFBqa0xhM3o1TTU0Z1FoTWI3Q1ZVeHZHMUgiLCJtYWMiOiJhYmZmNGIzMDYwNjQxNjlkZThiODViMjUyZDliMmU3M2Y0OTAyN2EwNThhYjI1YjlkZTFhMjMzOGNmYjU1NDMzIiwidGFnIjoiIn0%3D; "
            "_gcl_au=1.1.346281237.1796304854; "
            "_ga_F2VEVRDP2B=GS2.1.s1796573281$o3$g0$t1796573281$j60$l0$h0; "
            "_clck=1w51qpz%5E2%5Egbr%5E0%5E2528; "
            'g_state={"i_l":0,"i_ll":1796573283421,"i_b":"fOX4VFZutfTi6V4vW+CQKQfilrV3jTQxFdYz/gyhPUc","i_e":{"enable_itp_optimization":24},"i_et":1796573283421}; '
            "_clsk=1irzo3e%5E1796573284424%5E1%5E1%5En.clarity.ms%2Fcollect"
        ),
        "Priority": "u=0, i",
        "Referer": "https://patpat.lk/en/sri-lanka/vehicle/car/all/all/all/new?sort=updated_at&direction=desc&page=1",
        "Sec-Ch-Ua": '"Chromium";v="158", "Not.A/Brand";v="24", "Google Chrome";v="158"',
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": '"Windows"',
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "same-origin",
        "Sec-Fetch-User": "?1",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36",
    }


    response = scraper.get(firstUrl, headers=headers)
    print(response.status_code)
    print(BeautifulSoup(response.content, 'html.parser'))

new_function("https://patpat.lk/en/sri-lanka/vehicle/car/all/all/all/new?sort=updated_at&direction=desc&page=1")

# response=scraper.get("https://jdmlm.ub.ac.id/index.php/jdmlm/issue/archive",headers=headers1)
# soup = BeautifulSoup(response.content, 'html.parser')
# print(soup)


# pdf_link="https://journals.physiology.org/doi/pdf/10.1152/ajpcell.00289.2024?download=true"
# pdf_content = scraper.get(pdf_link,headers=headers3).content
# with open(out_folder, 'wb') as file:
#     file.write(pdf_content)


