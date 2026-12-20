import sqlite3
from pathlib import Path
from datetime import date, timedelta

import pandas as pd
import streamlit as st

DB_PATH = Path(__file__).with_name("attendance.db")

st.set_page_config(
    page_title="Student Attendance Management",
    page_icon="📋",
    layout="wide"
)


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                class_name TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                attendance_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Present', 'Absent', 'Late')),
                UNIQUE(student_id, attendance_date),
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
        """)
        conn.commit()


def load_students():
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM students ORDER BY roll_no", conn
        )


def load_attendance(start_date=None, end_date=None):
    query = """
        SELECT students.roll_no, students.name, students.class_name,
               attendance.attendance_date, attendance.status
        FROM attendance
        JOIN students ON students.id = attendance.student_id
    """
    params = []
    conditions = []
    if start_date:
        conditions.append("attendance.attendance_date >= ?")
        params.append(start_date)
    if end_date:
        conditions.append("attendance.attendance_date <= ?")
        params.append(end_date)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY attendance.attendance_date DESC, students.roll_no"

    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


initialize_database()

st.title("📋 Student Attendance Management System")
st.caption("A simple Python + Streamlit project to manage students and daily attendance.")

menu = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Add Student", "Mark Attendance", "Attendance Records",
     "Attendance Report", "Search Student", "About Project"]
)

if menu == "Dashboard":
    students = load_students()
    records = load_attendance()
    today_text = date.today().isoformat()
    today_records = records[records["attendance_date"] == today_text] if not records.empty else records

    st.subheader("Dashboard")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Students", len(students))
    c2.metric("Marked Today", len(today_records))
    c3.metric("Present Today", int((today_records["status"] == "Present").sum()) if not today_records.empty else 0)
    c4.metric("Absent Today", int((today_records["status"] == "Absent").sum()) if not today_records.empty else 0)

    st.markdown("### Today's attendance")
    if today_records.empty:
        st.info("No attendance has been marked today.")
    else:
        st.dataframe(today_records, use_container_width=True, hide_index=True)

elif menu == "Add Student":
    st.subheader("Add a New Student")
    with st.form("student_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        roll_no = col1.text_input("Roll Number", placeholder="e.g. CIT-001")
        name = col2.text_input("Student Name")
        class_name = st.text_input("Class / Section", placeholder="e.g. CIT-1A")
        submitted = st.form_submit_button("Save Student", type="primary")

    if submitted:
        if not roll_no.strip() or not name.strip() or not class_name.strip():
            st.error("Please fill in all fields.")
        else:
            try:
                with get_connection() as conn:
                    conn.execute(
                        "INSERT INTO students (roll_no, name, class_name) VALUES (?, ?, ?)",
                        (roll_no.strip(), name.strip(), class_name.strip())
                    )
                    conn.commit()
                st.success(f"Student {name.strip()} was saved successfully.")
            except sqlite3.IntegrityError:
                st.error("This roll number already exists. Please use a unique roll number.")

elif menu == "Mark Attendance":
    st.subheader("Mark Daily Attendance")
    students = load_students()
    selected_date = st.date_input("Attendance Date", value=date.today())

    if students.empty:
        st.info("Please add students before marking attendance.")
    else:
        date_text = selected_date.isoformat()
        with get_connection() as conn:
            existing = pd.read_sql_query(
                "SELECT student_id, status FROM attendance WHERE attendance_date = ?",
                conn, params=(date_text,)
            )

        existing_status = dict(zip(existing["student_id"], existing["status"]))
        st.caption("Choose a status for each student, then save attendance.")
        with st.form("attendance_form"):
            selected_status = {}
            for _, student in students.iterrows():
                student_id = int(student["id"])
                default = existing_status.get(student_id, "Present")
                options = ["Present", "Absent", "Late"]
                selected_status[student_id] = st.selectbox(
                    f'{student["roll_no"]} - {student["name"]}',
                    options,
                    index=options.index(default),
                    key=f"status_{student_id}"
                )
            save = st.form_submit_button("Save Attendance", type="primary")

        if save:
            with get_connection() as conn:
                for student_id, status in selected_status.items():
                    conn.execute("""
                        INSERT INTO attendance (student_id, attendance_date, status)
                        VALUES (?, ?, ?)
                        ON CONFLICT(student_id, attendance_date)
                        DO UPDATE SET status = excluded.status
                    """, (student_id, date_text, status))
                conn.commit()
            st.success(f"Attendance saved for {selected_date.strftime('%d %b %Y')}.")

elif menu == "Attendance Records":
    st.subheader("All Attendance Records")
    col1, col2 = st.columns(2)
    start_date = col1.date_input("From Date", value=date.today() - timedelta(days=30), key="records_start")
    end_date = col2.date_input("To Date", value=date.today(), key="records_end")

    if start_date > end_date:
        st.error("From Date cannot be after To Date.")
    else:
        records = load_attendance(start_date.isoformat(), end_date.isoformat())
        if records.empty:
            st.info("No attendance records found for this date range.")
        else:
            st.dataframe(records, use_container_width=True, hide_index=True)
            csv = records.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Download Attendance as CSV",
                csv,
                "attendance_records.csv",
                "text/csv"
            )

elif menu == "Attendance Report":
    st.subheader("Student Attendance Report")
    students = load_students()
    if students.empty:
        st.info("No students available. Add a student first.")
    else:
        records = load_attendance()
        if records.empty:
            st.info("No attendance has been marked yet.")
        else:
            summary = records.groupby(["roll_no", "name", "class_name"]).agg(
                Total_Days=("status", "count"),
                Present=("status", lambda values: (values == "Present").sum()),
                Absent=("status", lambda values: (values == "Absent").sum()),
                Late=("status", lambda values: (values == "Late").sum())
            ).reset_index()
            summary["Attendance_Percentage"] = (
                summary["Present"] + summary["Late"]
            ) / summary["Total_Days"] * 100
            summary["Attendance_Percentage"] = summary["Attendance_Percentage"].round(2)

            st.dataframe(summary, use_container_width=True, hide_index=True)
            csv = summary.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Download Attendance Report",
                csv,
                "attendance_report.csv",
                "text/csv"
            )

            st.markdown("### Attendance percentage")
            chart_data = summary.set_index("roll_no")[["Attendance_Percentage"]]
            st.bar_chart(chart_data)

elif menu == "Search Student":
    st.subheader("Search Student")
    query = st.text_input("Enter Roll Number or Student Name")
    if query.strip():
        students = load_students()
        found = students[
            students["roll_no"].str.contains(query.strip(), case=False, na=False)
            | students["name"].str.contains(query.strip(), case=False, na=False)
        ]
        if found.empty:
            st.warning("No matching student found.")
        else:
            st.dataframe(found, use_container_width=True, hide_index=True)
            records = load_attendance()
            matched_rolls = found["roll_no"].tolist()
            student_records = records[records["roll_no"].isin(matched_rolls)]
            st.markdown("### Attendance history")
            if student_records.empty:
                st.info("No attendance records for this student.")
            else:
                st.dataframe(student_records, use_container_width=True, hide_index=True)

elif menu == "About Project":
    st.subheader("About This Project")
    st.write("""
    **Student Attendance Management System** is a beginner-friendly application
    built with Python. It uses Streamlit for the web interface, SQLite for storing
    student and attendance records, and Pandas for reports and CSV exports.

    **Main features**
    - Add student details with a unique roll number.
    - Mark students Present, Absent, or Late for a selected date.
    - Update attendance if a record for that date already exists.
    - View attendance records by date range.
    - Search students by roll number or name.
    - Calculate each student's attendance percentage.
    - Download attendance records and reports as CSV files.
    """)
    st.markdown("**Attendance percentage:** (Present days + Late days) ÷ Total marked days × 100.")
    st.caption("This is a local learning project, not a production school information system.")
