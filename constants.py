from dotenv import load_dotenv
import os
load_dotenv()

OPEN_AI_KEY = os.getenv("OPEN_AI_KEY")

TEST = False
NUMBER_OF_PROSPECTUSES_TO_PROCESS = 5 # put 10000 to process all
BASE_URL = "https://www.sgx.com"
LIST_PAGE = "/securities/ipo-prospectus"
PROSPECTUSES_LINK = "https://api.sgx.com/ipoprospectus/v1.0/"

PROSPECTUS_KEYWORDS = {
    # 1. Industry that the issuer is in
    "industry": [
        "principal activities",
        "business overview",
        "our business",
        "industry overview",
        "operates in",
        "engaged in",
        "principal business",
        "group operates",
        "industry"
    ],

    # 2. Structure of the deal
    "deal_structure": [
        "structure of the offering",
        "offering",
        "offering statistics",
        "offering price",
        "international placement",
        "public offering",
        "placement shares",
        "cornerstone investors",
        "vendor shares",
        "new shares",
        "sale shares"
    ],

    # 3. Regulation S or Rule 144A offering
    "reg_s_or_144a": [
        "regulation s",
        "rule 144a",
        "reg s",
        "u.s. securities act",
        "united states",
        "offshore transaction",
        "144a"
    ],

    # 4. Name of the issuer
    "issuer_name": [
        "the company",
        "issuer",
        "the group",
        "company name",
        "incorporated as",
        "registered as"
    ],

    # 5. Legal adviser to the Company / Vendor (Singapore Law)
    "legal_adviser_company_vendor": [
        "legal adviser",
        "as to singapore law",
        "company's singapore counsel",
        "vendor's singapore counsel",
        "advised the company",
        "advised the vendor"
    ],

    # 6. Legal adviser to Joint Bookrunners / Underwriters (Singapore Law)
    "legal_adviser_underwriters": [
        "legal adviser",
        "joint bookrunners",
        "underwriters",
        "as to singapore law",
        "advised the joint bookrunners",
        "advised the underwriters"
    ],

    # 7. Entity type: company, REIT, or business trust
    "entity_type": [
        "real estate investment trust",
        "reit",
        "business trust",
        "the company",
        "incorporated as",
        "public company",
        "private company"
    ],

    # 8. Mainboard or Catalist listing
    "listing_board": [
        "mainboard",
        "catalist",
        "listing on sgx",
        "sgx mainboard",
        "sgx catalist"
    ]
}