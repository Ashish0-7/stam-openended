import argparse
from pathlib import Path

from tests.test_ecommerce_suite import execute_single_case
from utils.data_loader import load_config, load_locators, load_test_cases
from utils.reporter import ExecutionReporter

PROJECT_ROOT = Path(__file__).resolve().parent


def main() -> int:
    parser = argparse.ArgumentParser(description="Run data-driven Selenium E-Commerce test suite.")
    parser.add_argument("--source", choices=["csv", "excel"], default="csv", help="External data feed format.")
    args = parser.parse_args()

    config = load_config()
    locators = load_locators(config)
    test_cases = load_test_cases(config, prefer_excel=(args.source == "excel"))

    reporter = ExecutionReporter(
        report_dir=PROJECT_ROOT / config["report_dir"],
        screenshot_dir=PROJECT_ROOT / config["screenshot_dir"],
        app_name=config["app_name"],
        base_url=config["base_url"],
        browser=config["browser"],
    )

    print(f"Loaded {len(test_cases)} test cases from {args.source.upper()} data file.")
    print(f"Target application (from config.json): {config['base_url']}")
    print("-" * 78)

    failures = 0
    for case in test_cases:
        try:
            record = execute_single_case(case, config, locators, reporter)
            print(f"[{record.status}] {record.test_id} | {record.test_title} ({record.duration_sec:.2f}s)")
        except Exception as exc:
            failures += 1
            print(f"[FAIL] {case['test_id']} | {case['test_title']} -> {exc}")

    paths = reporter.export_all()
    print("-" * 78)
    print(f"Passed: {len(test_cases) - failures}/{len(test_cases)} | Failed: {failures}")
    for kind, path in paths.items():
        print(f"Report ({kind}): {path}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
