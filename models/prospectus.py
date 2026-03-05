from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from concurrent.futures import ThreadPoolExecutor
import requests
import os
import io

import PyPDF2

from urllib.parse import urljoin
from bs4 import BeautifulSoup

from constants import PROSPECTUS_KEYWORDS, TEST
from db import DB
from utils import chunk_text
from open_ai_api import open_ai_api

@dataclass
class Prospectus:
    # ---- SGX metadata ----
    id: str
    name: str
    doc_links_url: str
    status: str
    modified_date: datetime
    closing_date: Optional[str] = None
    pdf_link: Optional[str] = None

    # ---- issuer information ----
    issuer_name: Optional[str] = None
    entity_type: Optional[str] = None
    industry: Optional[str] = None

    # ---- deal structure ----
    deal_structure: Optional[str] = None
    offering_type: Optional[str] = None  # Regulation S / Rule 144A

    # ---- legal advisers ----
    legal_adviser_company_vendor: Optional[str] = None
    legal_adviser_underwriters: Optional[str] = None

    # ---- listing details ----
    listing_board: Optional[str] = None  # Mainboard / Catalist

    @classmethod
    def from_dict(cls, data: dict):
        try:
            return cls(
                id=data["id"],
                name=data["name"],
                doc_links_url=data["url"],
                status=data["status"],
                modified_date=datetime.strptime(
                    data["modified_date"], "%m/%d/%Y %I:%M:%S %p"
                ),
                closing_date=data.get("closing_date"),
            )
        except Exception as error:
            print("ERROR: error creating prospectus obj from data:", data, error)
            return None

    def __post_init__(self):
        """Initialize instance-specific collection after dataclass fields are set."""
        collection_key = self.name.replace(" ", "_").lower()
        self.collection = DB(collection_key)

    def process_prospectus(self):
        self.fetch_pdf_link()
        self.fetch_content()
        
        # Run all extraction methods in parallel (I/O-bound: DB queries and API calls)
        extraction_methods = [
            self.fetch_industry,
            self.extract_deal_structure,
            self.extract_reg_s_or_144a,
            self.extract_issuer_name,
            self.extract_legal_adviser_company_vendor,
            self.extract_legal_adviser_underwriter,
            self.extract_entity_type,
        ]
        
        with ThreadPoolExecutor(max_workers=7) as executor:
            futures = [executor.submit(method) for method in extraction_methods]
            for future in futures:
                try:
                    future.result()
                except Exception as e:
                    print(f"Error during extraction: {e}")

    def fetch_pdf_link(self):
        res = requests.get(self.doc_links_url)
        s = BeautifulSoup(res.text, "html.parser")
        pdf_link = ""
        for a in s.find_all("a", class_="announcement-attachment"):
            temp = urljoin("https://links.sgx.com/FileOpen", a["href"])
            if "prospectus" in a["href"].lower():
                pdf_link = temp
                break
            if "final" in a["href"].lower():
                pdf_link = temp
            elif not pdf_link:
                pdf_link = temp
        if not pdf_link:
            print(f"WARNING: No suitable prospectus link found for {self.name}")

        self.pdf_link = pdf_link
    
    def fetch_content(self):
        # fetch propectus pdf and store to vector db for retrieval later
        if not self.pdf_link:
            print("WARNING: No pdf link for ", self.name)
        print(self.pdf_link)

        os.makedirs("prospectuses", exist_ok=True)

        headers = {
            "User-Agent": "Mozilla/5.0",
            "Referer": "https://www.sgx.com/securities/ipo-prospectus"
        }
        filename = self.pdf_link.split("/")[-1]
        r = requests.get(self.pdf_link, headers)
        
        pdf_file_name = f"prospectuses/{filename}" + ("" if filename.endswith(".pdf") else ".pdf")
        if not r.content:
            print("WARNING: no content found after get request to:", self.pdf_link)
            return

        # write the raw PDF bytes to disk (for archival purposes)
        with open(pdf_file_name, "wb") as f:
            f.write(r.content)

        # try to extract text from the PDF bytes and store that instead
        text = ""
        try:
            buffer = io.BytesIO(r.content)
            reader = PyPDF2.PdfReader(buffer)
        except Exception as ex:
            print("ERROR: failed to open PDF for text extraction", ex)
            return
        
        # iterate through pages and join text
        all_chunks = []
        for i, page in enumerate(reader.pages):
            if TEST:
                if i >=50:
                    print(f"TEST MODE: stopping after 50 pages for {self.name}")
                    break
            if i % 10 == 0:
                print(f"[{self.name}] processing page: {i+1}/{len(reader.pages)}")
            page_text = page.extract_text()
            if page_text:
                chunks = chunk_text(page_text)
                for j, chunk in enumerate(chunks):
                    all_chunks.append((chunk, f"{str(i)}.{str(j)}"))
        
        # parallelize storing using threading (I/O-bound)
        def store_chunk(args):
            chunk, chunk_id = args
            self.collection.store_content(chunk, chunk_id)
        
        with ThreadPoolExecutor() as executor:
            executor.map(store_chunk, all_chunks)

        if isinstance(reader.stream, io.IOBase):
            reader.stream.close()

    def fetch_industry(self):
        keywords = PROSPECTUS_KEYWORDS["industry"]
        related_texts = self.collection.query(keywords)
        if not related_texts["documents"] or not related_texts["documents"][0]:
            print(f"WARNING: No related texts found for {self.name}")
            self.industry = "Unknown"

        self.industry = open_ai_api.extract_industry("\n\n".join(related_texts["documents"][0]))
    
    def extract_deal_structure(self) -> str:
        keywords = PROSPECTUS_KEYWORDS["deal_structure"]
        related_texts = self.collection.query(keywords, 10)
        if not related_texts["documents"] or not related_texts["documents"][0]:
            print(f"WARNING: No related texts found for {self.name}")
            self.deal_structure = "Unknown"
        self.deal_structure = open_ai_api.extract_deal_structure("\n\n".join(related_texts["documents"][0]))

        
    def extract_reg_s_or_144a(self) -> str:
        keywords = PROSPECTUS_KEYWORDS["reg_s_or_144a"]
        related_texts = self.collection.query(keywords)
        if not related_texts["documents"] or not related_texts["documents"][0]:
            print(f"WARNING: No related texts found for {self.name}")
            self.offering_type = "Unknown"
        self.offering_type = open_ai_api.extract_reg_s_or_144a("\n\n".join(related_texts["documents"][0]))
    
    def extract_issuer_name(self) -> str:
        keywords = PROSPECTUS_KEYWORDS["issuer_name"]
        related_texts = self.collection.query(keywords)
        if not related_texts["documents"] or not related_texts["documents"][0]:
            print(f"WARNING: No related texts found for {self.name}")
            self.issuer_name = "Unknown"
        self.issuer_name = open_ai_api.extract_issuer_name("\n\n".join(related_texts["documents"][0]))

    def extract_legal_adviser_company_vendor(self) -> str:
        keywords = PROSPECTUS_KEYWORDS["legal_adviser_company_vendor"]
        related_texts = self.collection.query(keywords)
        if not related_texts["documents"] or not related_texts["documents"][0]:
            print(f"WARNING: No related texts found for {self.name}")
            self.legal_adviser_company_vendor = "Unknown"
        self.legal_adviser_company_vendor = open_ai_api.extract_legal_adviser_company_vendor("\n\n".join(related_texts["documents"][0]))

    def extract_legal_adviser_underwriter(self) -> str:
        keywords = PROSPECTUS_KEYWORDS["legal_adviser_underwriters"]
        related_texts = self.collection.query(keywords)
        if not related_texts["documents"] or not related_texts["documents"][0]:
            print(f"WARNING: No related texts found for {self.name}")
            self.legal_adviser_underwriters = "Unknown"
        self.legal_adviser_underwriters = open_ai_api.extract_legal_adviser_underwriters("\n\n".join(related_texts["documents"][0]))

    def extract_entity_type(self) -> str:
        keywords = PROSPECTUS_KEYWORDS["entity_type"]
        related_texts = self.collection.query(keywords)
        if not related_texts["documents"] or not related_texts["documents"][0]:
            print(f"WARNING: No related texts found for {self.name}")
            self.issuer_type = "Unknown"
        self.entity_type = open_ai_api.extract_entity_type("\n\n".join(related_texts["documents"][0]))
    
    def convert_to_excel_row(self) -> dict[str, str]:
        """Return a mapping suitable for constructing a DataFrame row.

        Using a dict lets pandas infer column names automatically and
        avoids accidentally transposing the data.
        """
        return {
            "name": self.name,
            "issuer_name": self.issuer_name or "Unknown",
            "industry": self.industry or "Unknown",
            "deal_structure": self.deal_structure or "Unknown",
            "offering_type": self.offering_type or "Unknown",
            "legal_adviser_company_vendor": self.legal_adviser_company_vendor or "Unknown",
            "legal_adviser_underwriters": self.legal_adviser_underwriters or "Unknown",
            "entity_type": self.entity_type or "Unknown",
            "pdf_link": self.pdf_link or "Unknown",
        }