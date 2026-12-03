
from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QDateEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox
)

from database import (
    get_classes,
    get_attendance,
    save_attendance,
    get_daily_summary
)


class AttendanceWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Daily Attendance Register")
        self.resize(900, 600)

        layout = QVBoxLayout(self)

        title = QLabel("Daily Attendance Register")
        title.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: #174A8B;"
        )
        layout.addWidget(title)

        filters = QHBoxLayout()

        self.class_combo = QComboBox()
        self.class_combo.addItems(get_classes())

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        self.date_input.setDate(QDate.currentDate())

        filters.addWidget(QLabel("Class:"))
        filters.addWidget(self.class_combo)
        filters.addWidget(QLabel("Date:"))
        filters.addWidget(self.date_input)
        layout.addLayout(filters)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([
            "Learner ID", "Admission No.", "Full Name", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        layout.addWidget(self.table)

        buttons = QHBoxLayout()

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.load_register)

        save_button = QPushButton("Save Attendance")
        save_button.clicked.connect(self.save_register)

        buttons.addWidget(refresh_button)
        buttons.addWidget(save_button)
        layout.addLayout(buttons)

        self.summary_label = QLabel()
        layout.addWidget(self.summary_label)

        self.class_combo.currentTextChanged.connect(self.load_register)
        self.date_input.dateChanged.connect(self.load_register)

        self.load_register()

    def load_register(self, *args):
        class_name = self.class_combo.currentText()
        date_text = self.date_input.date().toString("yyyy-MM-dd")

        if not class_name:
            self.table.setRowCount(0)
            self.summary_label.setText(
                "Register learners first to create a class register."
            )
            return

        records = get_attendance(class_name, date_text)
        self.table.setRowCount(len(records))

        for row, record in enumerate(records):
            learner_id, admission, name, saved_status = record

            self.table.setItem(
                row, 0, QTableWidgetItem(str(learner_id))
            )
            self.table.setItem(
                row, 1, QTableWidgetItem(admission)
            )
            self.table.setItem(
                row, 2, QTableWidgetItem(name)
            )

            combo = QComboBox()
            combo.addItems(["Present", "Absent", "Late", "Excused"])

            if saved_status:
                combo.setCurrentText(saved_status)

            self.table.setCellWidget(row, 3, combo)

        self.update_summary()

    def update_summary(self):
        if not self.class_combo.currentText():
            return

        counts = get_daily_summary(
            self.class_combo.currentText(),
            self.date_input.date().toString("yyyy-MM-dd")
        ) or (0, 0, 0, 0)

        values = [int(value or 0) for value in counts]

        self.summary_label.setText(
            f"Present: {values[0]}    "
            f"Absent: {values[1]}    "
            f"Late: {values[2]}    "
            f"Excused: {values[3]}"
        )

    def save_register(self):
        date_text = self.date_input.date().toString("yyyy-MM-dd")
        records = []

        for row in range(self.table.rowCount()):
            learner_id = int(self.table.item(row, 0).text())
            status = self.table.cellWidget(row, 3).currentText()
            records.append((learner_id, status))

        success, message = save_attendance(date_text, records)

        if success:
            QMessageBox.information(self, "Attendance", message)
            self.update_summary()
        else:
            QMessageBox.critical(self, "Error", message)
