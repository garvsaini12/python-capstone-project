"""
generate_dataset.py
Creates a synthetic attendance dataset for 80 students x 5 courses x 30 class days.
Output : attendance_dataset.csv  (wide format: one row per student per course)
         1 = Present, 0 = Absent
"""
import csv
import random
from datetime import date, timedelta

random.seed(42)

FIRST = ["Aarav", "Vivaan", "Aditya", "Arjun", "Rohan", "Kabir", "Ishaan", "Yash", "Dev", "Karan",
         "Ananya", "Diya", "Saanvi", "Priya", "Riya", "Meera", "Kavya", "Nisha", "Pooja", "Sneha",
         "Harsh", "Manav", "Nikhil", "Tanmay", "Varun", "Aman", "Rahul", "Sahil", "Mohit", "Ayush"]
LAST = ["Sharma", "Verma", "Gupta", "Singh", "Mehta", "Kapoor", "Malhotra", "Joshi", "Rawat", "Bisht",
        "Negi", "Chauhan", "Bhatt", "Saxena", "Tiwari", "Mishra", "Pandey", "Khanna", "Arora", "Bansal"]

COURSES = [
    ("DS101", "Python Programming", +0.03),
    ("DS102", "Statistics", -0.06),
    ("DS103", "Linear Algebra", -0.03),
    ("DS104", "Database Systems", +0.02),
    ("DS105", "Communication Skills", +0.04),
]

N_STUDENTS = 80
N_DAYS = 30
START_ROLL = 2601840101          # 2601840101 ... 2601840180


def class_dates(n, start=date(2026, 9, 7)):
    """First n weekdays (Mon-Fri) starting from `start`."""
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def day_effect(d, idx):
    eff = 0.0
    if d.weekday() == 0:
        eff -= 0.05            # Monday blues
    if d.weekday() == 4:
        eff -= 0.08            # Friday dip
    if 14 <= idx <= 16:
        eff -= 0.10            # festival / bridge-holiday week
    if idx >= 24:
        eff -= 0.04            # end-of-term fatigue
    return eff


def main():
    names = set()
    while len(names) < N_STUDENTS:
        names.add(f"{random.choice(FIRST)} {random.choice(LAST)}")
    names = sorted(names)
    random.shuffle(names)

    dates = class_dates(N_DAYS)
    header = ["roll_no", "name", "course_code", "course_name"] + [d.isoformat() for d in dates]

    with open("attendance_dataset.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for i, name in enumerate(names):
            roll = str(START_ROLL + i)
            base = random.betavariate(9, 2)          # student's general regularity
            for code, cname, c_bias in COURSES:
                row = [roll, name, code, cname]
                for idx, d in enumerate(dates):
                    p = min(0.99, max(0.05, base + c_bias + day_effect(d, idx)))
                    row.append(1 if random.random() < p else 0)
                w.writerow(row)
    print("attendance_dataset.csv created:", N_STUDENTS * len(COURSES), "rows")


if __name__ == "__main__":
    main()
