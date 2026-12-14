
from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QSpinBox, QLineEdit, QDateEdit, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox
)

from database import (
    get_classes, save_opening_roll, add_roll_movement,
    get_school_roll, get_movements
)


class SchoolRollWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("School Roll and Learner Movements")
        self.resize(1000, 700)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(12)

        title = QLabel(
            "School Roll: Opening Roll, Admissions and Withdrawals"
        )
        title.setStyleSheet(
            "font-size: 21px; font-weight: bold; color: #174A8B;"
        )
        layout.addWidget(title)

        filters = QHBoxLayout()

        self.class_combo = QComboBox()
        self.class_combo.addItems(
            get_classes(include_inactive=True)
        )

        self.term_combo = QComboBox()
        self.term_combo.addItems([
            "Term 1", "Term 2", "Term 3", "Full Year"
        ])

        self.year_input = QSpinBox()
        self.year_input.setRange(2000, 2100)
        self.year_input.setValue(QDate.currentDate().year())

        filters.addWidget(QLabel("Class:"))
        filters.addWidget(self.class_combo)
        filters.addWidget(QLabel("Term:"))
        filters.addWidget(self.term_combo)
        filters.addWidget(QLabel("Year:"))
        filters.addWidget(self.year_input)
        layout.addLayout(filters)

        opening_row = QHBoxLayout()

        self.opening_input = QSpinBox()
        self.opening_input.setRange(0, 100000)

        save_opening_button = QPushButton("Save Opening Roll")
        save_opening_button.clicked.connect(self.save_opening)

        opening_row.addWidget(QLabel("Opening roll:"))
        opening_row.addWidget(self.opening_input)
        opening_row.addWidget(save_opening_button)
        layout.addLayout(opening_row)

        layout.addWidget(
            QLabel("Record an admission or withdrawal")
        )

        form = QHBoxLayout()

        self.type_combo = QComboBox()
        self.type_combo.addItems(["Admission", "Withdrawal"])

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        self.date_input.setDate(QDate.currentDate())

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Learner full name")

        self.admission_input = QLineEdit()
        self.admission_input.setPlaceholderText(
            "Admission number (optional)"
        )

        form.addWidget(self.type_combo)
        form.addWidget(self.date_input)
        form.addWidget(self.name_input)
        form.addWidget(self.admission_input)
        layout.addLayout(form)

        self.notes_input = QLineEdit()
        self.notes_input.setPlaceholderText("Notes (optional)")
        layout.addWidget(self.notes_input)

        actions = QHBoxLayout()

        add_button = QPushButton("Record Movement")
        add_button.clicked.connect(self.record_movement)

        refresh_button = QPushButton("Refresh Roll")
        refresh_button.clicked.connect(self.refresh)

        actions.addWidget(add_button)
        actions.addWidget(refresh_button)
        layout.addLayout(actions)

        self.balance_label = QLabel()
        self.balance_label.setStyleSheet(
            "font-size: 16px; font-weight: bold;"
        )
        layout.addWidget(self.balance_label)

        self.table = QTableWidget(0, 5)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(
            self.table.SelectionBehavior.SelectRows
        )
        self.table.setHorizontalHeaderLabels([
            "Date", "Type", "Learner",
            "Admission No.", "Notes"
        ])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        layout.addWidget(self.table)

        self.class_combo.currentTextChanged.connect(self.refresh)
        self.term_combo.currentTextChanged.connect(self.refresh)
        self.year_input.valueChanged.connect(self.refresh)

        self.refresh()

    def current_values(self):
        return (
            self.class_combo.currentText(),
            self.term_combo.currentText(),
            self.year_input.value()
        )

    def save_opening(self):
        class_name, term, year = self.current_values()

        if not class_name:
            QMessageBox.warning(
                self, "Missing class",
                "Register a class first."
            )
            return

        success, message = save_opening_roll(
            class_name, term, year, self.opening_input.value()
        )

        if success:
            QMessageBox.information(
                self, "School roll", message
            )
            self.refresh()
        else:
            QMessageBox.critical(self, "Error", message)

    def record_movement(self):
        class_name = self.class_combo.currentText()
        name = self.name_input.text().strip()

        if not class_name or not name:
            QMessageBox.warning(
                self, "Missing information",
                "Choose a class and enter the learner's name."
            )
            return

        success, message = add_roll_movement(
            class_name,
            self.date_input.date().toString("yyyy-MM-dd"),
            self.type_combo.currentText(),
            name,
            self.admission_input.text(),
            self.notes_input.text()
        )

        if success:
            self.name_input.clear()
            self.admission_input.clear()
            self.notes_input.clear()
            self.refresh()
            QMessageBox.information(
                self, "School roll", message
            )
        else:
            QMessageBox.critical(self, "Error", message)

    def refresh(self, *args):
        class_name, term, year = self.current_values()

        if not class_name:
            self.table.setRowCount(0)
            self.balance_label.setText("Register learners first.")
            return

        opening, admissions, withdrawals, closing = get_school_roll(
            class_name, term, year
        )

        self.opening_input.setValue(opening)

        self.balance_label.setText(
            f"Opening roll: {opening}   "
            f"+ Admissions: {admissions}   "
            f"- Withdrawals: {withdrawals}   "
            f"= Closing roll: {closing}"
        )

        movements = get_movements(class_name, term, year)
        self.table.setRowCount(len(movements))

        for row, record in enumerate(movements):
            for col, value in enumerate(record):
                self.table.setItem(
                    row, col,
                    QTableWidgetItem(str(value or ""))
                )
