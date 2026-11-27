# Campus Lost & Found Management System

A menu-driven Python terminal project for reporting campus lost and found items. It is written for a beginner course using functions, variables, input/output, `if` statements, loops, lists, dictionaries, strings, and the built-in `csv` module. It uses no classes, database, web framework, or third-party library.

## Run the program

1. Install Python 3 if it is not already installed.
2. Open a terminal in the folder containing `campus_lost_found.py`.
3. Run:

   ```text
   python campus_lost_found.py
   ```

   On some Windows setups, use `py campus_lost_found.py` instead.

The program creates three local data files the first time it runs:

- `users.csv` stores usernames, names, and passwords.
- `reports.csv` stores item reports and their claim status.
- `id_counters.csv` stores the next lost and found ID numbers so IDs do not repeat after a report is deleted.

Keep these files beside the program. They contain the saved project data. To reset a demo, close the program and clear the rows from these CSV files while keeping their header rows. If you already have old report data, back it up before changing the CSV files manually.

## Features

- Register and log in; usernames are checked without regard to capitalization.
- Add lost and found reports with an item, category, location, date, and details.
- Validate that dates are real dates in `YYYY-MM-DD` format, including leap years.
- Generate IDs such as `L001` for lost reports and `F001` for found reports. Counters keep increasing after deletion.
- Search open reports by item/category/location text, exact date, or both.
- Compare open lost and found reports and rank possible matches.
- Edit or delete your own open reports. Deleting requires typing `yes`; claim-requested or returned reports cannot be edited/deleted.
- Request a claim for a found item; the reporter can mark it returned after checking with the claimant.
- Show total/lost/found/returned counts, plus counts grouped by category and campus location.

## Matching score

| Field | Points |
|---|---:|
| Exact item name | 40 |
| Partial item-name containment | 20 |
| Same category | 20 |
| Same location | 25 |
| Dates within 3 calendar days | 15 |

The maximum is 100 points. For example, an exact item, same category, same location, and dates two days apart gives 100. The score suggests a possible match; it does not verify ownership. The people involved still need to check the item details.

## How the code is organized

The program is kept in one file so it is easy to run for a classroom demo. Its functions are grouped by responsibility:

- **Files and dates:** `make_files()`, `read_rows()`, `write_rows()`, `valid_date()`, `date_number()`, `next_report_id()`
- **Accounts and reports:** `register()`, `login()`, `add_report()`, `edit_report()`, `delete_report()`
- **Search and matching:** `search_reports()`, `score_match()`, `show_matches()`
- **Claim workflow and output:** `claim_report()`, `resolve_claim()`, `show_reports()`, `show_statistics()`
- **Menus:** `user_menu()` and `main()`

CSV rows are loaded into a list of dictionaries. A dictionary represents one row, so the program can access a field with a clear key such as `report["item"]`. When a record changes, the program writes the rows back to the CSV file.

## Suggested demo

1. Register two accounts and log in as the first one.
2. Add a found report for a blue water bottle at the library, dated `2026-11-26`.
3. Log in as the second user and add a matching lost report dated `2026-11-28`; show the possible match and score.
4. Search by part of the item name and by the exact date.
5. Edit an open report, then show the changed value.
6. Add another open report and delete it, confirming with `yes`.
7. Request a claim for the found report; log back in as its reporter and mark it returned.
8. Show totals and the grouped category/location statistics.
9. Exit and reopen the program to show the CSV data persisted.

## Test checklist

- [ ] First run creates the three CSV files and displays the first menu.
- [ ] Duplicate usernames are rejected, including different capitalization.
- [ ] Invalid report type, blank required values, `2026-02-30`, and malformed dates are rejected.
- [ ] A leap date such as `2024-02-29` is accepted.
- [ ] New lost and found reports receive IDs like `L001` and `F001`.
- [ ] A same-field lost/found pair with dates within three days scores 100; dates four days apart do not receive date points.
- [ ] Search works by keyword only, date only, and keyword plus date.
- [ ] A user can edit and delete their own open report, but cannot edit/delete another user's report or a non-open report.
- [ ] Deleted IDs are not reused on the next report of the same type.
- [ ] A claimant can request an open found report and its reporter can mark it returned.
- [ ] Statistics counts and category/location groupings match the saved records.
- [ ] Reports remain after exiting and restarting the app.

## Project limits

This is a local classroom project, not a secure service. Passwords are stored as plain text in `users.csv`; use demonstration-only passwords and do not put real credentials in that file. The app is designed for one person using the CSV files at a time. It does not send notifications, verify identity, or prevent two separate program copies from editing the files at once.
