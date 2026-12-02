
# Smart Attendance Tracker

## Project Overview
The **Smart Attendance Tracker** is a Python-based project that automates student attendance analysis. It reads attendance records from a CSV file, validates student roll numbers, calculates attendance percentages, identifies students whose attendance is below 75%, and generates charts and reports.

The project uses object-oriented programming concepts to make attendance management more organized and efficient.

## Objectives
- Manage students and courses using Python classes and objects.
- Store attendance records using dictionaries and lists.
- Read and write attendance data using CSV files.
- Validate roll numbers and handle invalid entries with a custom exception.
- Calculate student-wise, subject-wise, and day-wise attendance.
- Identify students with attendance below the 75% requirement.
- Generate charts and written reports automatically.

## Features
- **CSV File Handling:** Loads attendance data and saves reports.
- **Roll Number Validation:** Checks whether roll numbers are within the valid range.
- **Attendance Calculation:** Calculates percentages for students, subjects, and class days.
- **Defaulter Identification:** Lists students whose attendance is below 75%.
- **Data Visualization:** Creates five charts using Matplotlib.
- **Automatic Reports:** Generates summary CSV files, a defaulters list, and a text conclusion.
- **Exception Handling:** Uses a custom InvalidRollNumberError for invalid roll numbers.

## Dataset
The project uses a synthetically generated dataset created with generate_dataset.py (random seed 42). The figures are illustrative.

| Item | Details |
|---|---|
| Students | 80 |
| Roll Numbers | 2601840101–2601840180 |
| Subjects | 5 |
| Class Days | 30 weekdays starting 7 September 2026 |
| Records | 400 student-subject rows |
| Attendance Format | 1 = Present, 0 = Absent |
| Defaulter Threshold | Below 75% |

### Subjects
1. DS101 – Python Programming
2. DS102 – Statistics
3. DS103 – Linear Algebra
4. DS104 – Database Systems
5. DS105 – Communication Skills

## Technologies Used
- Python
- Object-Oriented Programming (OOP)
- CSV File Handling
- Regular Expressions
- Exception Handling
- Matplotlib
- Data Analysis and Visualization

## Project Structure

```text
Smart_Attendance_Tracker/
│
├── generate_dataset.py
├── smart_attendance_tracker.py
├── attendance_dataset.csv
├── attendance_saved.csv
├── student_attendance_summary.csv
├── defaulters_list.csv
├── text.txt
└── charts/
    └── Five generated chart images
```

## How to Run the Project

### 1. Install Python
Install Python 3 on your computer.

### 2. Install Matplotlib
Open the terminal and run:

```bash
pip install matplotlib
```

### 3. Generate the Dataset
Run:

```bash
python generate_dataset.py
```

This creates the synthetic attendance dataset.

### 4. Run the Attendance Tracker
Run:

```bash
python smart_attendance_tracker.py
```

The program loads the attendance data, calculates percentages, identifies defaulters, and generates reports and charts.

## Charts and Analysis

The project generates five visualizations:

1. Subject-wise average attendance bar chart.
2. Defaulters per subject bar chart.
3. Distribution of student attendance histogram.
4. Overall day-wise attendance trend line chart.
5. Day-wise attendance trend by subject.

## Key Findings

- Overall average attendance: **77.54%**
- Students below 75% attendance: **29 out of 80 (36.2%)**
- Best-attended subject: **DS105 – Communication Skills (82.21%)**
- Lowest-attended subject: **DS102 – Statistics (71.46%)**
- Attendance dips were observed on Mondays, Fridays, and during the mid-term holiday period.

## Recommendations

- Send early warnings to students approaching the 75% attendance limit.
- Give additional attention to Statistics and Monday and Friday sessions.
- Run the tracker weekly to identify attendance problems early.

## Conclusion

The Smart Attendance Tracker replaces manual attendance calculations with an automated and error-checked process. It combines object-oriented programming, dictionaries, CSV file handling, custom exceptions, percentage calculations, and Matplotlib visualizations.

The dataset used in this project is synthetic, so the results are illustrative. The program can also work with real attendance records when they follow the same CSV format.

## Author

**Garv Saini**

Course: B.Sc. Data Science

Subject: Python Programming
