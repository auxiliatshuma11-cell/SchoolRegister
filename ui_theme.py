APP_STYLESHEET = """
QWidget {
    font-family: "Segoe UI";
    font-size: 13px;
    color: #25364a;
}

QMainWindow, QDialog {
    background: #f4f7fb;
}

QLabel {
    background: transparent;
}

QTabWidget::pane {
    border: 1px solid #dfe6ef;
    border-radius: 10px;
    background: #ffffff;
    top: -1px;
}

QTabWidget::tab-bar {
    alignment: left;
}

QTabBar::tab {
    background: #eaf0f7;
    color: #526477;
    padding: 11px 22px;
    margin-right: 4px;
    border: 1px solid #dfe6ef;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}

QTabBar::tab:selected {
    background: #ffffff;
    color: #174a8b;
    font-weight: bold;
}

QTabBar::tab:hover {
    background: #dde8f4;
}

QLineEdit, QComboBox, QDateEdit, QSpinBox {
    min-height: 28px;
    padding: 5px 8px;
    border: 1px solid #cbd7e6;
    border-radius: 7px;
    background: #ffffff;
    selection-background-color: #9fc1e8;
}

QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QSpinBox:focus {
    border: 2px solid #4f86c6;
}

QLineEdit:disabled, QComboBox:disabled, QDateEdit:disabled,
QSpinBox:disabled {
    background: #edf1f5;
    color: #7b8794;
}

QComboBox::drop-down {
    border: none;
    width: 28px;
}

QPushButton {
    min-height: 30px;
    padding: 7px 14px;
    border: 1px solid #174a8b;
    border-radius: 7px;
    background: #174a8b;
    color: #ffffff;
    font-weight: bold;
}

QPushButton:hover {
    background: #205ba7;
    border-color: #205ba7;
}

QPushButton:pressed {
    background: #103763;
    border-color: #103763;
}

QPushButton:disabled {
    background: #b9c5d2;
    border-color: #b9c5d2;
    color: #edf1f5;
}

QTableWidget {
    border: 1px solid #dfe6ef;
    border-radius: 8px;
    background: #ffffff;
    alternate-background-color: #f7f9fc;
    gridline-color: #edf1f5;
    selection-background-color: #d8e8f8;
    selection-color: #17324d;
}

QTableWidget::item {
    padding: 7px 5px;
}

QHeaderView::section {
    background: #eaf0f7;
    color: #174a8b;
    font-weight: bold;
    border: none;
    border-right: 1px solid #d5dfeb;
    border-bottom: 1px solid #d5dfeb;
    padding: 9px 6px;
}

QGroupBox {
    border: 1px solid #dfe6ef;
    border-radius: 9px;
    margin-top: 12px;
    padding: 14px 10px 10px 10px;
    background: #ffffff;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 0 5px;
    color: #174a8b;
}

QMessageBox {
    background: #ffffff;
}
"""
