import ollama
import json


class OCRService:

    @staticmethod
    def extract_medicines_from_image(image_path):

        schema = {
            "type": "object",
            "properties": {
                "medicines": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {
                                "type": "string"
                            },
                            "quantity": {
                                "type": "integer"
                            },
                            "mrp": {
                                "type": "number"
                            },
                            "batch": {
                                "type": "string"
                            },
                            "barcode": {
                                "type": "string"
                            }
                        },
                        "required": [
                            "name",
                            "quantity",
                            "mrp",
                            "batch",
                            "barcode"
                        ]
                    }
                }
            },
            "required": ["medicines"]
        }

        prompt = """
You are an expert pharmacy invoice parser.

Extract all medicines from this bill image.

IMPORTANT:
- Return ONLY valid JSON
- No markdown
- No explanations
- No extra text
- Follow schema strictly

Return JSON in this EXACT format:

{
  "medicines": [
    {
      "name": "",
      "quantity": 0,
      "mrp": 0,
      "batch": "",
      "barcode": ""
    }
  ]
}

Rules:
- Ignore totals, GST, address, phone numbers
- quantity must be integer
- mrp must be numeric
- batch can be empty
- barcode can be empty
- if quantity missing return 1
- if mrp missing return 0
"""

        try:

            response = ollama.chat(
                model="gemma4:31b-cloud",
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                        "images": [image_path]
                    }
                ],
                format=schema,
                options={
                    "temperature": 0
                }
            )

            content = response["message"]["content"]

            print("\n========== RAW OUTPUT ==========\n")
            print(content)
            print("\n================================\n")

            # CLEAN RESPONSE
            content = content.replace("```json", "")
            content = content.replace("```", "")
            content = content.strip()

            # PARSE JSON
            data = json.loads(content)

            # CASE 1:
            # Model returned direct array
            if isinstance(data, list):

                medicines = data

            # CASE 2:
            # Model returned object with medicines key
            elif isinstance(data, dict):

                medicines = data.get("medicines", [])

            else:

                medicines = []

            # STANDARDIZE KEYS
            cleaned_medicines = []

            for item in medicines:

                cleaned_item = {
                    "name": item.get("name", item.get("description", "")).strip(),
                    "quantity": int(item.get("quantity", 1) or 1),
                    "mrp": float(item.get("mrp", 0) or 0),
                    "batch": str(item.get("batch", "")).strip(),
                    "barcode": str(item.get("barcode", "")).strip()
                }

                cleaned_medicines.append(cleaned_item)

            return cleaned_medicines

        except json.JSONDecodeError as e:

            print("JSON PARSE ERROR:", e)
            return []

        except Exception as e:

            print("GENERAL ERROR:", e)
            return []