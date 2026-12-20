import csv
import html
import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class AssertionRecord:
    description: str
    expected: str
    actual: str
    passed: bool


@dataclass
class TestExecutionRecord:
    test_id: str
    module: str
    test_title: str
    action_type: str
    status: str = "PENDING"
    duration_sec: float = 0.0
    input_summary: str = ""
    steps: List[str] = field(default_factory=list)
    assertions: List[AssertionRecord] = field(default_factory=list)
    screenshot_path: str = ""
    error_message: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


class ExecutionReporter:
    """Collects steps, assertions, screenshots, and outputs HTML, CSV, JSON, and log reports."""

    def __init__(self, report_dir: Path, screenshot_dir: Path, app_name: str, base_url: str, browser: str):
        self.report_dir = report_dir
        self.screenshot_dir = screenshot_dir
        self.app_name = app_name
        self.base_url = base_url
        self.browser = browser
        self.report_dir.mkdir(parents=True, exist_ok=True)
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        self.records: List[TestExecutionRecord] = []
        self.run_started_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.log_path = self.report_dir / "execution.log"
        self.logger = logging.getLogger("ecommerce_automation")
        self.logger.setLevel(logging.INFO)
        self.logger.handlers.clear()
        formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
        file_handler = logging.FileHandler(self.log_path, mode="w", encoding="utf-8")
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

    def log_step(self, record: TestExecutionRecord, message: str) -> None:
        record.steps.append(message)
        self.logger.info("[%s] STEP: %s", record.test_id, message)

    def record_assertion(
        self,
        record: TestExecutionRecord,
        description: str,
        expected: Any,
        actual: Any,
        condition: bool,
    ) -> None:
        exp_str = str(expected)
        act_str = str(actual)
        record.assertions.append(
            AssertionRecord(description=description, expected=exp_str, actual=act_str, passed=bool(condition))
        )
        level = "PASS" if condition else "FAIL"
        self.logger.info("[%s] ASSERT %s | %s | expected=%r | actual=%r", record.test_id, level, description, exp_str, act_str)
        if not condition:
            raise AssertionError(f"{description} | Expected: {exp_str} | Actual: {act_str}")

    def add_record(self, record: TestExecutionRecord) -> None:
        self.records.append(record)
        self.logger.info(
            "[%s] RESULT: %s (%.2fs)", record.test_id, record.status, record.duration_sec
        )

    def _summary(self) -> Dict[str, Any]:
        total = len(self.records)
        passed = sum(1 for r in self.records if r.status == "PASS")
        failed = total - passed
        total_assertions = sum(len(r.assertions) for r in self.records)
        passed_assertions = sum(1 for r in self.records for a in r.assertions if a.passed)
        total_duration = round(sum(r.duration_sec for r in self.records), 2)
        return {
            "app_name": self.app_name,
            "base_url": self.base_url,
            "browser": self.browser,
            "run_started_at": self.run_started_at,
            "run_finished_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_tests": total,
            "passed_tests": passed,
            "failed_tests": failed,
            "pass_rate_pct": round((passed / total * 100.0), 2) if total else 0.0,
            "total_assertions": total_assertions,
            "passed_assertions": passed_assertions,
            "total_duration_sec": total_duration,
        }

    def export_all(self) -> Dict[str, Path]:
        summary = self._summary()
        json_path = self.report_dir / "test_results.json"
        csv_path = self.report_dir / "test_results.csv"
        html_path = self.report_dir / "test_report.html"

        payload = {
            "summary": summary,
            "results": [asdict(r) for r in self.records],
        }
        json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        with open(csv_path, "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(
                [
                    "test_id",
                    "module",
                    "test_title",
                    "action_type",
                    "status",
                    "duration_sec",
                    "assertions_passed",
                    "assertions_total",
                    "input_summary",
                    "screenshot",
                    "error_message",
                    "timestamp",
                ]
            )
            for r in self.records:
                a_total = len(r.assertions)
                a_pass = sum(1 for a in r.assertions if a.passed)
                writer.writerow(
                    [
                        r.test_id,
                        r.module,
                        r.test_title,
                        r.action_type,
                        r.status,
                        f"{r.duration_sec:.2f}",
                        a_pass,
                        a_total,
                        r.input_summary,
                        r.screenshot_path,
                        r.error_message,
                        r.timestamp,
                    ]
                )

        html_path.write_text(self._render_html(summary), encoding="utf-8")
        return {"json": json_path, "csv": csv_path, "html": html_path, "log": self.log_path}

    def _render_html(self, summary: Dict[str, Any]) -> str:
        cards_html = []
        for r in self.records:
            badge_cls = "pass" if r.status == "PASS" else "fail"
            assertions_rows = "".join(
                f"<tr>"
                f"<td>{html.escape(a.description)}</td>"
                f"<td><code>{html.escape(a.expected)}</code></td>"
                f"<td><code>{html.escape(a.actual)}</code></td>"
                f"<td><span class='pill {'pass' if a.passed else 'fail'}'>{'PASS' if a.passed else 'FAIL'}</span></td>"
                f"</tr>"
                for a in r.assertions
            )
            steps_li = "".join(f"<li>{html.escape(s)}</li>" for s in r.steps)
            shot_html = ""
            if r.screenshot_path:
                rel_shot = f"../screenshots/{Path(r.screenshot_path).name}"
                shot_html = (
                    f"<div class='shot-box'>"
                    f"<div class='subhead'>Captured Browser Evidence</div>"
                    f"<a href='{html.escape(rel_shot)}' target='_blank'>"
                    f"<img src='{html.escape(rel_shot)}' alt='{html.escape(r.test_id)} screenshot'/>"
                    f"</a></div>"
                )
            err_html = (
                f"<div class='err-box'><strong>Error:</strong> {html.escape(r.error_message)}</div>"
                if r.error_message
                else ""
            )
            cards_html.append(
                f"""
                <section class="tc-card">
                  <div class="tc-head">
                    <div>
                      <span class="tc-id">{html.escape(r.test_id)}</span>
                      <span class="tc-mod">{html.escape(r.module)}</span>
                      <h3>{html.escape(r.test_title)}</h3>
                    </div>
                    <div class="tc-meta">
                      <span class="pill {badge_cls}">{html.escape(r.status)}</span>
                      <span class="dur">{r.duration_sec:.2f}s</span>
                    </div>
                  </div>
                  <div class="input-line"><strong>Data Feed Inputs:</strong> {html.escape(r.input_summary)}</div>
                  {err_html}
                  <div class="grid-two">
                    <div>
                      <div class="subhead">WebDriver Actions Executed</div>
                      <ol class="steps">{steps_li}</ol>
                    </div>
                    <div>{shot_html}</div>
                  </div>
                  <div class="subhead">Assertions Verified ({sum(1 for a in r.assertions if a.passed)}/{len(r.assertions)})</div>
                  <table>
                    <thead><tr><th>Assertion</th><th>Expected</th><th>Actual</th><th>Result</th></tr></thead>
                    <tbody>{assertions_rows}</tbody>
                  </table>
                </section>
                """
            )

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Selenium Automation Test Report — {html.escape(summary['app_name'])}</title>
<style>
  :root {{ --bg:#f4f6fb; --card:#fff; --ink:#172b4d; --muted:#5e6c84; --border:#dfe5f0; --ok:#0b875b; --okbg:#e3fcef; --bad:#c9372c; --badbg:#ffebe6; --accent:#0052cc; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:'Segoe UI',system-ui,sans-serif; background:var(--bg); color:var(--ink); line-height:1.45; }}
  .hero {{ background:linear-gradient(135deg,#0747a6,#0052cc 60%,#2684ff); color:#fff; padding:28px 36px; }}
  .hero h1 {{ margin:0 0 6px; font-size:26px; }}
  .hero p {{ margin:0; opacity:.9; font-size:14px; }}
  .wrap {{ max-width:1180px; margin:24px auto 48px; padding:0 20px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(5,1fr); gap:14px; margin-bottom:22px; }}
  .kpi {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:16px; box-shadow:0 1px 3px rgba(9,30,66,.06); }}
  .kpi .lbl {{ font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); }}
  .kpi .val {{ font-size:26px; font-weight:700; margin-top:6px; }}
  .kpi.ok .val {{ color:var(--ok); }}
  .kpi.bad .val {{ color:var(--bad); }}
  .tc-card {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:18px 20px; margin-bottom:18px; box-shadow:0 1px 3px rgba(9,30,66,.05); }}
  .tc-head {{ display:flex; justify-content:space-between; align-items:flex-start; gap:12px; border-bottom:1px solid var(--border); padding-bottom:10px; margin-bottom:12px; }}
  .tc-head h3 {{ margin:4px 0 0; font-size:18px; }}
  .tc-id {{ display:inline-block; background:#deebff; color:#0747a6; font-weight:700; font-size:12px; padding:2px 8px; border-radius:4px; margin-right:6px; }}
  .tc-mod {{ display:inline-block; background:#f4f5f7; color:#42526e; font-size:12px; padding:2px 8px; border-radius:4px; }}
  .tc-meta {{ display:flex; align-items:center; gap:10px; }}
  .dur {{ color:var(--muted); font-size:13px; }}
  .pill {{ display:inline-block; padding:3px 10px; border-radius:999px; font-size:12px; font-weight:700; }}
  .pill.pass {{ background:var(--okbg); color:var(--ok); }}
  .pill.fail {{ background:var(--badbg); color:var(--bad); }}
  .input-line {{ background:#f7f9fc; border:1px solid var(--border); border-radius:6px; padding:8px 12px; font-size:13px; margin-bottom:12px; }}
  .err-box {{ background:var(--badbg); color:var(--bad); border-radius:6px; padding:8px 12px; margin-bottom:12px; font-size:13px; }}
  .grid-two {{ display:grid; grid-template-columns:1.1fr .9fr; gap:18px; margin-bottom:12px; }}
  .subhead {{ font-size:12px; font-weight:700; text-transform:uppercase; color:var(--muted); letter-spacing:.04em; margin:8px 0 6px; }}
  ol.steps {{ margin:0; padding-left:18px; font-size:13px; color:#253858; }}
  ol.steps li {{ margin-bottom:3px; }}
  .shot-box img {{ width:100%; border-radius:6px; border:1px solid var(--border); display:block; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th, td {{ text-align:left; border-bottom:1px solid var(--border); padding:8px 10px; vertical-align:top; }}
  th {{ background:#f7f9fc; color:#42526e; font-size:12px; }}
  code {{ background:#f1f3f8; padding:1px 5px; border-radius:4px; font-size:12px; }}
  @media(max-width:860px) {{ .kpis {{ grid-template-columns:repeat(2,1fr); }} .grid-two {{ grid-template-columns:1fr; }} }}
</style>
</head>
<body>
  <header class="hero">
    <h1>Selenium Automation Test Execution Report</h1>
    <p>Application Under Test: {html.escape(summary['app_name'])} ({html.escape(summary['base_url'])}) &bull; Browser: {html.escape(summary['browser'].upper())} &bull; Started: {html.escape(summary['run_started_at'])} &bull; Finished: {html.escape(summary['run_finished_at'])}</p>
  </header>
  <main class="wrap">
    <section class="kpis">
      <div class="kpi"><div class="lbl">Total Test Cases</div><div class="val">{summary['total_tests']}</div></div>
      <div class="kpi ok"><div class="lbl">Passed</div><div class="val">{summary['passed_tests']}</div></div>
      <div class="kpi {'bad' if summary['failed_tests'] else 'ok'}"><div class="lbl">Failed</div><div class="val">{summary['failed_tests']}</div></div>
      <div class="kpi ok"><div class="lbl">Assertions Passed</div><div class="val">{summary['passed_assertions']}/{summary['total_assertions']}</div></div>
      <div class="kpi"><div class="lbl">Pass Rate / Duration</div><div class="val">{summary['pass_rate_pct']}% <span style="font-size:14px;color:#5e6c84;">({summary['total_duration_sec']}s)</span></div></div>
    </section>
    {"".join(cards_html)}
  </main>
</body>
</html>
"""
