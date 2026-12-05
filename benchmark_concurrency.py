
import time
import math
import uuid
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

API_URL = "http://127.0.0.1:8000/audit"

TOTAL_REQUESTS = 50
CONCURRENT_WORKERS = 10


def send_request(index):
    payload = {
        "call_id": f"LOADTEST-{uuid.uuid4().hex[:12]}-{index}",
        "conversation": [
            {
                "speaker": "agent",
                "timestamp": 1.0,
                "text": "Hello, how can I help you today?"
            },
            {
                "speaker": "customer",
                "timestamp": 2.0,
                "text": "I want to know my account balance."
            },
            {
                "speaker": "agent",
                "timestamp": 3.0,
                "text": "I can help you with your account balance."
            }
        ]
    }

    start = time.perf_counter()

    try:
        response = requests.post(
            API_URL,
            json=payload,
            timeout=30
        )

        latency = time.perf_counter() - start

        if response.status_code == 200:
            return {
                "success": True,
                "latency": latency,
                "status": response.json().get("status", "UNKNOWN")
            }

        return {
            "success": False,
            "latency": latency,
            "error": f"HTTP {response.status_code}: {response.text[:200]}"
        }

    except requests.RequestException as error:
        latency = time.perf_counter() - start

        return {
            "success": False,
            "latency": latency,
            "error": str(error)
        }


def main():
    print("VoiceGuard AI - Concurrency Benchmark")
    print("-------------------------------------")
    print(f"Total requests: {TOTAL_REQUESTS}")
    print(f"Concurrent workers: {CONCURRENT_WORKERS}")

    results = []
    start_time = time.perf_counter()

    with ThreadPoolExecutor(max_workers=CONCURRENT_WORKERS) as executor:
        futures = [
            executor.submit(send_request, i)
            for i in range(TOTAL_REQUESTS)
        ]

        for future in as_completed(futures):
            results.append(future.result())

    total_time = time.perf_counter() - start_time

    successful = [r for r in results if r["success"]]
    failed = [r for r in results if not r["success"]]

    latencies = sorted(r["latency"] for r in successful)

    print("\nBenchmark Results")
    print("-----------------")
    print(f"Successful requests: {len(successful)}")
    print(f"Failed requests: {len(failed)}")
    print(f"Total elapsed time: {total_time:.4f} seconds")

    if latencies:
        average = sum(latencies) / len(latencies)
        p95_index = math.ceil(0.95 * len(latencies)) - 1
        p95 = latencies[p95_index]

        throughput = len(successful) / total_time

        print(f"Average latency: {average * 1000:.2f} ms")
        print(f"P95 latency: {p95 * 1000:.2f} ms")
        print(f"Throughput: {throughput:.2f} requests/second")

    print("\nReturned audit statuses:")
    for status in sorted(set(r.get("status", "ERROR") for r in successful)):
        count = sum(1 for r in successful if r.get("status") == status)
        print(f"{status}: {count}")

    if failed:
        print("\nFirst failure:")
        print(failed[0].get("error", "Unknown error"))


if __name__ == "__main__":
    main()
