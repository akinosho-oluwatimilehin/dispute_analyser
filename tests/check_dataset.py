
import csv
from collections import Counter

with open("tests/test_cases.csv", "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    cases = list(reader)

expected_categories = {
    "Billing_Discrepancy",
    "Payment_Transaction_Issue",
    "Service_Delivery_Failure",
    "Refund_Reversal_Dispute",
    "Contract_Agreement_Dispute"
}

ids = [case["case_id"] for case in cases]
messages = [case["customer_message"].strip().lower() for case in cases]

print("Total cases:", len(cases))
print("Unique IDs:", len(set(ids)))
print("Unique complaints:", len(set(messages)))

print("\nCategory distribution:")
distribution = Counter(case["expected_issue_type"] for case in cases)

for category, count in distribution.items():
    print(f"{category}: {count}")

missing_fields = [
    case["case_id"]
    for case in cases
    if not all(
        case.get(field, "").strip()
        for field in ["case_id", "customer_message", "expected_issue_type"]
    )
]

invalid_categories = [
    case["case_id"]
    for case in cases
    if case["expected_issue_type"] not in expected_categories
]

print("\nMissing fields:", missing_fields)
print("Invalid categories:", invalid_categories)
print("Duplicate IDs:", len(ids) - len(set(ids)))
print("Duplicate complaints:", len(messages) - len(set(messages)))
