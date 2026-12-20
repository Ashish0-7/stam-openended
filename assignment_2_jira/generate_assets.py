import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "jira_backlog.json"
CSV_OUT = ROOT / "data" / "jira_import_issues.csv"
CHARTS_DIR = ROOT / "charts"


def load_data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def export_jira_csv(data):
    headers = [
        "Issue Key",
        "Issue Type",
        "Summary",
        "Description",
        "Status",
        "Priority",
        "Story Points",
        "Epic Link",
        "Sprint",
        "Assignee",
        "Reporter",
        "Labels",
        "Component",
        "Due Date",
        "Environment",
        "Resolution",
    ]
    with open(CSV_OUT, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        for issue in data["issues"]:
            writer.writerow(
                [
                    issue["key"],
                    issue["type"],
                    issue["summary"],
                    issue["description"].replace("\n", " "),
                    issue["status"],
                    issue["priority"],
                    issue["story_points"] if issue["story_points"] else "",
                    issue["epic"],
                    issue["sprint"],
                    issue["assignee"],
                    issue["reporter"],
                    " ".join(issue["labels"]),
                    issue["component"],
                    issue["due_date"],
                    issue["environment"],
                    issue["resolution"],
                ]
            )
    return CSV_OUT


def plot_burndown(data):
    sprint2 = next(s for s in data["sprints"] if s["id"] == "Sprint 2")
    bd = sprint2["burndown"]
    labels = [p["day"] for p in bd]
    x = np.arange(len(labels))
    ideal = [p["ideal"] for p in bd]
    actual = [np.nan if p["actual"] is None else p["actual"] for p in bd]

    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=160)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FAFBFC")

    ax.plot(x, ideal, linestyle="--", linewidth=2, color="#6B778C", label="Ideal Guideline")
    ax.plot(x, actual, marker="o", linewidth=2.6, markersize=6, color="#DE350B", label="Remaining Story Points")
    ax.fill_between(x, actual, color="#DE350B", alpha=0.08)

    for idx, val in enumerate(actual):
        if not np.isnan(val):
            ax.annotate(f"{int(val)}", (x[idx], val), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8, color="#BF2600", fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("Story Points Remaining", fontsize=10, color="#172B4D", fontweight="bold")
    ax.set_title("Sprint 2 Burndown Chart — ShopEase (SHOP)", fontsize=13, color="#172B4D", fontweight="bold", pad=12)
    ax.set_ylim(0, 42)
    ax.grid(axis="y", color="#DFE1E6", linestyle="-", linewidth=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#DFE1E6")
    ax.spines["bottom"].set_color("#DFE1E6")
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#DFE1E6", loc="upper right")

    plt.tight_layout()
    out = CHARTS_DIR / "sprint_burndown.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def plot_velocity(data):
    sprints = [s for s in data["sprints"] if s["id"] != "Backlog"]
    names = [s["id"] + "\n(" + s["status"] + ")" for s in sprints]
    committed = [s["committed_sp"] for s in sprints]
    completed = [s["completed_sp"] for s in sprints]
    x = np.arange(len(names))
    width = 0.34

    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=160)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FAFBFC")

    b1 = ax.bar(x - width / 2, committed, width, label="Committed SP", color="#A5ADBA", edgecolor="none")
    b2 = ax.bar(x + width / 2, completed, width, label="Completed SP", color="#00875A", edgecolor="none")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{int(h)}", (bar.get_x() + bar.get_width() / 2, h), textcoords="offset points", xytext=(0, 5), ha="center", fontsize=9, fontweight="bold", color="#172B4D")

    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=9.5)
    ax.set_ylabel("Story Points", fontsize=10, color="#172B4D", fontweight="bold")
    ax.set_title("Team Velocity Chart — Committed vs Completed Story Points", fontsize=12.5, color="#172B4D", fontweight="bold", pad=12)
    ax.set_ylim(0, 44)
    ax.grid(axis="y", color="#DFE1E6", linewidth=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#DFE1E6")
    ax.spines["bottom"].set_color("#DFE1E6")
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#DFE1E6", loc="upper left")

    plt.tight_layout()
    out = CHARTS_DIR / "velocity_chart.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def plot_issue_breakdown(data):
    issues = data["issues"]
    type_counts = Counter(i["type"] for i in issues)
    status_order = ["To Do", "In Progress", "In Review", "QA Testing", "Done"]
    status_counts = [sum(1 for i in issues if i["status"] == s) for s in status_order]
    priority_order = ["Highest", "High", "Medium", "Low"]
    priority_counts = [sum(1 for i in issues if i["priority"] == p) for p in priority_order]

    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.3), dpi=160)
    fig.patch.set_facecolor("#FFFFFF")

    # 1. By Issue Type
    t_labels = list(type_counts.keys())
    t_vals = list(type_counts.values())
    t_colors = ["#6554C0", "#00875A", "#0052CC", "#00A3BF", "#DE350B"][: len(t_labels)]
    axes[0].pie(t_vals, labels=[f"{l} ({v})" for l, v in zip(t_labels, t_vals)], autopct="%1.0f%%", colors=t_colors, startangle=140, textprops={"fontsize": 8.5, "color": "#172B4D"})
    axes[0].set_title("Issues by Type (n=28)", fontsize=11, fontweight="bold", color="#172B4D")

    # 2. By Status
    s_colors = ["#5E6C84", "#0052CC", "#6554C0", "#FF8B00", "#00875A"]
    bars = axes[1].barh(status_order, status_counts, color=s_colors)
    axes[1].set_facecolor("#FAFBFC")
    axes[1].invert_yaxis()
    axes[1].set_title("Issues by Workflow Status", fontsize=11, fontweight="bold", color="#172B4D")
    axes[1].set_xlabel("Count", fontsize=9)
    for bar in bars:
        w = bar.get_width()
        axes[1].annotate(f"{int(w)}", (w, bar.get_y() + bar.get_height() / 2), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8.5, fontweight="bold")
    axes[1].set_xlim(0, max(status_counts) + 3)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)

    # 3. By Priority
    p_colors = ["#BF2600", "#DE350B", "#FF991F", "#0065FF"]
    bars3 = axes[2].bar(priority_order, priority_counts, color=p_colors)
    axes[2].set_facecolor("#FAFBFC")
    axes[2].set_title("Issues by Priority", fontsize=11, fontweight="bold", color="#172B4D")
    axes[2].set_ylabel("Count", fontsize=9)
    for bar in bars3:
        h = bar.get_height()
        axes[2].annotate(f"{int(h)}", (bar.get_x() + bar.get_width() / 2, h), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=8.5, fontweight="bold")
    axes[2].set_ylim(0, max(priority_counts) + 3)
    axes[2].spines["top"].set_visible(False)
    axes[2].spines["right"].set_visible(False)

    plt.tight_layout(pad=2.0)
    out = CHARTS_DIR / "issue_breakdown.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def main():
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    data = load_data()
    csv_path = export_jira_csv(data)
    c1 = plot_burndown(data)
    c2 = plot_velocity(data)
    c3 = plot_issue_breakdown(data)
    print(f"Exported Jira CSV: {csv_path}")
    print(f"Generated chart: {c1}")
    print(f"Generated chart: {c2}")
    print(f"Generated chart: {c3}")


if __name__ == "__main__":
    main()
