
class DecisionEngine:

    def decide(self, findings):

        confirmed = [
            finding
            for finding in findings
            if finding["finding_status"] == "CONFIRMED"
        ]

        review = [
            finding
            for finding in findings
            if finding["finding_status"] == "REVIEW"
        ]

        if confirmed:
            status = "FAIL"

        elif review:
            status = "REVIEW"

        else:
            status = "PASS"

        return {
            "status": status,
            "confirmed_violation_count": len(confirmed),
            "review_count": len(review),
            "violation_count": len(findings),
            "violations": findings
        }
