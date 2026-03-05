import json
from openai import OpenAI

from constants import OPEN_AI_KEY

class OpenAIAPI:
    def __init__(self):
        self.client = OpenAI(api_key=OPEN_AI_KEY)

    def generate_response(self, prompt: str) -> str:
        response = self.client.responses.create(
            model="gpt-5-nano",
            input=prompt,
        )
        return response.output_text.strip()

    def extract_industry(self, text: str) -> str:
        prompt = f"""
        You are given a company prospectus text. Extract only the primary industry or sector 
        the issuer operates in. Return your answer strictly as a string with just the industry name, without any explanation or extra text.
        Do not include any explanation or extra text.

        Relevant Prospectus text:
        {text}

        INDUSTRY:
        """
        content = self.generate_response(prompt)
        return content.strip('"')  # Remove any surrounding quotes if present

    def extract_deal_structure(self, text: str) -> str:
        prompt = f"""
        Extract the structure of the deal from a prospectus text.
        Return a JSON object with the following fields:
        - "issuance_type": e.g., Bond, Equity, Convertible, etc.
        - "tranches": description of any tranches, series, or classes
        - "currency": the currency or currencies of the deal
        - "other_terms": any other material deal terms (optional)

        If a field cannot be determined, set its value to "Unknown".

        Text: {text}
        JSON:
        """
        return self.generate_response(prompt)
    
    def extract_reg_s_or_144a(self, text: str) -> str:
        """
        Determine if the offering is a Regulation S or Rule 144A offering based on the prospectus text.
        Return the answer which can be "Regulation S", "Rule 144A", or "Unknown".
        """
        prompt = f"""
        Analyze the following prospectus text and determine if the offering is a Regulation S or Rule 144A offering.
        Return your answer in text format.
        The value should be "Regulation S", "Rule 144A", or "Unknown" if it cannot be determined.

        Text: {text}

        ANSWER:
        """
        return self.generate_response(prompt)
    
    def extract_issuer_name(self, text: str) -> str:
        """
        Extract the name of the issuer from the prospectus text.
        Return a JSON object with the field "issuer_name". If the issuer name cannot be determined, set it to "Unknown".
        """
        prompt = f"""
        Extract the name of the issuer from the following prospectus text.
        Return your answer in text format.
        The value should be the name of the issuer or "Unknown" if it cannot be determined.

        Text: {text}

        ANSWER:
        """
        return self.generate_response(prompt)

    def extract_legal_adviser_company_vendor(self, text: str) -> str:
        prompt = f"""
        Extract the name of the legal adviser to the Company / Vendor (Singapore Law) from the following prospectus text.
        Return only the legal adviser's name as a single word or phrase. 
        The value should be the name of the legal adviser or "Unknown" if it cannot be determined.

        Text: {text}

        ANSWER:
        """
        return self.generate_response(prompt)
    
    def extract_legal_adviser_underwriters(self, text: str) -> str:
        prompt = f"""
        Extract the name of the legal adviser to Joint Bookrunners / Underwriters (Singapore Law) from the following prospectus text.
        Return only the legal adviser's name as a single word or phrase. 
        The value should be the name of the legal adviser or "Unknown" if it cannot be determined.

        Text: {text}

        ANSWER:
        """
        return self.generate_response(prompt)
    
    def extract_entity_type(self, text: str) -> str:
        prompt = f"""
        Extract the entity type from the following prospectus text. Possible types include:

        Company, REIT, Business Trust, Investment Fund, Limited Partnership (LP), 
        Limited Liability Partnership (LLP), Special Purpose Vehicle (SPV), Trust, 
        Government or Quasi-Government Entity, or other entity types inferred from the text.

        Return only the entity type as a single word or phrase. 
        If it cannot be determined, return "Unknown".

        Text: {text}

        ANSWER:
        """
        return self.generate_response(prompt)
    
    def extract_listing_board(self, text: str) -> str:
        prompt = f"""
        Extract the listing board from the following prospectus text. Possible values include:

        Mainboard, Catalist, SGX-ACE, SGX-GEM, NASDAQ, NYSE, AIM (London), HKEX-Main, HKEX-GEM, or "Unknown" if it cannot be determined.

        Return only the listing board name as a single word or phrase.

        Text: {text}

        ANSWER:
        """
        return self.generate_response(prompt)



open_ai_api = OpenAIAPI()