import json
import re
import pandas as pd


def create_json_file(all_texts, all_results, output_path):
    all_results_json = []
    for input_data, result in zip(
        [{"filename": filename, "texte_facture": text} for filename, text in all_texts.items()],
        all_results
    ):
        try:
            json_data = json.loads(result.raw)
            all_results_json.append({
                "filename": input_data["filename"],
                "invoice": json_data
            })
        except json.JSONDecodeError as e:
            print(f"❌ Erreur de parsing JSON pour {input_data['filename']}: {e}")
            all_results_json.append({
                "filename": input_data["filename"],
                "error": str(e),
                "raw": result.raw
            })

    # Sauvegarder tous les résultats dans un fichier unique
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_results_json, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Tous les résultats ont été sauvegardés dans : {output_path}")
    return all_results_json



def excel_display(all_results_json,path):

    rows = []
    for entry in all_results_json:
        filename = entry['filename']
        invoice = entry['invoice']
        invoice_common = {k + ' (global)': v for k, v in invoice.items() if k != 'lineItems'}
        for item in invoice['lineItems']:
            row = {
                'filename (global)': filename,
                **invoice_common,
                **item
            }
            rows.append(row)

    # Créer DataFrame
    df = pd.DataFrame(rows)
    # Convertir la colonne 'keywords' (liste) en chaîne de caractères
    if 'keywords' in df.columns:
        df['keywords'] = df['keywords'].apply(lambda x: ', '.join(x) if isinstance(x, list) else x)
    else:
        df['keywords'] = "None"
    try:
        df.to_excel(path, index=False)
        print("✅ Export terminé vers" f"{path}")
    except Exception as e:
        print(f"❌ Erreur lors de l'exportation vers Excel : {e}")
    return 0

if __name__ == "__main__":
    all_results_json = [{'filename': '001509-0220_INV-001013_OLEO MIDDLE EAST FZC.pdf', 'invoice': {'invoiceNumber': 'INV-001013', 'invoiceDate': '2021-01-31', 'vendorName': 'OLEO Middle East FZC', 'paymentMethod': 'Wire Transfer', 'currency': 'EUR', 'department': None, 'projectCode': '001509-0220-0', 'totalAmountBeforeTax': 16810.0, 'taxAmount': 0.0, 'discountAmount': None, 'totalAmountAfterTax': 16810.0, 'lineItems': [{'itemName': 'Civil Supervision Services', 'itemDescription': 'Civil Supervision Services - January 2021', 'quantity': 1.0, 'unitPriceBeforeTax': 8405.0, 'lineTotalBeforeTax': 8405.0, 'lineTotalTax': 0.0, 'lineTotalAfterTax': 8405.0, 'itemCategory': 'Service', 'servicePeriodStart': '2021-01-01', 'servicePeriodEnd': '2021-01-31', 'serviceClientPersonFullName': None, 'serviceClientPersonIdentifier': None, 'keywords': ['civil', 'supervision', 'services', 'January 2021']}, {'itemName': 'Civil QA/QC Coordination', 'itemDescription': 'Civil QA/QC Coordination - January 2021', 'quantity': 1.0, 'unitPriceBeforeTax': 8405.0, 'lineTotalBeforeTax': 8405.0, 'lineTotalTax': 0.0, 'lineTotalAfterTax': 8405.0, 'itemCategory': 'Service', 'servicePeriodStart': '2021-01-01', 'servicePeriodEnd': '2021-01-31', 'serviceClientPersonFullName': None, 'serviceClientPersonIdentifier': None, 'keywords': ['civil', 'QA/QC', 'coordination', 'January 2021']}]}}]
    excel_display(all_results_json,"C:/Users/Pablo Larrieu/Documents/Crewai_Tests/Invoice_Extraction/Output/all_results_bastien.xlsx")
