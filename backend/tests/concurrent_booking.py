import os
from concurrent.futures import ThreadPoolExecutor

import httpx
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://127.0.0.1:8000"

SCHEDULE_ID = 7

TOKEN_1 = os.getenv("TOKEN_USER_1")
TOKEN_2 = os.getenv("TOKEN_USER_2")


def create_booking(token):
    response = httpx.post(
        f"{BASE_URL}/bookings/",
        json={"schedule_id": SCHEDULE_ID},
        headers={"Authorization": f"Bearer {token}"},
    )

    return response.status_code, response.text


with ThreadPoolExecutor(max_workers=2) as executor:
    results = list(executor.map(create_booking, [TOKEN_1, TOKEN_2]))

for result in results:
    print(result)
