from dataclasses import dataclass
from datetime import datetime
from typing import Optional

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
    issuer_type: Optional[str] = None  # Company / REIT / Business Trust
    industry: Optional[str] = None

    # ---- deal structure ----
    deal_structure: Optional[str] = None
    offering_type: Optional[str] = None  # Regulation S / Rule 144A

    # ---- legal advisers ----
    company_legal_adviser_sg: Optional[str] = None
    underwriter_legal_adviser_sg: Optional[str] = None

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
        except:
            print("ERROR: error creating prospectus obj from data:", data)
            return None