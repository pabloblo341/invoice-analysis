from crewai.tools import tool
import time
import File_managment
import asyncio
import Extractpdfminer
import crew_execution
import litellm
import os

#litellm._turn_on_debug()



def process_invoices(folder_path: str, output_path: str) -> dict:

    start_time = time.time()

    #all_texts, empty_files = Extractpdfminer.extract_multiple_invoices(folder_path)
    #inputs = [{"filename": filename, "texte_facture": text, "filepath": folder_path + filename} for filename, text in all_texts.items()]
    extracted_texts = Extractpdfminer.extract_multiple_invoices_more_complex(folder_path)
    inputs = [item for item in extracted_texts if item.method != "None"]
    empty_files = [item.filename for item in extracted_texts if item.method == "None"]

    all_responses = asyncio.run(crew_execution.async_crew_execution(inputs))

    all_results = []
    success_texts = {}
    failed_files = []

    for resp in all_responses:
        if resp["status"] == "success":
            all_results.append(resp["result"])
            success_texts[resp["input"]["filename"]] = resp["input"]["texte_facture"]
        else:
            failed_files.append(resp["input"]["filename"])

    all_results_token_usage = [result.token_usage.total_tokens for result in all_results]

    all_results_json = File_managment.create_json_file(success_texts, all_results, output_path+".json")
    File_managment.excel_display(all_results_json,output_path+".xlsx")

    print("\n📝 Tokens totaux:\n",all_results_token_usage)
    end_time = time.time()
    elapsed_time = end_time - start_time

    return {
        "tokens_totals": all_results_token_usage,
        "processed_with_sucess": len(success_texts),
        "empty_files": empty_files,
        "failed_files": failed_files,
        "elapsed_time_min": round(elapsed_time/60, 3)
    }


if __name__ == "__main__":
    folder = 'C:/Users/Pablo Larrieu/Documents/Crewai_Tests/Invoice_Extraction/Input/EXPENSES TOGO ON/SYGMA1/'
    output = "C:/Users/Pablo Larrieu/Documents/Crewai_Tests/Invoice_Extraction/Output/EXPENSES TOGO ON/all_results_zzzzzzzzz_test"
    result = process_invoices(folder, output)
    print(result)



"""

if __name__ == "__main__":

    start_time = time.time()


    folder_path = 'C:/Users/Pablo Larrieu/Documents/Crewai_Tests/Invoice_Extraction/Input/EXPENSES TOGO ON/SYGMA1/'
    #all_texts, empty_files = Extractpdfminer.extract_multiple_invoices(folder_path)
    #inputs = [{"filename": filename, "texte_facture": text, "filepath": folder_path + filename} for filename, text in all_texts.items()]
    extracted_texts = Extractpdfminer.extract_multiple_invoices_more_complex(folder_path)
    inputs = [item for item in extracted_texts if item.method != "None"]
    empty_files = [item.filename for item in extracted_texts if item.method == "None"]

    all_responses = asyncio.run(crew_execution.async_crew_execution(inputs))

    all_results = []
    success_texts = {}
    failed_files = []

    for resp in all_responses:
        if resp["status"] == "success":
            all_results.append(resp["result"])
            success_texts[resp["input"]["filename"]] = resp["input"]["texte_facture"]
        else:
            failed_files.append(resp["input"]["filename"])

    all_results_token_usage = [result.token_usage.total_tokens for result in all_results]


    output_path = "C:/Users/Pablo Larrieu/Documents/Crewai_Tests/Invoice_Extraction/Output/EXPENSES TOGO ON/all_results_zzzzzzzzz_test"
    all_results_json = File_managment.create_json_file(success_texts, all_results, output_path+".json")
    File_managment.excel_display(all_results_json,output_path+".xlsx")

    print("\n📝 Tokens totaux:\n",all_results_token_usage)
    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"\n⏱️ Temps écoulé : {elapsed_time:.2f} secondes")
    print(f"⏱️ Temps écoulé : {elapsed_time/60:.2f} minutes")

    print("Fichiers vides : ", empty_files)
    print("Fichiers échoués : ", failed_files)
    print("Fichiers traités avec succès : ", len(success_texts))


"""


