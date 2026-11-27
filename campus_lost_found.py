"""Campus Lost & Found terminal application.

Data is stored beside the program in users.csv, reports.csv, and
id_counters.csv. This project demonstrates functions, loops, lists,
dictionaries, input validation, and CSV file handling.
"""

import csv
import os


USERS_FILE = "users.csv"
REPORTS_FILE = "reports.csv"
IDS_FILE = "id_counters.csv"


def make_files():
    """Create each data file with its column headings when it is missing."""
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["username", "password", "name"])
    if not os.path.exists(REPORTS_FILE):
        with open(REPORTS_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "kind", "item", "category", "location", "date", "details", "reporter", "status", "claimed_by"])
    if not os.path.exists(IDS_FILE):
        with open(IDS_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["kind", "next_number"])


def read_rows(file_name):
    """Read a CSV table and return its rows as a list of dictionaries."""
    with open(file_name, "r", newline="") as file:
        return list(csv.DictReader(file))


def write_rows(file_name, fieldnames, rows):
    """Replace a CSV table with the provided headings and rows."""
    with open(file_name, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def valid_date(date_text):
    """Check a date written as YYYY-MM-DD without using an extra library."""
    parts = date_text.split("-")
    if len(parts) != 3 or len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
        return False
    if not parts[0].isdigit() or not parts[1].isdigit() or not parts[2].isdigit():
        return False
    year = int(parts[0])
    month = int(parts[1])
    day = int(parts[2])
    if year < 1 or month < 1 or month > 12:
        return False
    days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if year % 400 == 0 or (year % 4 == 0 and year % 100 != 0):
        days_in_month[1] = 29
    return 1 <= day <= days_in_month[month - 1]


def date_number(date_text):
    """Convert a validated date to a day count so nearby dates can be compared."""
    parts = date_text.split("-")
    year = int(parts[0])
    month = int(parts[1])
    day = int(parts[2])
    total = day
    for earlier_year in range(1, year):
        if earlier_year % 400 == 0 or (earlier_year % 4 == 0 and earlier_year % 100 != 0):
            total += 366
        else:
            total += 365
    days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if year % 400 == 0 or (year % 4 == 0 and year % 100 != 0):
        days_in_month[1] = 29
    for month_index in range(month - 1):
        total += days_in_month[month_index]
    return total


def next_report_id(kind):
    """Return sequential L### or F### IDs; the counter survives report deletion."""
    counters = read_rows(IDS_FILE)
    prefix = "L" if kind == "lost" else "F"
    number = 1
    counter_found = False
    for counter in counters:
        if counter["kind"] == kind:
            number = int(counter["next_number"])
            counter_found = True
    if not counter_found:
        for report in read_rows(REPORTS_FILE):
            suffix = report["id"][1:]
            if report["kind"] == kind and report["id"].startswith(prefix) and suffix.isdigit():
                number = max(number, int(suffix) + 1)
        counters.append({"kind": kind, "next_number": str(number + 1)})
    else:
        for counter in counters:
            if counter["kind"] == kind:
                counter["next_number"] = str(number + 1)
    write_rows(IDS_FILE, ["kind", "next_number"], counters)
    return prefix + str(number).zfill(3)


def register():
    users = read_rows(USERS_FILE)
    username = input("Choose username: ").strip()
    if username == "":
        print("Username cannot be empty.")
        return
    for user in users:
        if user["username"].lower() == username.lower():
            print("That username is already in use.")
            return
    password = input("Choose password: ").strip()
    name = input("Your name: ").strip()
    if password == "" or name == "":
        print("Password and name cannot be empty.")
        return
    users.append({"username": username, "password": password, "name": name})
    write_rows(USERS_FILE, ["username", "password", "name"], users)
    print("Registration complete. You can now log in.")


def login():
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    for user in read_rows(USERS_FILE):
        if user["username"] == username and user["password"] == password:
            print("Welcome, " + user["name"] + "!")
            return username
    print("Login details were not found.")
    return ""


def show_reports(rows):
    if len(rows) == 0:
        print("No reports to show.")
    for report in rows:
        print("ID:", report["id"], "|", report["kind"].upper(), "|", report["item"], "|",
              report["category"], "|", report["location"], "|", report["date"], "|", report["status"])


def add_report(username):
    kind = input("Enter lost or found: ").strip().lower()
    if kind != "lost" and kind != "found":
        print("Please enter lost or found.")
        return
    item = input("Item name: ").strip()
    category = input("Category (for example: electronics, books): ").strip()
    location = input("Campus location: ").strip()
    date = input("Date (YYYY-MM-DD): ").strip()
    details = input("Extra details: ").strip()
    if item == "" or category == "" or location == "" or date == "":
        print("Item, category, location, and date are required.")
        return
    if not valid_date(date):
        print("Date must be a real date in YYYY-MM-DD format.")
        return
    reports = read_rows(REPORTS_FILE)
    new_id = next_report_id(kind)
    reports.append({"id": new_id, "kind": kind, "item": item, "category": category,
                    "location": location, "date": date, "details": details,
                    "reporter": username, "status": "open", "claimed_by": ""})
    fields = ["id", "kind", "item", "category", "location", "date", "details", "reporter", "status", "claimed_by"]
    write_rows(REPORTS_FILE, fields, reports)
    print("Report saved with ID", new_id)
    show_matches(reports[-1], reports)


def score_match(first, second):
    """Return a weighted score from 0 to 100 for a lost/found pair.

    Date points are awarded when dates are within three calendar days.
    """
    score = 0
    if first["item"].lower() == second["item"].lower():
        score += 40
    elif first["item"].lower() in second["item"].lower() or second["item"].lower() in first["item"].lower():
        score += 20
    if first["category"].lower() == second["category"].lower():
        score += 20
    if first["location"].lower() == second["location"].lower():
        score += 25
    if valid_date(first["date"]) and valid_date(second["date"]):
        days_apart = abs(date_number(first["date"]) - date_number(second["date"]))
        if days_apart <= 3:
            score += 15
    return score


def show_matches(report, reports):
    """Display open reports of the opposite type, ranked by score."""
    other_kind = "found" if report["kind"] == "lost" else "lost"
    matches = []
    for other in reports:
        if other["id"] != report["id"] and other["kind"] == other_kind and other["status"] == "open":
            score = score_match(report, other)
            if score > 0:
                matches.append((score, other))
    matches.sort(key=lambda pair: pair[0], reverse=True)
    print("Possible matching reports (name 40%, category 20%, location 25%, date within 3 days 15%):")
    if len(matches) == 0:
        print("No possible matches yet.")
    for score, other in matches:
        print(str(score) + "% match - ID", other["id"], "|", other["item"], "|", other["location"])


def search_reports():
    """Search open reports by a text keyword, exact date, or both."""
    keyword = input("Search item, category, or location (press Enter to skip): ").strip().lower()
    wanted_date = input("Exact date YYYY-MM-DD (press Enter to skip): ").strip()
    if wanted_date != "" and not valid_date(wanted_date):
        print("Date must be a real date in YYYY-MM-DD format.")
        return
    results = []
    for report in read_rows(REPORTS_FILE):
        text_matches = keyword == "" or keyword in report["item"].lower() or keyword in report["category"].lower() or keyword in report["location"].lower()
        date_matches = wanted_date == "" or wanted_date == report["date"]
        if report["status"] == "open" and text_matches and date_matches:
            results.append(report)
    show_reports(results)


def edit_report(username):
    """Let a user edit their own open report; blank answers keep old values."""
    reports = read_rows(REPORTS_FILE)
    show_reports([report for report in reports if report["reporter"] == username and report["status"] == "open"])
    report_id = input("Enter your open report ID to edit: ").strip()
    for report in reports:
        if report["id"] == report_id and report["reporter"] == username and report["status"] == "open":
            print("Press Enter to keep a current value.")
            item = input("Item name [" + report["item"] + "]: ").strip()
            category = input("Category [" + report["category"] + "]: ").strip()
            location = input("Location [" + report["location"] + "]: ").strip()
            date = input("Date YYYY-MM-DD [" + report["date"] + "]: ").strip()
            details = input("Details [" + report["details"] + "]: ").strip()
            if date != "" and not valid_date(date):
                print("Invalid date. No changes were saved.")
                return
            if item != "":
                report["item"] = item
            if category != "":
                report["category"] = category
            if location != "":
                report["location"] = location
            if date != "":
                report["date"] = date
            if details != "":
                report["details"] = details
            fields = ["id", "kind", "item", "category", "location", "date", "details", "reporter", "status", "claimed_by"]
            write_rows(REPORTS_FILE, fields, reports)
            print("Report updated.")
            return
    print("You do not have an open report with that ID.")


def delete_report(username):
    """Delete one of the current user's open reports after confirmation."""
    reports = read_rows(REPORTS_FILE)
    show_reports([report for report in reports if report["reporter"] == username and report["status"] == "open"])
    report_id = input("Enter your open report ID to delete: ").strip()
    answer = input("Delete this report? Type yes to confirm: ").strip().lower()
    if answer != "yes":
        print("Delete cancelled.")
        return
    remaining = []
    deleted = False
    for report in reports:
        if report["id"] == report_id and report["reporter"] == username and report["status"] == "open":
            deleted = True
        else:
            remaining.append(report)
    if deleted:
        fields = ["id", "kind", "item", "category", "location", "date", "details", "reporter", "status", "claimed_by"]
        write_rows(REPORTS_FILE, fields, remaining)
        print("Report deleted.")
    else:
        print("You do not have an open report with that ID.")


def claim_report(username):
    reports = read_rows(REPORTS_FILE)
    show_reports([report for report in reports if report["status"] == "open"])
    report_id = input("Enter the ID of the found item you want to claim: ").strip()
    changed = False
    for report in reports:
        if report["id"] == report_id and report["kind"] == "found" and report["status"] == "open":
            if report["reporter"] == username:
                print("You cannot claim your own report.")
                return
            report["status"] = "claim requested"
            report["claimed_by"] = username
            changed = True
    if changed:
        fields = ["id", "kind", "item", "category", "location", "date", "details", "reporter", "status", "claimed_by"]
        write_rows(REPORTS_FILE, fields, reports)
        print("Claim request saved. Contact the reporter to verify ownership.")
    else:
        print("No open found report with that ID.")


def resolve_claim(username):
    reports = read_rows(REPORTS_FILE)
    found = False
    for report in reports:
        if report["reporter"] == username and report["status"] == "claim requested":
            print("ID", report["id"], "-", report["item"], "claimed by", report["claimed_by"])
            found = True
    if not found:
        print("You have no claim requests.")
        return
    report_id = input("Enter an ID to mark returned, or press Enter to cancel: ").strip()
    if report_id == "":
        return
    for report in reports:
        if report["id"] == report_id and report["reporter"] == username and report["status"] == "claim requested":
            report["status"] = "returned"
            fields = ["id", "kind", "item", "category", "location", "date", "details", "reporter", "status", "claimed_by"]
            write_rows(REPORTS_FILE, fields, reports)
            print("Marked as returned.")
            return
    print("That is not one of your pending claim requests.")


def show_statistics():
    """Count reports overall and group them by category and location."""
    reports = read_rows(REPORTS_FILE)
    lost = 0
    found = 0
    returned = 0
    categories = {}
    locations = {}
    for report in reports:
        if report["kind"] == "lost":
            lost += 1
        if report["kind"] == "found":
            found += 1
        if report["status"] == "returned":
            returned += 1
        category = report["category"].title()
        location = report["location"].title()
        if category in categories:
            categories[category] += 1
        else:
            categories[category] = 1
        if location in locations:
            locations[location] += 1
        else:
            locations[location] = 1
    print("Total reports:", len(reports), "| Lost:", lost, "| Found:", found, "| Returned:", returned)
    print("Reports by category:")
    for category in categories:
        print(" ", category + ":", categories[category])
    print("Reports by location:")
    for location in locations:
        print(" ", location + ":", locations[location])


def user_menu(username):
    while True:
        print("\n1. Add lost/found report\n2. Search open reports\n3. View all reports\n4. Claim found item")
        print("5. Resolve my claim requests\n6. Statistics\n7. Edit my report\n8. Delete my report\n9. Log out")
        choice = input("Choose: ").strip()
        if choice == "1":
            add_report(username)
        elif choice == "2":
            search_reports()
        elif choice == "3":
            show_reports(read_rows(REPORTS_FILE))
        elif choice == "4":
            claim_report(username)
        elif choice == "5":
            resolve_claim(username)
        elif choice == "6":
            show_statistics()
        elif choice == "7":
            edit_report(username)
        elif choice == "8":
            delete_report(username)
        elif choice == "9":
            break
        else:
            print("Choose a number from 1 to 9.")


def main():
    """Prepare local CSV storage and run the sign-in menu until Exit."""
    make_files()
    while True:
        print("\nCAMPUS LOST & FOUND\n1. Register\n2. Log in\n3. Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            register()
        elif choice == "2":
            username = login()
            if username != "":
                user_menu(username)
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Choose 1, 2, or 3.")


main()
