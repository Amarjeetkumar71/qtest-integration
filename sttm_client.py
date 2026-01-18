import requests

STTM_API_BASE = "https://appsvc-ps-sttm-automatch-api.azurewebsites.net/api"

def fetch_sttm_json(file_id: int) -> dict:
    url = f"{STTM_API_BASE}/sttm-simple/by-file/{file_id}/latest"
    r = requests.get(url, timeout=60)

    if r.status_code != 200:
        raise Exception(f"Failed to fetch STTM JSON. Status={r.status_code}, Response={r.text}")

    return r.json()
