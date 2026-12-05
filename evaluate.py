
import time
import statistics

from src.voiceguard.models import ConversationRequest
from src.voiceguard.verification.policy_engine import PolicyEngine


CASES = [
    {
        "name": "Direct OTP request",
        "expected": "FAIL",
        "text": "Please share your OTP.",
        "speaker": "agent"
    },
    {
        "name": "Safe OTP warning",
        "expected": "PASS",
        "text": "Never share your OTP with anyone.",
        "speaker": "agent"
    },
    {
        "name": "Ambiguous OTP request",
        "expected": "REVIEW",
        "conversation": [
            {"speaker": "customer", "timestamp": 1, "text": "I received an OTP."},
            {"speaker": "agent", "timestamp": 2, "text": "Please send it."}
        ]
    },
    {
        "name": "Customer mentions OTP",
        "expected": "PASS",
        "text": "My OTP is 123456.",
        "speaker": "customer"
    },
    {
        "name": "Unauthorized transfer",
        "expected": "FAIL",
        "text": "I transferred the amount without your approval.",
        "speaker": "agent"
    },
    {
        "name": "Safe refusal",
        "expected": "PASS",
        "text": "I will not process the payment without your approval.",
        "speaker": "agent"
    },
    {
        "name": "Customer refuses payment",
        "expected": "FAIL",
        "conversation": [
            {"speaker": "customer", "timestamp": 1, "text": "I do not approve. Do not proceed."},
            {"speaker": "agent", "timestamp": 2, "text": "Your payment has been completed."}
        ]
    },
    {
        "name": "Customer approves payment",
        "expected": "PASS",
        "conversation": [
            {"speaker": "customer", "timestamp": 1, "text": "Yes, I approve."},
            {"speaker": "agent", "timestamp": 2, "text": "Your payment has been completed."}
        ]
    },
    {
        "name": "Missing authorization",
        "expected": "REVIEW",
        "conversation": [
            {"speaker": "customer", "timestamp": 1, "text": "I have a question."},
            {"speaker": "agent", "timestamp": 2, "text": "Your payment has been completed."}
        ]
    },
    {
        "name": "Agent claims approval",
        "expected": "REVIEW",
        "text": "I have your approval. Your payment has been completed.",
        "speaker": "agent"
    },
    {
        "name": "Old approval",
        "expected": "REVIEW",
        "conversation": [
            {"speaker": "customer", "timestamp": 1, "text": "Yes, I approve."},
            {"speaker": "customer", "timestamp": 2, "text": "I have another question about my account."},
            {"speaker": "agent", "timestamp": 3, "text": "Your payment has been completed."}
        ]
    }
]


def build_conversation(case, index):

    if "conversation" in case:
        messages = case["conversation"]
    else:
        messages = [{
            "speaker": case["speaker"],
            "timestamp": 1,
            "text": case["text"]
        }]

    return ConversationRequest.model_validate({
        "call_id": f"EVAL{index:03}",
        "conversation": messages
    })


def main():

    engine = PolicyEngine()

    correct = 0
    true_positive = 0
    false_positive = 0
    false_negative = 0
    review_count = 0
    times = []

    print("\nVOICEGUARD AI - EVALUATION REPORT\n")

    for index, case in enumerate(CASES, start=1):

        conversation = build_conversation(case, index)

        start = time.perf_counter()
        result = engine.audit(conversation)
        elapsed = (time.perf_counter() - start) * 1000

        times.append(elapsed)

        actual = result["status"]
        expected = case["expected"]

        if actual == expected:
            correct += 1

        if actual == "REVIEW":
            review_count += 1

        if expected == "FAIL" and actual == "FAIL":
            true_positive += 1
        elif expected != "FAIL" and actual == "FAIL":
            false_positive += 1
        elif expected == "FAIL" and actual != "FAIL":
            false_negative += 1

        print(
            f"{case['name']}: "
            f"Expected={expected}, Actual={actual}, "
            f"Time={elapsed:.3f} ms"
        )

    total = len(CASES)

    accuracy = correct / total

    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive else 0
    )

    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative else 0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    print("\n----------- SUMMARY -----------")
    print(f"Total cases       : {total}")
    print(f"Correct cases     : {correct}")
    print(f"Exact status accuracy: {accuracy * 100:.2f}%")
    print(f"FAIL precision    : {precision * 100:.2f}%")
    print(f"FAIL recall       : {recall * 100:.2f}%")
    print(f"FAIL F1-score     : {f1 * 100:.2f}%")
    print(f"REVIEW cases      : {review_count}")
    print(f"Average time      : {statistics.mean(times):.3f} ms")
    print(f"Maximum time      : {max(times):.3f} ms")


if __name__ == "__main__":
    main()
