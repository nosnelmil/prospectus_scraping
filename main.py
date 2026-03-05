import requests
import random
from bs4 import BeautifulSoup
from urllib.parse import urljoin

from models.prospectus import Prospectus
from typing import cast


TEST = True
BASE_URL = "https://www.sgx.com"
LIST_PAGE = "/securities/ipo-prospectus"

random.seed(26)

# Step 1: get list page
url = "https://api.sgx.com/ipoprospectus/v1.0/"

params = {
    "params": "closing_date,name,id,modified_date,url,status",
    "pagesize": 10 if TEST else 1200,
    "pagestart": 3 if TEST else 0
}

headers = {
    "Accept": "application/json"
}

r = requests.get(url, params=params, headers=headers)
data = r.json()

prospectuses: list[Prospectus] = []

for item in data["data"]:
        # cast
    prospectus = Prospectus.from_dict(item)
    if prospectus:
        prospectuses.append(prospectus)


print("Found IPO pages:", len(data["data"]))

# Step 3: visit each IPO page and find correct prospectus pdf link

prospectuses = random.sample(prospectuses, min(3, len(prospectuses)))

for doc in prospectuses:
    print("PROCESSING: ", doc.name)
    res = requests.get(doc.doc_links_url)
    s = BeautifulSoup(res.text, "html.parser")

    pdf_link = ""

    for a in s.find_all("a", class_="announcement-attachment"):
        temp = urljoin(BASE_URL, a["href"])
        if "prospectus" in a["href"].lower():
            pdf_link = temp
            break
        if "final" in a["href"].lower():
            pdf_link = temp
        elif not pdf_link:
            pdf_link = temp
    if not pdf_link:
        print(f"WARNING: No suitable prospectus link found for {doc.name}")

    doc.pdf_link = pdf_link


