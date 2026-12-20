# Assignment 2 — Demonstrating the Working of Jira Tool Using a Case Study (CO5)

> **Course Outcome:** CO5 — Software Testing & Project Management Tools  
> **Case Study Project:** *ShopEase E-Commerce Platform — Release v1.0*  
> **Jira Project Key:** `SHOP` (Scrum Template)  
> **Companion Artifacts:** Native Jira CSV Import File, Agile Charts, and Interactive Offline Jira Workflow Simulator  

---

## 1. Introduction to Jira

**Jira Software** (by Atlassian) is an industry-standard Agile project management and issue-tracking tool widely used by software engineering and QA teams to:
1. Plan product roadmaps using **Epics**, **User Stories**, **Tasks**, and **Subtasks**.
2. Execute iterative **Scrum Sprints** or continuous **Kanban** flows on visual boards.
3. Track **Bugs / Defects** end-to-end from discovery through triage, fix, verification, and closure.
4. Query work items powerfully using **JQL (Jira Query Language)**.
5. Monitor delivery health using real-time **Burndown**, **Velocity**, and **Issue Distribution** reports.
6. Automate repetitive transitions and alerts via **Jira Automation Rules**.

---

## 2. Case Study Overview: *ShopEase E-Commerce Platform (`SHOP`)*

**ShopEase** is an online E-Commerce web application undergoing **Release v1.0** development and QA sign-off. It connects naturally with **Assignment 1** (where the same E-Commerce workflows—login, product sorting, cart, checkout, and logout—are validated through Selenium WebDriver automation).

### 2.1 Project Configuration in Jira

| Setting | Value |
|---|---|
| **Project Name** | ShopEase E-Commerce Platform |
| **Project Key** | `SHOP` |
| **Template** | Scrum (Software Development) |
| **Release Scope** | Release v1.0 (Sprint 0, Sprint 1, Sprint 2) + v1.1 Backlog |
| **Sprint Cadence** | 2 Weeks (10 working days) |
| **Issue Types Enabled** | Epic, Story, Task, Subtask, Bug |
| **Estimation Unit** | Story Points (Fibonacci: 1, 2, 3, 5, 8) |

### 2.2 Team Structure & Roles

| Member | Role in Jira | Primary Responsibility |
|---|---|---|
| **Ananya Rao** | Product Owner (Project Lead) | Owns Backlog, writes User Stories, prioritizes Epics |
| **Rohan Kulkarni** | Scrum Master | Facilitates Sprint Planning, Daily Scrum, Sprint Review & Retro |
| **Keshav Nair** | Frontend Developer | UI components, Catalog sorting, Cart state, CSS responsiveness |
| **Priya Menon** | Backend Developer | Auth API, Checkout validation, Order pricing/tax logic |
| **Sneha Verma** | QA Automation Engineer | Builds Selenium test suite (Assignment 1), verifies fixes |
| **Vikram Desai** | QA Analyst | Exploratory testing, defect reporting, cross-browser checks |

---

## 3. Jira Issue Hierarchy

Jira organizes work from high-level initiatives down to granular tasks and defects:

```mermaid
flowchart TD
    EPIC["Epics (4)<br/>SHOP-1 Auth | SHOP-2 Catalog<br/>SHOP-3 Cart & Checkout | SHOP-4 QA Gate"]
    STORY["User Stories (14)<br/>e.g. SHOP-5 Login, SHOP-10 Cart Badge,<br/>SHOP-12 Order Summary"]
    TASK["Tasks (5)<br/>e.g. SHOP-15 Selenium POM,<br/>SHOP-16 HTML Reporting"]
    SUB["Subtasks (1)<br/>SHOP-17 Data Loader Unit Tests"]
    BUG["Bugs / Defects (4)<br/>SHOP-18 Stale Badge | SHOP-19 Tax Rounding<br/>SHOP-20 Sort Reset | SHOP-21 Banner Clip"]

    EPIC --> STORY
    EPIC --> TASK
    EPIC --> BUG
    TASK --> SUB
```

### 3.1 Epics Summary

| Key | Epic Name | Target Release | Status | Linked Issues |
|---|---|---|---|---|
| `SHOP-1` | User Authentication & Profile Management | v1.0 | In Progress | `SHOP-5`, `SHOP-6`, `SHOP-7`, `SHOP-14` |
| `SHOP-2` | Product Catalog, Search & Sorting | v1.0 | Done | `SHOP-8`, `SHOP-9`, `SHOP-20`, `SHOP-24`, `SHOP-28` |
| `SHOP-3` | Shopping Cart & Checkout Workflow | v1.0 | In Progress | `SHOP-10`, `SHOP-11`, `SHOP-12`, `SHOP-18`, `SHOP-19`, `SHOP-21`, `SHOP-25` |
| `SHOP-4` | Order Confirmation & Automated QA Release Gate | v1.0 | In Progress | `SHOP-13`, `SHOP-15`, `SHOP-16`, `SHOP-17`, `SHOP-22`, `SHOP-23`, `SHOP-26`, `SHOP-27` |

*(Full 28-issue dataset is stored in [jira_backlog.json](data/jira_backlog.json) and Jira-importable CSV [jira_import_issues.csv](data/jira_import_issues.csv).)*

---

## 4. Custom Workflow Design & Transitions

To enforce quality gates before shipping features to production, the `SHOP` project uses a **5-stage Agile QA workflow**:

```mermaid
stateDiagram-v2
    [*] --> To_Do
    To_Do --> In_Progress: Start Development
    In_Progress --> In_Review: Open Pull Request
    In_Review --> In_Progress: Changes Requested
    In_Review --> QA_Testing: PR Merged to Staging
    QA_Testing --> In_Progress: QA Failed (Reopen Defect)
    QA_Testing --> Done: Automated & Manual QA Passed
    Done --> [*]
```

| Status | Category | Owner | Exit Criteria (Definition of Ready / Done) |
|---|---|---|---|
| **To Do** | To Do | Product Owner | Story has acceptance criteria & story points estimated |
| **In Progress** | In Progress | Developer | Code implemented on feature branch with unit checks |
| **In Review** | In Progress | Peer Reviewer | PR reviewed, approved, and CI checks green |
| **QA Testing** | In Progress | QA Team | Verified on staging + Selenium regression cases pass |
| **Done** | Done | Scrum Master / QA | Accepted by PO, zero open High/Highest bugs, Resolution set |

---

## 5. Active Sprint Board Demonstration (Sprint 2)

> *Visual Note:* The screenshots below were captured from the included **offline interactive Jira Workflow Demonstration Simulator** ([jira_simulator/index.html](jira_simulator/index.html)) built specifically for this case study. To reproduce identical boards inside live **Atlassian Jira Cloud**, follow **Section 10** using [jira_import_issues.csv](data/jira_import_issues.csv).

**Sprint 2 Goal:** *Complete shopping cart, checkout validation, order confirmation, and Selenium regression suite.* (`2026-11-16` to `2026-11-27`, **37 Story Points committed**)

![Active Sprint Board](screenshots/01_active_sprint_board.png)

*Key Board Features Demonstrated:*
- Drag-and-drop workflow transitions across `TO DO`, `IN PROGRESS`, `IN REVIEW`, `QA TESTING`, and `DONE`.
- Quick filters by **search keyword**, **Epic link**, and **Team Member avatar**.
- Card indicators for **Issue Type** (`Story`, `Task`, `Subtask`, `Bug`), **Priority**, **Story Points**, **Epic Tag**, and **Assignee**.

---

## 6. Backlog Management & Epic Tracking

In Jira's **Backlog** view, the Product Owner organizes upcoming work, tracks Sprint completion percentages, and monitors Epic roll-up progress bars across releases:

![Backlog and Epics](screenshots/03_backlog_and_epics.png)

- **Sprint 0 — Project Setup (Closed):** `21 / 21 SP` completed.
- **Sprint 1 — Auth & Product Catalog (Closed):** `22 / 22 SP` completed.
- **Sprint 2 — Cart, Checkout & QA (Active):** `37 SP` committed (`20 SP` done by Day 8, `17 SP` remaining across In Review / QA Testing / In Progress / To Do).
- **Product Backlog (v1.1+):** 5 future enhancements (`SHOP-24` to `SHOP-28`) totaling `26 SP` queued for future sprints (keyword search, payment gateway sandbox, PDF invoice emails, nightly GitHub Actions CI, wishlist).

---

## 7. Bug Lifecycle Walkthrough (Case Study Example: `SHOP-18`)

During Sprint 2 cart testing, QA Automation Engineer **Sneha Verma** logged **`SHOP-18`** (*Cart badge fails to decrement after removing item on cart page*):

1. **Detection & Creation:** Logged as Type = `Bug`, Priority = `Highest`, Environment = `Chrome 131 / Windows 11`, Linked Epic = `SHOP-3`, with clear **Steps to Reproduce**, **Expected Result**, and **Actual Result**.
2. **Triage & Assignment:** Scrum Master & PO prioritized `SHOP-18` into Sprint 2 and assigned it to **Keshav Nair** (Frontend Developer).
3. **Fix & Transition (`In Progress` → `In Review` → `QA Testing`):** Keshav fixed state selector memoization in `CartBadge` and commented on the ticket.
4. **Verification via Selenium (`TC08`):** Sneha retested using automated test case **TC08** (Assignment 1), confirmed badge updated from `2` to `1`, and posted verification comment.
5. **Closure (`Done`):** Status moved to `Done` with Resolution = `Fixed`.

![Issue Detail Bug Modal](screenshots/02_issue_detail_bug_modal.png)

### Summary of All Defects Logged in `SHOP`

| Key | Summary | Severity / Priority | Status | Assignee | Linked Epic |
|---|---|---|---|---|---|
| `SHOP-18` | Cart badge fails to decrement after removing item | Highest | **Done (Fixed)** | Keshav Nair | `SHOP-3` |
| `SHOP-19` | Tax rounding mismatch of $0.01 on multi-item checkout | High | **QA Testing** | Priya Menon | `SHOP-3` |
| `SHOP-20` | Sort dropdown resets to A-Z after returning from product detail | Medium | **In Progress** | Keshav Nair | `SHOP-2` |
| `SHOP-21` | Empty postal code error banner clipped on 360px mobile view | Low | **To Do** | Keshav Nair | `SHOP-3` |

---

## 8. Jira Query Language (JQL) Examples

JQL lets teams slice large projects instantaneously. Below are practical queries run against the `SHOP` dataset:

![JQL Bug Tracker](screenshots/04_jql_bug_tracker.png)

| Use Case | JQL Query | Expected Matches (`SHOP`) |
|---|---|---|
| All defects in project | `project = SHOP AND type = Bug` | **4** (`SHOP-18`, `SHOP-19`, `SHOP-20`, `SHOP-21`) |
| Unresolved defects | `project = SHOP AND type = Bug AND status != Done` | **3** (`SHOP-19`, `SHOP-20`, `SHOP-21`) |
| Active Sprint items awaiting QA | `sprint = "Sprint 2" AND status = "QA Testing"` | **2** (`SHOP-13`, `SHOP-19`) |
| All items under Cart & Checkout Epic | `epic = SHOP-3 ORDER BY priority DESC` | **7** (`SHOP-10..12`, `18`, `19`, `21`, `25`) |
| Work assigned to QA Automation Engineer | `assignee = "Sneha Verma"` | **6** (`SHOP-4`, `13`, `15`, `16`, `22`, `27`) |
| Highest-priority release blockers | `project = SHOP AND priority = Highest` | **6** (`SHOP-1`, `SHOP-3`, `SHOP-5`, `SHOP-10`, `SHOP-12`, `SHOP-18`) |

---

## 9. Agile Reports & Dashboards

![Agile Reports Dashboard](screenshots/05_reports_dashboard.png)

### 9.1 Sprint 2 Burndown Chart
Tracks remaining Story Points against the ideal linear guideline across the 10-day Sprint. By Day 8, `17 SP` remain (slightly above ideal `11.1 SP` because `SHOP-13` and `SHOP-19` are currently in `QA Testing` and `SHOP-16` is in `In Review`).

![Sprint Burndown Chart](charts/sprint_burndown.png)

### 9.2 Team Velocity Chart
Compares committed vs. completed Story Points across Sprints to forecast future capacity:
- Sprint 0: `21 / 21 SP` (100%)
- Sprint 1: `22 / 22 SP` (100%)
- **Historical Average Velocity (Closed Sprints):** `21.5 SP` per 2-week sprint.

![Velocity Chart](charts/velocity_chart.png)

### 9.3 Issue Breakdown by Type, Status & Priority

![Issue Breakdown](charts/issue_breakdown.png)

---

## 10. Jira Automation Rules Configured

| Rule Name | Trigger | Condition | Action |
|---|---|---|---|
| **Auto-Assign QA on Merge** | Issue transitioned to `QA Testing` | Component != `Release` | Assign to `Sneha Verma` & add comment `@QA ready for staging check` |
| **Critical Bug Alert** | Issue created | `Type = Bug` AND `Priority = Highest` | Send instant email/Slack notification to Scrum Master & PO |
| **Auto-Close Parent Story** | All Subtasks transitioned to `Done` | Parent Status != `Done` | Transition parent issue to `In Review` |
| **Stale In-Progress Reminder** | Scheduled daily (09:30 AM) | `status = "In Progress"` AND unchanged `> 3d` | Flag issue and post standup reminder comment |

---

## 11. Step-by-Step Guide to Reproduce in Live Atlassian Jira Cloud

1. Go to `https://www.atlassian.com/software/jira` and sign in to a free Jira Cloud workspace.
2. Click **Projects → Create project → Scrum → Use template → Team-managed (or Company-managed)**.
3. Name the project `ShopEase E-Commerce Platform` and set Key to **`SHOP`**.
4. Open **Project Settings → Columns / Workflows** and add the `In Review` and `QA Testing` statuses.
5. Open **Settings (⚙) → System → External System Import → CSV** (or **Filters → Import issues from CSV**).
6. Upload **[data/jira_import_issues.csv](data/jira_import_issues.csv)**.
7. Map CSV columns (`Issue Type`, `Summary`, `Description`, `Status`, `Priority`, `Story Points`, `Sprint`, `Assignee`, `Reporter`, `Labels`, `Environment`, `Resolution`).
8. Click **Begin Import** — all **28 Epics, Stories, Tasks, Subtasks, and Bugs** will appear automatically in your live Jira project ready for demo screenshots.

---

## 12. Conclusion

Through the *ShopEase E-Commerce Platform (`SHOP`)* case study, this assignment demonstrates the complete operational lifecycle of **Jira Software**—from project creation, Epic/Story hierarchy, custom QA workflow transitions, active Scrum sprint boards, backlog grooming, defect lifecycle tracking, JQL filtering, automation rules, and Agile velocity/burndown reporting. Paired with Assignment 1's Selenium automation suite, it showcases a realistic end-to-end DevOps and QA engineering workflow.
