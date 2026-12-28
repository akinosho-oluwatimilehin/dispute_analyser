import asyncio
import csv
import sys
from collections import defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dispute_analyser import parse_result


MAX_ATTEMPTS = 3
RESULTS_FILE = PROJECT_ROOT / "results.csv"
REQUEST_DELAY = 5


def is_retryable(error):
    """Determine whether an error is likely temporary."""

    message = str(error).lower()

    # Temporary rate-limit errors.
    if (
        "requests per minute" in message
        or "per minute limit exceeded" in message
        or "too many requests" in message
        or "rate limit" in message
    ):
        return True

    # Errors that generally won't be fixed by retrying.
    permanent_indicators = [
        "invalid api key",
        "api key not valid",
        "permission denied",
        "unauthorized",
        "quota exceeded",
        "resource_exhausted",
    ]

    if any(item in message for item in permanent_indicators):
        return False

    # Temporary network and server errors.
    temporary_indicators = [
        "timeout",
        "timed out",
        "connection",
        "temporarily unavailable",
        "503",
        "502",
        "500",
        "504",
    ]

    if isinstance(error, (TimeoutError, asyncio.TimeoutError)):
        return True

    return any(item in message for item in temporary_indicators)


def load_previous_results():
    """Load results from an earlier evaluation run."""

    try:
        with open(
            RESULTS_FILE,
            "r",
            encoding="utf-8",
            newline=""
        ) as file:

            return list(csv.DictReader(file))

    except FileNotFoundError:
        return []


def save_result(result):
    """Save or update a case without creating duplicate records."""

    previous_results = load_previous_results()

    # Remove any previous record for this case.
    previous_results = [
        row for row in previous_results
        if row["case_id"] != result["case_id"]
    ]

    previous_results.append(result)

    fieldnames = [
        "case_id",
        "customer_message",
        "expected_issue_type",
        "predicted_issue_type",
        "correct",
        "status",
        "attempts",
        "error"
    ]

    with open(
        RESULTS_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(previous_results)


async def analyse_complaint(case):
    """Analyse one complaint, retrying temporary failures."""

    last_error = None

    for attempt in range(1, MAX_ATTEMPTS + 1):

        try:
            result = await parse_result(case["customer_message"])

            print(
                f"Case {case['case_id']}: "
                f"Success on attempt {attempt}"
            )

            return {
                "case_id": case["case_id"],
                "customer_message": case["customer_message"],
                "expected_issue_type": case["expected_issue_type"],
                "predicted_issue_type": result.issue_type,
                "correct": (
                    result.issue_type == case["expected_issue_type"]
                ),
                "status": "Success",
                "attempts": attempt,
                "error": ""
            }

        except Exception as error:

            last_error = error

            print(
                f"Case {case['case_id']}: "
                f"Attempt {attempt} failed - {error}"
            )

            if not is_retryable(error):
                print("Non-retryable error. Skipping this case.")
                break

            if attempt < MAX_ATTEMPTS:
                delay = 2 ** attempt
                print(f"Retrying in {delay} seconds...")
                await asyncio.sleep(delay)

    return {
        "case_id": case["case_id"],
        "customer_message": case["customer_message"],
        "expected_issue_type": case["expected_issue_type"],
        "predicted_issue_type": "",
        "correct": "",
        "status": "Failed",
        "attempts": attempt,
        "error": str(last_error)
    }


async def main():

    # 1. Load the test dataset.
    with open(
        PROJECT_ROOT / "tests" / "test_cases.csv",
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)
        all_test_cases = list(reader)

    # 2. Group complaints by expected category.
    grouped_cases = defaultdict(list)

    for case in all_test_cases:
        grouped_cases[case["expected_issue_type"]].append(case)

    # 3. Select four complaints per category.
    test_cases = []

    for category, cases in grouped_cases.items():
        test_cases.extend(cases[:8])

    print("Total complaints selected:", len(test_cases))

    # 4. Load previous results.
    previous_results = load_previous_results()

    # 5. Identify successfully completed cases.
    completed_ids = {
        row["case_id"]
        for row in previous_results
        if row["status"] == "Success"
    }

    # 6. Exclude successfully completed cases.
    remaining_cases = [
        case for case in test_cases
        if case["case_id"] not in completed_ids
    ]

    print("Previously completed:", len(completed_ids))
    print("Remaining cases:", len(remaining_cases))

    # 7. Analyse and save remaining complaints.
    for case in remaining_cases:

        result = await analyse_complaint(case)
        save_result(result)

        # Space out requests to reduce rate-limit errors.
        await asyncio.sleep(REQUEST_DELAY)

    print("\nEvaluation run completed.")
    print(f"Results saved to {RESULTS_FILE}")


if __name__ == "__main__":
    asyncio.run(main())
