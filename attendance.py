
from PySide6.QtCore import QDate
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QDateEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox
)

from database import (
    get_classes,
    get_attendance,
    save_attendance
)


class AttendanceWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Daily Attendance Register")
        self.resize(900, 600)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(12)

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
        filters.addWidget(QLabel("Show:"))
        self.status_filter = QComboBox()
        self.status_filter.addItems([
            "All", "Present", "Absent", "Late", "Excused", "Unmarked"
        ])
        filters.addWidget(self.status_filter)
        layout.addLayout(filters)

        self.table = QTableWidget(0, 4)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(
            self.table.SelectionBehavior.SelectRows
        )
        self.table.setHorizontalHeaderLabels([
            "Learner ID", "Admission No.", "Full Name", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setColumnHidden(0, True)
        layout.addWidget(self.table)

        buttons = QHBoxLayout()

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.load_register)

        save_button = QPushButton("Save Attendance")
        save_button.clicked.connect(self.save_register)
        save_button.setObjectName("primaryButton")

        buttons.addWidget(refresh_button)
        buttons.addWidget(save_button)
        layout.addLayout(buttons)

        self.summary_label = QLabel()
        self.summary_label.setStyleSheet(
            "padding: 12px; background: #edf3fa; "
            "border-radius: 8px;"
        )
        layout.addWidget(self.summary_label)

        self.class_combo.currentTextChanged.connect(self.load_register)
        self.date_input.dateChanged.connect(self.load_register)
        self.status_filter.currentTextChanged.connect(self.apply_status_filter)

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
            combo.addItems([
                "Unmarked", "Present", "Absent", "Late", "Excused"
            ])

            if saved_status:
                combo.setCurrentText(saved_status)

            self.table.setCellWidget(row, 3, combo)
            combo.currentTextChanged.connect(
                lambda _status, table_row=row: self.status_changed(table_row)
            )
            self.style_status_row(row, combo.currentText())

        self.apply_status_filter()
        self.update_summary()

    def status_changed(self, row):
        status_combo = self.table.cellWidget(row, 3)
        if status_combo is None:
            return

        status = status_combo.currentText()
        self.style_status_row(row, status)
        self.apply_status_filter()

        self.update_summary()

    def style_status_row(self, row, status):
        colors = {
            "Present": ("#e5f4e8", "#237a32"),
            "Absent": ("#fdebea", "#b42318"),
            "Late": ("#fff3d6", "#9a6700"),
            "Excused": ("#edf1f7", "#526477"),
            "Unmarked": ("#ffffff", "#526477"),
        }
        background, foreground = colors.get(
            status, ("#ffffff", "#25364a")
        )

        for column in range(self.table.columnCount()):
            item = self.table.item(row, column)
            if item is not None:
                item.setBackground(QBrush(QColor(background)))
                item.setForeground(QBrush(QColor(foreground)))

        status_combo = self.table.cellWidget(row, 3)
        if status_combo is not None:
            status_combo.setStyleSheet(
                f"background: {background}; color: {foreground}; "
                "font-weight: bold;"
            )

    def apply_status_filter(self, *args):
        selected = self.status_filter.currentText()
        visible = 0

        for row in range(self.table.rowCount()):
            status_combo = self.table.cellWidget(row, 3)
            status = (
                status_combo.currentText()
                if status_combo is not None
                else "Unmarked"
            )
            show_row = selected == "All" or selected == status
            self.table.setRowHidden(row, not show_row)
            if show_row:
                visible += 1

        self.summary_label.setProperty("visibleCount", visible)

    def update_summary(self):
        if not self.class_combo.currentText():
            return

        total = self.table.rowCount()
        counts = {
            "Present": 0,
            "Absent": 0,
            "Late": 0,
            "Excused": 0,
            "Unmarked": 0,
        }

        for row in range(total):
            status_combo = self.table.cellWidget(row, 3)
            status = (
                status_combo.currentText()
                if status_combo is not None
                else "Unmarked"
            )
            counts[status] += 1

        marked = (
            counts["Present"]
            + counts["Absent"]
            + counts["Late"]
            + counts["Excused"]
        )
        unmarked = max(total - marked, 0)
        selected = self.status_filter.currentText()
        visible = sum(
            1
            for row in range(total)
            if not self.table.isRowHidden(row)
        )

        self.summary_label.setText(
            f"<span style='color:#237a32;font-weight:bold'>Present: {counts['Present']}</span>"
            "&nbsp;&nbsp;&nbsp;"
            f"<span style='color:#b42318;font-weight:bold'>Absent: {counts['Absent']}</span>"
            "&nbsp;&nbsp;&nbsp;"
            f"<span style='color:#9a6700;font-weight:bold'>Late: {counts['Late']}</span>"
            "&nbsp;&nbsp;&nbsp;"
            f"<span style='color:#526477;font-weight:bold'>Excused: {counts['Excused']}</span>"
            "&nbsp;&nbsp;&nbsp;"
            f"<span style='color:#526477;font-weight:bold'>Unmarked: {unmarked}</span>"
            f"<br><span style='color:#66788a'>Showing {visible} of {total} children"
            f" | Filter: {selected}</span>"
        )

    def save_register(self):
        if self.table.rowCount() == 0:
            QMessageBox.warning(
                self,
                "Nothing to save",
                "Register learners in this class before saving attendance."
            )
            return

        date_text = self.date_input.date().toString("yyyy-MM-dd")
        records = []

        for row in range(self.table.rowCount()):
            learner_id = int(self.table.item(row, 0).text())
            status = self.table.cellWidget(row, 3).currentText()
            if status != "Unmarked":
                records.append((learner_id, status))

        if not records:
            QMessageBox.warning(
                self,
                "Mark attendance",
                "Choose Present, Absent, Late or Excused for at least one child."
            )
            return

        success, message = save_attendance(date_text, records)

        if success:
            QMessageBox.information(self, "Attendance", message)
            self.update_summary()
        else:
            QMessageBox.critical(self, "Error", message)
