
import sys

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QTabWidget, QLabel, QLineEdit,
    QPushButton, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QAbstractItemView
)

from database import (
    create_tables, add_learner, update_learner,
    delete_learner, get_learners
)

from attendance import AttendanceWindow
from reports import ReportsWindow
from school_roll import SchoolRollWindow
from ui_theme import APP_STYLESHEET


class LearnersTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.editing_id = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(12)

        heading = QLabel("Learner Management")
        heading.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: #174A8B;"
        )
        layout.addWidget(heading)

        form = QHBoxLayout()

        self.admission_input = QLineEdit()
        self.admission_input.setPlaceholderText("Admission number")

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full name")

        self.class_input = QLineEdit()
        self.class_input.setPlaceholderText("Class (e.g. Grade 5)")

        self.gender_input = QComboBox()
        self.gender_input.addItems([
            "Select gender", "Female", "Male", "Other"
        ])

        form.addWidget(self.admission_input)
        form.addWidget(self.name_input)
        form.addWidget(self.class_input)
        form.addWidget(self.gender_input)
        layout.addLayout(form)

        buttons = QHBoxLayout()

        self.save_button = QPushButton("Register Learner")
        self.save_button.clicked.connect(self.save_learner)

        edit_button = QPushButton("Edit Selected")
        edit_button.clicked.connect(self.edit_selected)

        self.cancel_button = QPushButton("Cancel Edit")
        self.cancel_button.clicked.connect(self.clear_form)
        self.cancel_button.setEnabled(False)

        delete_button = QPushButton("Archive Selected")
        delete_button.clicked.connect(self.archive_selected)

        buttons.addWidget(self.save_button)
        buttons.addWidget(edit_button)
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(delete_button)
        layout.addLayout(buttons)

        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("Search:"))

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search name, admission number or class"
        )
        self.search_input.textChanged.connect(self.load_learners)
        search_row.addWidget(self.search_input)

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.load_learners)
        search_row.addWidget(refresh_button)
        layout.addLayout(search_row)

        self.table = QTableWidget(0, 5)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setHorizontalHeaderLabels([
            "ID", "Admission No.", "Full Name", "Class", "Gender"
        ])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.itemDoubleClicked.connect(self.edit_selected)
        layout.addWidget(self.table)

        self.load_learners()

    def save_learner(self):
        admission = self.admission_input.text().strip()
        name = self.name_input.text().strip()
        class_name = self.class_input.text().strip()
        gender = self.gender_input.currentText()

        if not admission or not name or not class_name:
            QMessageBox.warning(
                self, "Missing information",
                "Enter admission number, full name and class."
            )
            return

        if gender == "Select gender":
            QMessageBox.warning(
                self, "Missing information",
                "Select the learner's gender."
            )
            return

        if self.editing_id is None:
            success, message = add_learner(
                admission, name, class_name, gender
            )
        else:
            success, message = update_learner(
                self.editing_id, admission, name, class_name, gender
            )

        if success:
            QMessageBox.information(self, "Learner", message)
            self.clear_form()
            self.load_learners()
        else:
            QMessageBox.warning(self, "Could not save", message)

    def selected_learner_id(self):
        rows = self.table.selectionModel().selectedRows()

        if not rows:
            QMessageBox.warning(
                self, "Select a learner",
                "Select a learner in the table first."
            )
            return None

        return int(self.table.item(rows[0].row(), 0).text())

    def edit_selected(self, *args):
        learner_id = self.selected_learner_id()

        if learner_id is None:
            return

        row = self.table.currentRow()
        self.editing_id = learner_id

        self.admission_input.setText(
            self.table.item(row, 1).text()
        )
        self.name_input.setText(
            self.table.item(row, 2).text()
        )
        self.class_input.setText(
            self.table.item(row, 3).text()
        )
        self.gender_input.setCurrentText(
            self.table.item(row, 4).text()
        )

        self.save_button.setText("Update Learner")
        self.cancel_button.setEnabled(True)
        self.admission_input.setFocus()

    def archive_selected(self):
        learner_id = self.selected_learner_id()

        if learner_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Confirm archive",
            "Archive this learner? They will be hidden from active "
            "lists, but attendance history will be preserved.",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        success, message = delete_learner(learner_id)

        if success:
            self.clear_form()
            self.load_learners()
            QMessageBox.information(self, "Learner", message)
        else:
            QMessageBox.warning(self, "Could not archive", message)

    def clear_form(self):
        self.editing_id = None
        self.admission_input.clear()
        self.name_input.clear()
        self.class_input.clear()
        self.gender_input.setCurrentIndex(0)
        self.save_button.setText("Register Learner")
        self.cancel_button.setEnabled(False)
        self.table.clearSelection()

    def load_learners(self, *args):
        search = self.search_input.text().strip().casefold()
        learners = get_learners()

        if search:
            learners = [
                learner for learner in learners
                if search in " ".join(
                    str(value) for value in learner[1:5]
                ).casefold()
            ]

        self.table.setRowCount(len(learners))

        for row, learner in enumerate(learners):
            for column, value in enumerate(learner[:5]):
                self.table.setItem(
                    row, column,
                    QTableWidgetItem(
                        str(value if value is not None else "")
                    )
                )

        self.table.setColumnHidden(0, True)


class SchoolRegisterApp(QMainWindow):
    def __init__(self):
        super().__init__()

        create_tables()

        self.setWindowTitle("School Register Management System")
        self.resize(1200, 780)
        self.setStyleSheet(APP_STYLESHEET)

        tabs = QTabWidget()
        tabs.setDocumentMode(True)

        self.learners_tab = LearnersTab()
        tabs.addTab(self.learners_tab, "Learners")

        attendance_tab = QWidget()
        attendance_layout = QVBoxLayout(attendance_tab)
        attendance_layout.setContentsMargins(28, 28, 28, 28)
        attendance_layout.setSpacing(12)
        attendance_layout.addWidget(QLabel(
            "<b style='font-size:18px; color:#174A8B'>Daily Attendance</b>"
            "<br><span style='color:#66788a'>Select a class and date to see children who are present or absent.</span>"
        ))

        attendance_button = QPushButton("Open Daily Attendance")
        attendance_button.clicked.connect(self.open_attendance)
        attendance_layout.addWidget(attendance_button)
        attendance_layout.addStretch()
        tabs.addTab(attendance_tab, "Daily Attendance")

        reports_tab = QWidget()
        reports_layout = QVBoxLayout(reports_tab)
        reports_layout.setContentsMargins(28, 28, 28, 28)
        reports_layout.setSpacing(12)
        reports_layout.addWidget(QLabel(
            "<b style='font-size:18px; color:#174A8B'>Attendance Reports</b>"
            "<br><span style='color:#66788a'>Review summaries and export attendance to CSV.</span>"
        ))

        reports_button = QPushButton("Open Attendance Reports")
        reports_button.clicked.connect(self.open_reports)
        reports_layout.addWidget(reports_button)
        reports_layout.addStretch()
        tabs.addTab(reports_tab, "Reports")

        roll_tab = QWidget()
        roll_layout = QVBoxLayout(roll_tab)
        roll_layout.setContentsMargins(28, 28, 28, 28)
        roll_layout.setSpacing(12)
        roll_layout.addWidget(QLabel(
            "<b style='font-size:18px; color:#174A8B'>School Roll</b>"
            "<br><span style='color:#66788a'>Manage opening roll, admissions and withdrawals.</span>"
        ))

        roll_button = QPushButton("Open School Roll")
        roll_button.clicked.connect(self.open_school_roll)
        roll_layout.addWidget(roll_button)
        roll_layout.addStretch()
        tabs.addTab(roll_tab, "School Roll")

        self.setCentralWidget(tabs)

    def open_attendance(self):
        dialog = AttendanceWindow(self)
        dialog.exec()
        self.learners_tab.load_learners()

    def open_reports(self):
        dialog = ReportsWindow(self)
        dialog.exec()

    def open_school_roll(self):
        dialog = SchoolRollWindow(self)
        dialog.exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLESHEET)
    window = SchoolRegisterApp()
    window.show()
    sys.exit(app.exec())
