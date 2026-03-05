import requests
import random
import concurrent.futures

import pandas as pd

from models.prospectus import Prospectus
from constants import TEST, PROSPECTUSES_LINK, NUMBER_OF_PROSPECTUSES_TO_PROCESS

random.seed(26)

def process_single_prospectus(doc: Prospectus) -> dict[str, str]:
    """Process a single prospectus and return its data row."""
    doc.process_prospectus()
    print(f"Extracted data for {doc.name}")
    return doc.convert_to_excel_row()

# Step 1: get list page
r = requests.get(
    PROSPECTUSES_LINK, 
    params= {
        "params": "closing_date,name,id,modified_date,url,status",
        "pagesize": 5 if TEST else 1200,
        "pagestart": 3 if TEST else 0
    }, 
    headers={
        "Accept": "application/json"
    })
data = r.json()

prospectuses: list[Prospectus] = []

for item in data["data"]:
        # cast
    prospectus = Prospectus.from_dict(item)
    if prospectus:
        prospectuses.append(prospectus)


print("Found IPO pages:", len(data["data"]))

# Step 3: visit each IPO page and find correct prospectus pdf link

prospectuses = random.sample(prospectuses, min(NUMBER_OF_PROSPECTUSES_TO_PROCESS, len(prospectuses)))

# Process prospectuses in parallel using threads (I/O-bound tasks)
rows = []
with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
    futures = [executor.submit(process_single_prospectus, doc) for doc in prospectuses]
    for future in concurrent.futures.as_completed(futures):
        try:
            row = future.result()
            rows.append(row)
        except Exception as exc:
            print(f"Error processing prospectus: {exc}")

# Build DataFrame from collected rows
df = pd.DataFrame(rows)

# ensure columns are in a stable order if desired
# df = df[["name", "issuer_name", "industry", ...]]

df.to_excel("prospectus_data.xlsx", index=False)


