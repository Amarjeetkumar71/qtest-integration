import os
import traceback
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from openai import OpenAI

from sttm_client import fetch_sttm_json
from openai_service import generate_test_plan
from qtest_client import create_test_case, push_steps

load_dotenv(override=True)

app = FastAPI(title="STTM → qTest Uploader API")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
QTEST_BASE_URL = os.getenv("QTEST_BASE_URL", "").rstrip("/")
QTEST_PROJECT_ID = os.getenv("QTEST_PROJECT_ID", "")
QTEST_BEARER_TOKEN = os.getenv("QTEST_BEARER_TOKEN", "")

client = OpenAI(api_key=OPENAI_API_KEY)

@app.get("/")
def health():
    return {"status": "running"}

@app.post("/sttm/{file_id}/upload-to-qtest")
def upload_sttm(file_id: int):
    try:
        # 1) get json
        sttm_json = fetch_sttm_json(file_id)

        # 2) openai formatting
        test_plan = generate_test_plan(sttm_json, client)

        # 3) upload to qtest
        created = []
        for tc_wrap in test_plan["Module"]["TestCases"]:
            tc = tc_wrap["TestCase"]

            tc_name = tc.get("name") or f"STTM | {tc['source_table']} -> {tc['target_table']}"
            tc_desc = tc.get("description") or f"STTM: {tc.get('sttm_name')}"

            tc_id = create_test_case(
                QTEST_BASE_URL, QTEST_PROJECT_ID, QTEST_BEARER_TOKEN,
                tc_name, tc_desc
            )

            steps_payload = [
                {"description": s.get("instruction", ""), "expected": s.get("expected_result", "")}
                for s in tc.get("TestSteps", [])
            ]

            push_steps(QTEST_BASE_URL, QTEST_PROJECT_ID, QTEST_BEARER_TOKEN, tc_id, steps_payload)

            created.append({
                "sttm_name": tc.get("sttm_name"),
                "qtest_testcase_id": tc_id,
                "testcase_name": tc_name,
                "steps_count": len(steps_payload),
            })

        return {
            "status": "success",
            "file_id": file_id,
            "created_testcases": created
        }

    except Exception as e:
        tb = traceback.format_exc()
        print("========== ERROR TRACEBACK ==========")
        print(tb)
        print("=====================================")
        raise HTTPException(status_code=500, detail=str(e))
