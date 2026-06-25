from crewai import Agent, Task, Crew, TaskOutput
from langchain_openai import ChatOpenAI
from crewai.tools import tool
from pydantic import BaseModel, Field
from typing import List, Optional
from pydantic import BaseModel, Field
import json
from typing import List, Dict,Optional, Tuple, Union, Any
import config


print(config.OPENAI_API_KEY)

if not config.OPENAI_API_KEY:
    raise ValueError("La clé API n'est pas définie.")

def validate_json_output(result: TaskOutput) -> Tuple[bool, Any]:
    """Validate and parse JSON output."""
    try:
        # Try to parse as JSON
        data = json.loads(result.raw)
        return (True, data)
    except json.JSONDecodeError as e:
        return (False, "Invalid JSON format")

class LineItem(BaseModel):
    itemName: str = Field(..., description="Name of the item/product")
    itemDescription: Optional[str] = Field(None, description="Detailed description of the item")

    unitPriceBeforeTax: float = Field(..., description="Price per unit before tax")
    lineTotalBeforeTax: float = Field(..., description="Total price for this item before tax")
    lineTotalTax: float = Field(..., description="Tax amount for this line item")
    lineTotalAfterTax: float = Field(..., description="Total price for this item after tax")
    itemCategory: Optional[str] = Field(None, description="Category or type of the item")
    servicePeriodStart: Optional[str] = Field(None, description="Start date of service period")
    servicePeriodEnd: Optional[str] = Field(None, description="End date of service period")
    serviceClientPersonFullName: Optional[str] = Field(None, description="Full name of the person receiving the service")
    serviceClientPersonIdentifier: Optional[str] = Field(None, description="ID of the person receiving the service")
    keywords: Optional[List[str]] = Field(None, description="Relevant tags for this line item")

class Invoice(BaseModel):
    invoiceNumber: str = Field(..., description="Unique identifier for the invoice")
    invoiceDate: str = Field(..., description="Date the invoice was issued")
    vendorName: str = Field(..., description="Name of the vendor/supplier")
    paymentMethod: Optional[str] = Field(None, description="Method used for payment")
    currency: str = Field(..., description="Currency used for the invoice")
    department: Optional[str] = Field(None, description="Department or cost center")
    projectCode: Optional[str] = Field(None, description="Project code for expense tracking")
    totalAmountBeforeTax: float = Field(..., description="Invoice subtotal before tax")
    taxAmount: float = Field(..., description="Total tax amount")
    discountAmount: Optional[float] = Field(0, description="Discount applied to the invoice")
    totalAmountAfterTax: float = Field(..., description="Final total including tax and discount")
    lineItems: List[LineItem] = Field(..., description="List of individual line items")




# 2. Modèle GPT-4 via LangChain
llm = ChatOpenAI(model_name=config.OPENAI_MODEL_NAME, temperature=config.OPENAI_TEMPERATURE)  # Utiliser les variables du fichier config.py


# 1. Definir un Agent spécialisé dans l'extraction de données de facture
invoice_extractor = Agent(
    role="Expert en analyse de factures comptables",
    goal="Ton objectif est de produire des tableaux de résultats clairs, normalisés et immédiatement exploitables.",
    backstory=(
    "Tu es un expert reconnu en comptabilité et en traitement de factures. "
    "Tu sais extraire des données de textes semi-structurés en respectant des règles de présentation précises. "
    "Tu es méthodique, tu ne fais aucune erreur d'extraction, tu sais faire des additions simples si nécessaire, "
),
    verbose=config.VERBOSE,  # Utiliser la variable VERBOSE du fichier config.py
    llm=llm,
)

extraction_task = Task(
    description="""
    ## Task
Extract information from the provided invoice document and structure it according to the specified JSON schema.
  "{texte_facture}"
""",
    expected_output="""

    ## Instructions
1. Analyze the invoice document thoroughly to identify all relevant information
2. Extract both the invoice header information and all line items
3. For each line item that represents a service, subscription, or accommodation, identify the service period start and end dates if available
4. Assign relevant keywords to each line item based on its description and category
5. Format the extracted data according to the provided JSON schema
6. Ensure all required fields are populated
7. Add null values for optional fields where information is not available in the invoice
8. Parse numeric values as numbers, not strings
9. Format dates in ISO format (YYYY-MM-DD)
10. Important: Transaction fees are not Tax but they sould be considered as specific items. Be careful Tax could be applied to Transaction fees.


Produce a valid JSON object matching this schema:

{
  "invoiceNumber": "Unique identifier for the invoice (e.g., 'INV-2024-001')",
  "invoiceDate": "Date the invoice was issued in YYYY-MM-DD format (e.g., '2024-06-01')",
  "vendorName": "Name of the vendor/supplier",
  "paymentMethod": "Method used for payment (e.g., 'Credit Card', 'Wire Transfer')",
  "currency": "Currency used for the invoice (e.g., 'EUR', 'USD')",
  "department": "Department or cost center (e.g., 'Marketing', 'IT')",
  "projectCode": "Project code for expense tracking (e.g., 'PRJ-321')",
  "totalAmountBeforeTax": "Total amount of the invoice excluding tax",
  "taxAmount": "Tax amount on the invoice",
  "discountAmount": "Discount amount applied to the invoice",
  "totalAmountAfterTax": "Total amount of the invoice including tax and discount",
  "lineItems": [
    {
      "itemName": "Name of the item/product (e.g., 'Hotel Booking')",
      "itemDescription": "Detailed description of the item",

      "unitPriceBeforeTax": "Price per unit (excluding tax)",
      "lineTotalBeforeTax": "Total price for this line item, excluding taxes",
      "lineTotalTax": "Total taxes for this line item",
      "lineTotalAfterTax": "Total price for this line item, including taxes",
      "itemCategory": "Category or type of the item (e.g., 'Service', 'Material')",
      "servicePeriodStart": "Start date of service period (YYYY-MM-DD)",
      "servicePeriodEnd": "End date of service period (YYYY-MM-DD)",
      "serviceClientPersonFullName": "Full name (last, middle, first) of the person the service is booked for. Exemple: 'Fraile Peña Javier'",
      "serviceClientPersonIdentifier": "ID (NIF, passport number, etc) of the person the service is booked for. Exemple: '45SY47124'",
      "keywords": ["Relevant keywords or tags for this line item (e.g., 'hotel', 'training')"]
    }
  ]
}

Ensure the JSON is syntactically valid and fully matches the expected structure. All required fields must be present.

here are some examples of the expected output:
first example:
{
  "invoiceNumber": "09100005507C",
  "invoiceDate": "2020-01-15",
  "vendorName": "VIAJES EL CORTE INGLÉS, S.A.",
  "paymentMethod": null,
  "currency": "EUR",
  "department": null,
  "projectCode": "001509",
  "totalAmountBeforeTax": 135.71,
  "taxAmount": 14.55,
  "discountAmount": null,
  "totalAmountAfterTax": 150.26,
  "lineItems": [
    {
      "itemName": "Hotel Booking",
      "itemDescription": "TRYP MADRID ALA",

      "unitPriceBeforeTax": 81.82,
      "lineTotalBeforeTax": 81.82,
      "lineTotalTax": 10.08,
      "lineTotalAfterTax": 90.00,
      "itemCategory": "Service",
      "servicePeriodStart": "2020-01-13",
      "servicePeriodEnd": "2020-01-14",
      "serviceClientPersonFullName": "David Lebrero Manso",
      "serviceClientPersonIdentifier": "C:7155MIG",
      "keywords": ["hotel", "Madrid"]
    },
    {
      "itemName": "Service Fee",
      "itemDescription": "Cargo de emisión (David Lebrero Manso)",

      "unitPriceBeforeTax": 4.45,
      "lineTotalBeforeTax": 4.45,
      "lineTotalTax": 0.93,
      "lineTotalAfterTax": 5.38,
      "itemCategory": "Fee",
      "servicePeriodStart": "2020-01-13",
      "servicePeriodEnd": "2020-01-14",
      "serviceClientPersonFullName": "David Lebrero Manso",
      "serviceClientPersonIdentifier": "C:7155MIG",
      "keywords": ["frais", "émission"]
    },
    {
      "itemName": "Hotel Booking",
      "itemDescription": "BLUE SANTA ROSA",

      "unitPriceBeforeTax": 45.00,
      "lineTotalBeforeTax": 45.00,
      "lineTotalTax": 4.50,
      "lineTotalAfterTax": 49.50,
      "itemCategory": "Service",
      "servicePeriodStart": "2020-01-15",
      "servicePeriodEnd": "2020-01-16",
      "serviceClientPersonFullName": "Gabriel Arrieta Aguirre",
      "serviceClientPersonIdentifier": "C:7055MOG",
      "keywords": ["hotel", "Gijon"]
    },
    {
      "itemName": "Service Fee",
      "itemDescription": "Cargo de emisión (Gabriel Arrieta Aguirre)",

      "unitPriceBeforeTax": 4.45,
      "lineTotalBeforeTax": 4.45,
      "lineTotalTax": 0.93,
      "lineTotalAfterTax": 5.38,
      "itemCategory": "Fee",
      "servicePeriodStart": "2020-01-15",
      "servicePeriodEnd": "2020-01-16",
      "serviceClientPersonFullName": "Gabriel Arrieta Aguirre",
      "serviceClientPersonIdentifier": "C:7055MOG",
      "keywords": ["frais", "émission"]
    }
  ]
}
second example:
{
  "filename": "001509_23F2006B00000149_AVORIS RETAIL DIVISION, S.L.U..pdf",
  "invoice": {
    "invoiceNumber": "23F2006B00000149",
    "invoiceDate": "2023-05-02",
    "vendorName": "AVORIS RETAIL DIVISION S.L.",
    "paymentMethod": "DINERS ***********HM45",
    "currency": "EUR",
    "department": null,
    "projectCode": "1509",
    "totalAmountBeforeTax": 542.22,
    "taxAmount": 1.16,
    "discountAmount": null,
    "totalAmountAfterTax": 543.38,
    "lineItems": [
      {
        "itemName": "Flight Ticket",
        "itemDescription": "Billete electrónico: 147-9692220077 - Royal Air Maroc (LOME–CASABLANCA–MADRID)",

        "unitPriceBeforeTax": 536.72,
        "lineTotalBeforeTax": 536.72,
        "lineTotalTax": 0.00,
        "lineTotalAfterTax": 536.72,
        "itemCategory": "Travel",
        "servicePeriodStart": "2023-06-08",
        "servicePeriodEnd": "2023-06-08",
        "serviceClientPersonFullName": "Oscar Pena Martinez",
        "serviceClientPersonIdentifier": null,
        "keywords": [
          "billete",
          "Royal Air Maroc",
          "vuelo"
        ]
      },
      {
        "itemName": "Transaction Fee",
        "itemDescription": "Gasto de gestión por emisión de billete",

        "unitPriceBeforeTax": 5.50,
        "lineTotalBeforeTax": 5.50,
        "lineTotalTax": 1.16,
        "lineTotalAfterTax": 6.66,
        "itemCategory": "Fee",
        "servicePeriodStart": "2023-05-02",
        "servicePeriodEnd": "2023-05-02",
        "serviceClientPersonFullName": "Oscar Pena Martinez",
        "serviceClientPersonIdentifier": null,
        "keywords": [
          "gestion",
          "frais",
          "émission"
        ]
      }
    ]
  }
}


    """,
    agent=invoice_extractor,
    output_json=Invoice,
    name="Extraction des données de facture",
    guardrail=validate_json_output,
    max_retries=config.CREW_MAX_RETRIES,  # Limite le nombre de tentatives de réexécution
    input_variables=["filename","texte_facture"]
)

if __name__ == "__main__":
    # 3. Definir la Crew
    crew = Crew(
        agents=[invoice_extractor],
        tasks=[extraction_task],
        verbose=True,  # Pour voir tous les détails de l'exécution
    )
