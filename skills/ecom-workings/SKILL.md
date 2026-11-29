---
name: ecom-workings
description: Run and check the store's report and ops workings.
version: 1.0.0
author: Bhikan Deshmukh
license: Personal use
platforms: [windows, linux, macos]
metadata:
  hermes:
    category: ecommerce
    tags: [ecommerce, myntra, ajio, flipkart, omsguru, reports, github-actions]
---

# E-commerce Workings Skill

The store's workings (sale, VMS, SPF, returns, inventory push, ...) are tested report bots that run as
GitHub Actions workflows in RAVAN's own repository `bindalbhikan/ravan-workings` (never Ultron's). This skill starts them, waits for them and
reads their status; the bots themselves read the portals, update Drive and send their reports to Telegram.
It never re-implements a working: the numbers always come from the bot.

## When to Use

- The owner asks for a report or an operation a working does (sale, VMS, SPF, TAT, returns, stock, MIS, ...).
- The owner asks whether a working ran, failed, or what its last result was.

## Prerequisites

- `gh` (GitHub CLI) logged in with access to `bindalbhikan/ravan-workings` (check: `gh auth status` through `terminal`).
- Python on PATH for `scripts/run_working.py`.

## How to Run

All through `terminal`, from this skill's folder:

```
python scripts/run_working.py inputs <workflow>              # what it takes
python scripts/run_working.py start  <workflow> key=value    # start it
python scripts/run_working.py start  <workflow> --wait ...   # start and wait for success / failure
python scripts/run_working.py status <workflow> --limit 5    # latest runs
python scripts/run_working.py watch  <run id>                # wait for one run
```

## Quick Reference

Read `references/<name>.md` with `read_file` before starting a working: it holds the working's kind, its only
allowed inputs and its full page (sources, rules, timings). `workings.json` lists every working.

| Report only (may start at once) | Changes something outside (owner approval first) |
|---|---|
| sale, vms, morning, sla, stock, evening, weekly, deadstock, listings, mis, myntratat, fktat, returns, ajioads | mastersheet, ajiotat, ajiospf, myntraspf, invpush, invretry, labels, smscatchup, myntraotp, myntrareports, myntrazerotd, fkprice, fklisting, fkcalc, erpomsreturn, ticketfollowup, grouping, myntrahistory, businessreport, portalreports, portalsale |

## Procedure

1. Find the working in the table, then `read_file` its `references/<name>.md`.
2. Use only the inputs that page lists; leave others out. Dates are `YYYY-MM-DD`.
3. Report-only working: start it and tell the owner it started; the report comes on Telegram.
4. A working that changes something outside: say exactly what will run, with which inputs, and why, and wait
   for the owner's explicit yes in this conversation. Offer its `dry_run=1` first when it has one.
5. For "did it run": `status`, and give the run's time (IST), result and link.

## Pitfalls

- While Ultron still runs the store (owner, 30 Nov 2026), Ultron already does every real portal change. A working
  that changes something outside (the right-hand column above) runs from RAVAN only with `dry_run=1` (or
  `no_upload=1`), even after the owner says yes, until the owner says Ultron is switched off.
- Never start the same working twice at once; check `status` first. The schedule already runs every working
  at its time, so a by-hand start is only for a back-fill, a retry or an on-demand report.
- AJIO SPF tickets and replies only on Wednesday and Saturday. Never close a Myntra SPF claim.
- Myntra: never bypass a reCAPTCHA and never log out of the portal; a CAPTCHA is reported, never solved.
- Data must never be wrong: a failed or incomplete source is named, never shown as 0. Never type numbers
  yourself; report what the bot reported.
- Never print or pass logins, tokens, cookies or customer data. The repository is public; run logs are encrypted.

## Verification

- `start ... --wait` exits 0 only when the run succeeded; on failure give the run link and say it failed.
- After a report-only start, `status <workflow> --limit 1` shows the new run.
