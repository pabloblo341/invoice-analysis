from crewai import Agent, Task, Crew, TaskOutput
from crewai.tools import tool
from typing import Dict
from pydantic import BaseModel, Field
from typing import List, Optional
from typing import List, Dict,Optional, Tuple, Union, Any
import time
import asyncio
import agentTask
from pydantic import BaseModel
from Extractpdfminer import ExtractedText





def safe_kickoff_sync(extracted_text : ExtractedText):
    input_data = {
        "filename": extracted_text.filename,
        "texte_facture": extracted_text.text
            }
    
    """Appelle crew.kickoff en capturant les erreurs individuellement (version synchrone)."""
    crew = Crew(
            agents=[agentTask.invoice_extractor],
            tasks=[agentTask.extraction_task]
        )
    try:
        time.sleep(1)
        result = crew.kickoff(inputs=input_data)
        return {"status": "success", "input": input_data, "result": result}
    except Exception as e:
        print(f"Erreur lors du traitement de {input_data['filename']}: {e}")
        return {"status": "error", "input": input_data, "error": str(e)}


def run_all_sync(extracted_texts: List[ExtractedText]):
    return [safe_kickoff_sync(extracted_text) for extracted_text in extracted_texts]



def create_crews(extracted_texts: List[ExtractedText]) -> List[Crew]:
    crews = []
    for _ in extracted_texts:
        crew = Crew(
            agents=[agentTask.invoice_extractor],
            tasks=[agentTask.extraction_task]
        )
        crews.append(crew)
    return crews


async def safe_kickoff_async(crew, extracted_text : ExtractedText):
    input_data = {
        "filename": extracted_text.filename,
        "texte_facture": extracted_text.text
    }

    """Appelle crew.kickoff_async en capturant les erreurs individuellement (version asynchrone)."""
    try:
        await asyncio.sleep(0.01)  # facultatif pour libérer l'event loop
        result = await crew.kickoff_async(inputs=input_data)
        return {"status": "success", "input": input_data, "result": result}
    except Exception as e:
        print(f"Erreur lors du traitement de {input_data['filename']}: {e}")
        return {"status": "error", "input": input_data, "error": str(e)}

async def async_crew_execution(extracted_texts: List[ExtractedText]) -> List[Dict[str, Any]]:
    crews = create_crews(extracted_texts)
    tasks = [
        safe_kickoff_async(crew, extracted_text)
        for crew, extracted_text in zip(crews, extracted_texts)
    ]
    results = await asyncio.gather(*tasks)
    return results

