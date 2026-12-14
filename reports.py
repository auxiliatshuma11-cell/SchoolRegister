
import csv

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QDateEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFileDialog, QGroupBox,
    QGridLayout
)

from database import get_classes, attendance_summary


class ReportsWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("School Attendance Reports")
        self.resize(1150, 700)
        self.last_rows = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(12)

        # Title
        title = QLabel("School Attendance Reports")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #174A8B;"
        )
        layout.addWidget(title)

        # Filters
        filters = QHBoxLayout()

        self.class_combo = QComboBox()
        self.class_combo.addItems(get_classes())

        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("yyyy-MM-dd")
        self.start_date.setDate(
            QDate.currentDate().addDays(-6)
        )

        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDisplayFormat("yyyy-MM-dd")
        self.end_date.setDate(QDate.currentDate())

        filters.addWidget(QLabel("Class:"))
        filters.addWidget(self.class_combo)
        filters.addWidget(QLabel("From:"))
        filters.addWidget(self.start_date)
        filters.addWidget(QLabel("To:"))
        filters.addWidget(self.end_date)

        layout.addLayout(filters)

        # Class summary
        summary_box = QGroupBox("Class Attendance Summary")
        summary_grid = QGridLayout(summary_box)

        self.learners_label = QLabel("0")
        self.present_label = QLabel("0")
        self.absent_label = QLabel("0")
        self.late_label = QLabel("0")
        self.excused_label = QLabel("0")
        self.attendance_rate_label = QLabel("0.00%")
        self.marked_days_label = QLabel("0")

        summary_items = [
            ("Learners", self.learners_label),
            ("Present", self.present_label),
            ("Absent", self.absent_label),
            ("Late", self.late_label),
            ("Excused", self.excused_label),
            ("Attendance rate", self.attendance_rate_label),
            ("Marked learner-days", self.marked_days_label),
        ]

        for index, (label_text, value_label) in enumerate(
            summary_items
        ):
            row = index // 4
            column = (index % 4) * 2

            name_label = QLabel(label_text + ":")
            value_label.setStyleSheet(
                "font-size: 17px; font-weight: bold; "
                "color: #174A8B;"
            )

            summary_grid.addWidget(name_label, row, column)
            summary_grid.addWidget(
                value_label, row, column + 1
            )

        layout.addWidget(summary_box)

        # Individual learner table
        self.table = QTableWidget(0, 8)
        self.table.setAlternatingRowColors(True)
        self.table.setHorizontalHeaderLabels([
            "Admission No.",
            "Full Name",
            "Present",
            "Absent",
            "Late",
            "Excused",
            "Marked Days",
            "Attendance %"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        # Buttons
        buttons = QHBoxLayout()

        generate_button = QPushButton("Generate Report")
        generate_button.clicked.connect(self.generate)

        export_button = QPushButton("Export CSV")
        export_button.clicked.connect(self.export_csv)

        buttons.addWidget(generate_button)
        buttons.addWidget(export_button)

        layout.addLayout(buttons)

        self.status_label = QLabel(
            "Choose a class and date range."
        )
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        # Automatically refresh when filters change
        self.class_combo.currentTextChanged.connect(
            self.generate
        )
        self.start_date.dateChanged.connect(self.generate)
        self.end_date.dateChanged.connect(self.generate)

        self.generate()

    def generate(self, *args):
        class_name = self.class_combo.currentText()

        if not class_name:
            self.table.setRowCount(0)
            self.last_rows = []
            self.reset_summary()
            self.status_label.setText(
                "Register a class and learners first."
            )
            return

        start = self.start_date.date().toString("yyyy-MM-dd")
        end = self.end_date.date().toString("yyyy-MM-dd")

        if start > end:
            self.table.setRowCount(0)
            self.last_rows = []
            self.reset_summary()
            self.status_label.setText(
                "The start date must be on or before the end date."
            )
            return

        try:
            records = attendance_summary(
                class_name, start, end
            )

            self.last_rows = []
            totals = {
                "present": 0,
                "absent": 0,
                "late": 0,
                "excused": 0,
                "marked_days": 0
            }

            self.table.setRowCount(len(records))

            for row_index, record in enumerate(records):
                # Existing database function returns:
                # admission no, name, present, absent,
                # late, excused, marked days.
                admission_no = record[0] or ""
                full_name = record[1] or ""

                present = int(record[2] or 0)
                absent = int(record[3] or 0)
                late = int(record[4] or 0)
                excused = int(record[5] or 0)
                marked_days = int(record[6] or 0)

                # Count present and late as attended.
                # Excused days remain separately identified.
                attendance_opportunities = (
                    present + absent + late
                )

                if attendance_opportunities > 0:
                    attendance_rate = (
                        (present + late)
                        / attendance_opportunities
                    ) * 100
                else:
                    attendance_rate = 0.0

                row = [
                    admission_no,
                    full_name,
                    present,
                    absent,
                    late,
                    excused,
                    marked_days,
                    f"{attendance_rate:.2f}%"
                ]

                self.last_rows.append(row)

                for col_index, value in enumerate(row):
                    item = QTableWidgetItem(str(value))
                    self.table.setItem(
                        row_index, col_index, item
                    )

                totals["present"] += present
                totals["absent"] += absent
                totals["late"] += late
                totals["excused"] += excused
                totals["marked_days"] += marked_days

            total_opportunities = (
                totals["present"]
                + totals["absent"]
                + totals["late"]
            )

            if total_opportunities > 0:
                class_rate = (
                    (
                        totals["present"]
                        + totals["late"]
                    )
                    / total_opportunities
                ) * 100
            else:
                class_rate = 0.0

            self.learners_label.setText(
                str(len(self.last_rows))
            )
            self.present_label.setText(
                str(totals["present"])
            )
            self.absent_label.setText(
                str(totals["absent"])
            )
            self.late_label.setText(
                str(totals["late"])
            )
            self.excused_label.setText(
                str(totals["excused"])
            )
            self.attendance_rate_label.setText(
                f"{class_rate:.2f}%"
            )
            self.marked_days_label.setText(
                str(totals["marked_days"])
            )

            self.status_label.setText(
                f"Class: {class_name} | "
                f"Period: {start} to {end} | "
                f"Total learners: {len(self.last_rows)}\n"
                "Attendance rate = (Present + Late) "
                "/ (Present + Absent + Late) x 100. "
                "Excused records are shown separately."
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Report Error",
                f"Could not generate the report:\n{error}"
            )

    def reset_summary(self):
        self.learners_label.setText("0")
        self.present_label.setText("0")
        self.absent_label.setText("0")
        self.late_label.setText("0")
        self.excused_label.setText("0")
        self.attendance_rate_label.setText("0.00%")
        self.marked_days_label.setText("0")

    def export_csv(self):
        if not self.last_rows:
            QMessageBox.information(
                self,
                "No Report",
                "Generate a report with records first."
            )
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Attendance Report",
            "attendance_report.csv",
            "CSV Files (*.csv)"
        )

        if not path:
            return

        if not path.lower().endswith(".csv"):
            path += ".csv"

        try:
            with open(
                path,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:
                writer = csv.writer(file)

                writer.writerow([
                    "Admission Number",
                    "Full Name",
                    "Present",
                    "Absent",
                    "Late",
                    "Excused",
                    "Marked Days",
                    "Attendance Percentage"
                ])

                writer.writerows(self.last_rows)

                writer.writerow([])
                writer.writerow([
                    "Class",
                    self.class_combo.currentText()
                ])
                writer.writerow([
                    "Start Date",
                    self.start_date.date().toString(
                        "yyyy-MM-dd"
                    )
                ])
                writer.writerow([
                    "End Date",
                    self.end_date.date().toString(
                        "yyyy-MM-dd"
                    )
                ])
                writer.writerow([
                    "Class Attendance Rate",
                    self.attendance_rate_label.text()
                ])

            QMessageBox.information(
                self,
                "Export Complete",
                f"Report saved successfully:\n{path}"
            )

        except OSError as error:
            QMessageBox.critical(
                self,
                "Export Failed",
                f"Could not save the report:\n{error}"
            )
