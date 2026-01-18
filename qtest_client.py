import requests

def create_test_case(base_url: str, project_id: str, token: str, name: str, description: str) -> int:
    url = f"{base_url}/api/v3/projects/{project_id}/test-cases"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    payload = {"name": name, "description": description}

    r = requests.post(url, headers=headers, json=payload, timeout=60)
    if r.status_code not in (200, 201):
        raise Exception(f"Create testcase failed. Status={r.status_code} Response={r.text}")

    return r.json()["id"]


def push_steps(base_url: str, project_id: str, token: str, testcase_id: int, steps: list):
    url = f"{base_url}/api/v3/projects/{project_id}/test-cases/{testcase_id}"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    payload = {"test_steps": steps}

    r = requests.put(url, headers=headers, json=payload, timeout=60)
    if r.status_code not in (200, 201):
        raise Exception(f"Push steps failed. Status={r.status_code} Response={r.text}")

    return r.json()
