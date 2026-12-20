# Student Attendance Management System

A beginner-friendly attendance application made with Python, Streamlit, SQLite, and Pandas. It follows the structure and technology used in the supplied Student Result Management System project.

## Features
- Add student details (roll number, name, class/section).
- Mark daily attendance as Present, Absent, or Late.
- Update attendance for a student and date.
- View records within a date range.
- Search by roll number or student name.
- Calculate attendance percentages.
- View a dashboard and attendance chart.
- Export attendance records and reports to CSV.

## Folder structure
```text
student_attendance_management_system/
├── app.py
├── requirements.txt
└── README.md
```

The `attendance.db` database is created automatically the first time the app runs.

## Requirements
- Python 3.9 or newer
- pip
- Internet connection to install packages

## Setup and run

### Windows (Command Prompt)
```bat
cd student_attendance_management_system
py -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

### macOS / Linux
```bash
cd student_attendance_management_system
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown by Streamlit (usually `http://localhost:8501`) in your browser.

## How to use
1. Open **Add Student** and save each student's details.
2. Open **Mark Attendance**, choose a date, select a status for each student, and save.
3. Open **Attendance Records** to view or download records.
4. Open **Attendance Report** to see each student's attendance summary and percentage.
5. Use **Search Student** to find a student and view their attendance history.

## Attendance percentage
This project counts Present and Late as attended:

`(Present days + Late days) / Total marked days * 100`

A day is included in the total only after an attendance record has been saved for that student.

## Notes
- Roll numbers must be unique.
- Attendance is stored locally in `attendance.db`.
- Saving attendance again for the same student and date updates the existing record.
- This is a learning project and is not intended as a production student information system.
