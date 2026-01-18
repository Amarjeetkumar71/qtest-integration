import json
from openai import OpenAI


def generate_test_plan(sttm_json: dict, client: OpenAI) -> dict:
    """
    Converts STTM mapping JSON -> structured test plan JSON.

    Key improvements:
    - Uses response_format json_object (strict JSON)
    - Strong schema enforcement
    - Better naming/description generation
    - Step descriptions are more meaningful + consistent
    """

    # We don't want to dump huge text in prompt unnecessarily
    # but for now keep it simple. Later we can pre-filter nodes.
    input_json = json.dumps(sttm_json, ensure_ascii=False)

    prompt = f"""
You are a Senior QA engineer working on Data Migration Testing.

You will be given an STTM mapping JSON.
Your job is to generate a HIGH QUALITY Test Plan JSON that will be imported into qTest.

Rules (MANDATORY, DO NOT VIOLATE):

1. Create exactly ONE TestCase per sttm_document.
2. For EACH element in sttm_document.mappings array:
   - Create exactly ONE TestStep.
3. Do NOT skip any mapping row, even if:
   - source_type is null
   - target_type is null
   - sample_data is null
4. Total number of TestSteps MUST equal the length of sttm_document.mappings array.
5. step_id must be sequential starting from 1.
6. row_number must come from mappings[].row_number.

9. Output MUST be STRICT VALID JSON only.
10. NO summarization. NO field omission.


Additional Mandatory Rules:

TestCase.name MUST be EXACTLY:
"Validate STTM Data Mapping – <source_table> → <target_table>"

TestCase.description MUST clearly explain:
- Validation of data migration from source to target
- Usage of source_key_fields and target_key_fields
- Field-level comparison for all mapped fields
- Proper null handling
- No transformation unless defined in STTM


SCHEMA (Must follow):
{{
  "Module": {{
    "title": "string",
    "description": "string",
    "file_version_id": number|null,
    "document_version": "string|null",
    "TestCases": [
      {{
        "TestCase": {{
          "name": "string",
          "description": "string",
          "sttm_name": "string",
          "source_table": "string",
          "target_table": "string",
          "source_key_fields": "string",
          "target_key_fields": "string",
          "TestSteps": [
            {{
              "step_no": number,
              "row_number": number,
              "source_field": "string",
              "target_field": "string",
              "instruction": "string",
              "expected_result": "string"
            }}
          ]
        }}
      }}
    ]
  }}
}}

INPUT STTM JSON:
{input_json}
"""

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.1,
        response_format={"type": "json_object"},   # ✅ forces strict JSON
        messages=[
            {"role": "system", "content": "You generate strict JSON only. No markdown. No extra text."},
            {"role": "user", "content": prompt},
        ],
    )

    return json.loads(resp.choices[0].message.content)
