"""
Smart Attendance Tracker
------------------------
Concepts covered
  Unit A : Classes (Student, Course, AttendanceTracker)
           Attendance stored as a dict of lists  {roll_no: [1, 0, 1, ...]}
           Data saved to / loaded from CSV
           Custom exception  InvalidRollNumberError
  Unit B : Attendance % per student, defaulter list (< 75 %),
           bar chart by subject, day-wise trend line
"""
import csv
import re
import matplotlib
matplotlib.use("Agg")                      # save charts without needing a display
import matplotlib.pyplot as plt

THRESHOLD = 75.0                           # minimum attendance %
ROLL_PATTERN = re.compile(r"^26018401(0[1-9]|[1-7][0-9]|80)$")   # 2601840101 - 2601840180


# ----------------------------------------------------------------------
# Custom exception
# ----------------------------------------------------------------------
class InvalidRollNumberError(Exception):
    """Raised when a roll number is not a valid 10-digit roll of this section."""

    def __init__(self, roll_no, message="Invalid roll number"):
        self.roll_no = roll_no
        self.message = f"{message}: '{roll_no}' (expected 2601840101 - 2601840180)"
        super().__init__(self.message)


def validate_roll(roll_no):
    roll_no = str(roll_no).strip()
    if not ROLL_PATTERN.match(roll_no):
        raise InvalidRollNumberError(roll_no)
    return roll_no


# ----------------------------------------------------------------------
# Class: Student
# ----------------------------------------------------------------------
class Student:
    def __init__(self, roll_no, name):
        self.roll_no = validate_roll(roll_no)      # may raise InvalidRollNumberError
        self.name = name

    def __str__(self):
        return f"{self.roll_no} - {self.name}"


# ----------------------------------------------------------------------
# Class: Course  (attendance = dict of lists)
# ----------------------------------------------------------------------
class Course:
    def __init__(self, code, name, dates):
        self.code = code
        self.name = name
        self.dates = list(dates)               # class dates
        self.attendance = {}                   # {roll_no: [1, 0, 1, ...]}

    def mark(self, student, records):
        """Store the full attendance list (1 = present, 0 = absent) for a student."""
        if len(records) != len(self.dates):
            raise ValueError("Attendance length does not match number of classes")
        self.attendance[student.roll_no] = list(records)

    def percentage(self, roll_no):
        validate_roll(roll_no)
        rec = self.attendance.get(roll_no, [])
        return round(100 * sum(rec) / len(rec), 2) if rec else 0.0

    def average_percentage(self):
        if not self.attendance:
            return 0.0
        return round(sum(self.percentage(r) for r in self.attendance) / len(self.attendance), 2)

    def daywise_percentage(self):
        """% of students present on each class date."""
        n = len(self.attendance)
        return [round(100 * sum(rec[i] for rec in self.attendance.values()) / n, 2)
                for i in range(len(self.dates))]


# ----------------------------------------------------------------------
# Class: AttendanceTracker
# ----------------------------------------------------------------------
class AttendanceTracker:
    def __init__(self):
        self.students = {}                     # {roll_no: Student}
        self.courses = {}                      # {code: Course}

    # ---------- load / save CSV ----------
    def load_csv(self, filename):
        with open(filename, newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            dates = header[4:]
            for row in reader:
                roll, name, code, cname = row[:4]
                try:
                    student = Student(roll, name)
                except InvalidRollNumberError as err:
                    print("Skipping row ->", err)
                    continue
                self.students[student.roll_no] = student
                course = self.courses.setdefault(code, Course(code, cname, dates))
                course.mark(student, [int(x) for x in row[4:]])

    def save_csv(self, filename):
        """Write attendance (dict of lists) back to CSV."""
        any_course = next(iter(self.courses.values()))
        with open(filename, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["roll_no", "name", "course_code", "course_name"] + any_course.dates)
            for code, course in self.courses.items():
                for roll, rec in course.attendance.items():
                    w.writerow([roll, self.students[roll].name, code, course.name] + rec)

    # ---------- analysis ----------
    def student_percentages(self):
        """Overall attendance % per student (all subjects combined)."""
        result = {}
        for roll in self.students:
            present = total = 0
            for c in self.courses.values():
                rec = c.attendance.get(roll, [])
                present += sum(rec)
                total += len(rec)
            result[roll] = round(100 * present / total, 2) if total else 0.0
        return result

    def subject_wise(self, roll):
        return {code: c.percentage(roll) for code, c in self.courses.items()}

    def defaulters(self, threshold=THRESHOLD):
        pct = self.student_percentages()
        return sorted(((r, self.students[r].name, p) for r, p in pct.items() if p < threshold),
                      key=lambda x: x[2])

    def overall_daywise(self):
        n_days = len(next(iter(self.courses.values())).dates)
        n_courses = len(self.courses)
        out = []
        for i in range(n_days):
            vals = [c.daywise_percentage()[i] for c in self.courses.values()]
            out.append(round(sum(vals) / n_courses, 2))
        return out

    def save_reports(self):
        pct = self.student_percentages()
        with open("student_attendance_summary.csv", "w", newline="") as f:
            w = csv.writer(f)
            codes = list(self.courses)
            w.writerow(["roll_no", "name"] + codes + ["overall_%", "status"])
            for roll, s in self.students.items():
                sub = self.subject_wise(roll)
                status = "DEFAULTER" if pct[roll] < THRESHOLD else "OK"
                w.writerow([roll, s.name] + [sub[c] for c in codes] + [pct[roll], status])
        with open("defaulters_list.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["roll_no", "name", "overall_%"])
            w.writerows(self.defaulters())

    # ---------- charts ----------
    def chart_subject_bar(self, filename="chart_subject_attendance.png"):
        codes = list(self.courses)
        avgs = [self.courses[c].average_percentage() for c in codes]
        colors = ["#2e7d32" if a >= THRESHOLD else "#c62828" for a in avgs]
        plt.figure(figsize=(8, 5))
        bars = plt.bar([f"{c}\n{self.courses[c].name}" for c in codes], avgs, color=colors)
        plt.axhline(THRESHOLD, color="black", linestyle="--", label=f"{THRESHOLD:.0f}% requirement")
        for b, v in zip(bars, avgs):
            plt.text(b.get_x() + b.get_width() / 2, v + 0.8, f"{v}%", ha="center", fontsize=9)
        plt.ylim(0, 100)
        plt.ylabel("Average attendance (%)")
        plt.title("Subject-wise Average Attendance")
        plt.legend()
        plt.tight_layout()
        plt.savefig(filename, dpi=150)
        plt.close()

    def chart_daywise_trend(self, filename="chart_daywise_trend.png"):
        dates = next(iter(self.courses.values())).dates
        trend = self.overall_daywise()
        plt.figure(figsize=(10, 5))
        plt.plot(range(len(dates)), trend, marker="o", color="#1565c0", label="All subjects")
        plt.axhline(THRESHOLD, color="red", linestyle="--", label=f"{THRESHOLD:.0f}% line")
        step = 3
        plt.xticks(range(0, len(dates), step), [d[5:] for d in dates[::step]], rotation=45)
        plt.xlabel("Class date (MM-DD)")
        plt.ylabel("Students present (%)")
        plt.ylim(40, 100)
        plt.title("Day-wise Attendance Trend")
        plt.grid(alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.savefig(filename, dpi=150)
        plt.close()

    def chart_subject_trends(self, filename="chart_subject_daywise_trend.png"):
        dates = next(iter(self.courses.values())).dates
        plt.figure(figsize=(10, 5))
        for code, c in self.courses.items():
            plt.plot(range(len(dates)), c.daywise_percentage(), label=f"{code} {c.name}", linewidth=1.5)
        step = 3
        plt.xticks(range(0, len(dates), step), [d[5:] for d in dates[::step]], rotation=45)
        plt.xlabel("Class date (MM-DD)")
        plt.ylabel("Students present (%)")
        plt.title("Day-wise Attendance Trend by Subject")
        plt.grid(alpha=0.3)
        plt.legend(fontsize=8)
        plt.tight_layout()
        plt.savefig(filename, dpi=150)
        plt.close()

    def chart_distribution(self, filename="chart_student_distribution.png"):
        vals = list(self.student_percentages().values())
        plt.figure(figsize=(8, 5))
        plt.hist(vals, bins=10, color="#6a1b9a", edgecolor="white")
        plt.axvline(THRESHOLD, color="red", linestyle="--", label=f"{THRESHOLD:.0f}% requirement")
        plt.xlabel("Overall attendance (%)")
        plt.ylabel("Number of students")
        plt.title("Distribution of Student Attendance")
        plt.legend()
        plt.tight_layout()
        plt.savefig(filename, dpi=150)
        plt.close()

    def chart_defaulters_by_subject(self, filename="chart_defaulters_by_subject.png"):
        codes = list(self.courses)
        counts = [sum(1 for r in self.students if self.courses[c].percentage(r) < THRESHOLD)
                  for c in codes]
        plt.figure(figsize=(8, 5))
        bars = plt.bar(codes, counts, color="#ef6c00")
        for b, v in zip(bars, counts):
            plt.text(b.get_x() + b.get_width() / 2, v + 0.5, str(v), ha="center")
        plt.ylabel("Students below 75%")
        plt.title("Defaulters per Subject")
        plt.tight_layout()
        plt.savefig(filename, dpi=150)
        plt.close()


# ----------------------------------------------------------------------
# Conclusion text (built from real computed numbers)
# ----------------------------------------------------------------------
def write_conclusion(tracker, filename="text.txt"):
    pct = tracker.student_percentages()
    overall = round(sum(pct.values()) / len(pct), 2)
    defs = tracker.defaulters()
    sub_avg = {c: tracker.courses[c].average_percentage() for c in tracker.courses}
    best = max(sub_avg, key=sub_avg.get)
    worst = min(sub_avg, key=sub_avg.get)
    trend = tracker.overall_daywise()
    dates = next(iter(tracker.courses.values())).dates
    low_i = trend.index(min(trend))
    high_i = trend.index(max(trend))
    sub_def = {c: sum(1 for r in tracker.students if tracker.courses[c].percentage(r) < THRESHOLD)
               for c in tracker.courses}
    lowest3 = defs[:3]

    lines = [
        "CONCLUSION - SMART ATTENDANCE TRACKER",
        "=" * 40,
        "",
        f"The Smart Attendance Tracker was built using object-oriented Python (Student, Course and "
        f"AttendanceTracker classes). Attendance of {len(tracker.students)} students across "
        f"{len(tracker.courses)} subjects and {len(dates)} class days was stored as a dict of lists, "
        "loaded from and saved to CSV files, and checked using the custom exception "
        "InvalidRollNumberError, which rejects any roll number outside the valid range.",
        "",
        "KEY FINDINGS",
        f"1. Overall average attendance of the section is {overall}%.",
        f"2. {len(defs)} out of {len(tracker.students)} students ({round(100 * len(defs) / len(tracker.students), 1)}%) "
        f"are defaulters, i.e. below the {THRESHOLD:.0f}% requirement.",
        f"3. Best attended subject: {best} {tracker.courses[best].name} ({sub_avg[best]}%). "
        f"Weakest attended subject: {worst} {tracker.courses[worst].name} ({sub_avg[worst]}%).",
        "4. Defaulters per subject: " + ", ".join(f"{c} = {n}" for c, n in sub_def.items()) + ".",
        f"5. Day-wise trend: attendance was highest on {dates[high_i]} ({trend[high_i]}%) and lowest on "
        f"{dates[low_i]} ({trend[low_i]}%). Mondays, Fridays, the mid-term holiday week and the end of "
        "term show visible dips.",
    ]
    if lowest3:
        lines.append("6. Lowest attendance: " + "; ".join(f"{n} ({r}) - {p}%" for r, n, p in lowest3) + ".")
    lines += [
        "",
        "RECOMMENDATIONS",
        "- Send early warnings to students approaching 75% so they can recover before the term ends.",
        f"- Give extra attention to {worst}, where attendance is lowest, and to Monday/Friday sessions.",
        "- Run the tracker every week instead of at the end of the term so defaulters are caught early.",
        "",
        "Overall, the tracker replaces manual calculation with an automated, error-checked process and "
        "gives teachers clear charts and lists to act on.",
        "",
        "Note: the dataset is synthetic (generated for this project), so the figures are illustrative.",
    ]
    with open(filename, "w") as f:
        f.write("\n".join(lines) + "\n")


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------
def main():
    tracker = AttendanceTracker()
    tracker.load_csv("attendance_dataset.csv")
    print(f"Loaded {len(tracker.students)} students, {len(tracker.courses)} courses")

    # --- custom exception demo ---
    for bad in ["12AB", "2601840999", "2601840101"]:
        try:
            s = Student(bad, "Test User")
            print("Valid roll number accepted:", s)
        except InvalidRollNumberError as err:
            print("Caught InvalidRollNumberError ->", err)

    # --- attendance % per student ---
    pct = tracker.student_percentages()
    print("\nAttendance % (first 5 students):")
    for roll in list(pct)[:5]:
        print(f"  {str(tracker.students[roll]):<35} {pct[roll]}%")

    # --- defaulters ---
    defs = tracker.defaulters()
    print(f"\nDefaulters (below {THRESHOLD:.0f}%): {len(defs)}")
    for roll, name, p in defs:
        print(f"  {roll}  {name:<22} {p}%")

    # --- save outputs ---
    tracker.save_csv("attendance_saved.csv")
    tracker.save_reports()

    # --- graphs ---
    tracker.chart_subject_bar()
    tracker.chart_daywise_trend()
    tracker.chart_subject_trends()
    tracker.chart_distribution()
    tracker.chart_defaulters_by_subject()

    write_conclusion(tracker)
    print("\nFiles created: attendance_saved.csv, student_attendance_summary.csv, defaulters_list.csv,")
    print("5 chart PNGs and text.txt (conclusion)")


if __name__ == "__main__":
    main()
