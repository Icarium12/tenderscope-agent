import os
from datetime import date

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field, field_validator

load_dotenv()

class Tender(BaseModel):
    title: str
    buyer: str | None = Field(
        description="Organisation issuing the tender. If several act as a group, give the "
                    "lead member (e.g. mandataire) that invites the bids."
    )
    country: str | None = Field(description="Short English name, e.g. Benin")
    deadline: date | None = Field(description="Submission deadline")
    budget: str | None = Field(description="Amount with currency, as written")
    requirements: list[str] = Field(
    description="Everything a bidder must have, submit or pay to take part, "
                "including eligibility, registration level, documents, "
                "submission format (e.g. sealed envelope), bid security, fees, "
                "and any terms or schedules the bid must comply with, even if only "
                "referred to by name. Not the goods or services being bought. "
                "Use an empty list if none are stated."
    )
    contract_terms: list [str] = Field(
        description="Obligations that apply only after winning, such as delivery, "
                    "performance security, penalties, payment, advance payment, tax "
                    "deductions, fixed or adjustable prices, subcontracting and insurance. "
                    "Use an empty list if none are stated."
    )
    @field_validator("requirements", "contract_terms", mode="before")
    @classmethod
    def none_to_list(cls, value):
        return value or []

llm = ChatGroq(model=os.environ["GROQ_MODEL"], temperature=0, max_retries=5)
extractor = llm.with_structured_output(Tender, method="json_schema")

def extract_tender(text: str) -> Tender:
    return extractor.invoke([
        ("system", "Extract tender details. Use only what the text states. "
                  "If something is missing, return null. Never guess. "
                  "Write in the language of the document."),
        ("human", text),
    ])


SAMPLE = """
The Ministry of Digital Economy of Benin invites bids for the supply and
installation of 200 laptops for public schools. Bids close on 15 January 2027.
Bidders must be registered companies with at least 3 years of experience
and must provide a tax clearance certificate.
"""

if __name__ == "__main__":
    print(extract_tender(SAMPLE).model_dump_json(indent=2))