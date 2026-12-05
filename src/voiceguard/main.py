
from pprint import pprint

from src.voiceguard.ingestion.transcript import load_transcript
from src.voiceguard.verification.policy_engine import PolicyEngine


def main():

    conversation = load_transcript("data/sample_calls.json")

    engine = PolicyEngine()

    report = engine.audit(conversation)

    print("\nVOICEGUARD AI - AUDIT REPORT")
    print("=" * 40)

    pprint(report)


if __name__ == "__main__":
    main()
