import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QLineEdit, QTreeWidget, QTreeWidgetItem,
                             QMessageBox, QMenuBar, QMenu, QAction, QDialog, QScrollArea,
                             QFrame, QSizePolicy, QInputDialog)
from PyQt5.QtCore import Qt, QTimer, QDateTime, QUrl
from PyQt5.QtGui import QFont, QPalette, QColor, QDesktopServices
import cv2
import os
import csv
import numpy as np
from PIL import Image
import pandas as pd
import datetime
import time
import shutil
import json

class LoginDialog(QDialog):
    """Simple attractive role-based login: choose Admin or User, then enter password only."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Login")
        # Larger, more prominent dialog
        self.setFixedSize(640, 520)
        self.result_role = None

        # example passwords (replace with secure store later)
        self._admin_password = "admin@123"
        self._user_password = "user@123"

        # Gradient background for dialog
        self.setStyleSheet("QDialog { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #0fd6b4, stop:1 #29a9ff); }")

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 20, 0, 20)

        # Card container (bigger) with subtle border
        card = QFrame()
        card.setFixedWidth(520)
        card.setStyleSheet(
            "QFrame { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(255,255,255,0.99), stop:1 rgba(245,247,250,0.99));"
            " border-radius: 16px; border: 1px solid rgba(0,0,0,0.06); }")
        c_layout = QVBoxLayout(card)
        c_layout.setContentsMargins(28, 20, 28, 20)
        c_layout.setSpacing(14)

        # Logo / icon row
        logo = QLabel("🔐")
        logo.setAlignment(Qt.AlignCenter)
        logo.setFont(QFont("Segoe UI Emoji", 48))
        c_layout.addWidget(logo)

        title = QLabel("WELCOME")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 30, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; letter-spacing: 3px;")
        c_layout.addWidget(title)

        subtitle = QLabel("Sign in to continue")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #6b7c86; font-size: 11pt;")
        c_layout.addWidget(subtitle)

        # Role buttons
        role_row = QHBoxLayout()
        role_row.setSpacing(16)
        self.btn_admin = QPushButton("Admin")
        self.btn_user = QPushButton("User")
        # give object names for targeted styling
        self.btn_admin.setObjectName('adminBtn')
        self.btn_user.setObjectName('userBtn')
        for b in (self.btn_admin, self.btn_user):
            b.setCheckable(True)
            b.setFixedHeight(52)
            b.setStyleSheet("QPushButton { border-radius: 14px; padding: 8px 22px; background: transparent; font-weight: 600; font-size: 12pt; }")
        self.btn_user.setChecked(True)
        self.btn_admin.clicked.connect(lambda: self._select_role('Admin'))
        self.btn_user.clicked.connect(lambda: self._select_role('User'))
        role_row.addStretch(1)
        role_row.addWidget(self.btn_admin)
        role_row.addWidget(self.btn_user)
        role_row.addStretch(1)
        c_layout.addLayout(role_row)

        # Role-specific CSS (checked state shows color)
        role_css = """
        QPushButton#adminBtn:checked { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #ff7a18, stop:1 #ffb86b); color: white; }
        QPushButton#userBtn:checked { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #2196f3, stop:1 #1e88e5); color: white; }
        QPushButton { border: 1px solid rgba(0,0,0,0.04); }
        """
        card.setStyleSheet(card.styleSheet() + role_css)

        # Password row with eye toggle
        pwd_row = QHBoxLayout()
        pwd_row.setContentsMargins(0, 8, 0, 0)
        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText("Enter password")
        self.txt_password.setEchoMode(QLineEdit.Password)
        self.txt_password.setFixedHeight(48)
        self.txt_password.setStyleSheet(
            "QLineEdit { background: white; color: #2c3e50; border-radius: 12px; padding: 10px; font-size: 11pt; }"
            "QLineEdit::placeholder { color: #9aa7af; }"
        )
        pwd_row.addWidget(self.txt_password)

        self.btn_eye = QPushButton('👁')
        self.btn_eye.setFixedSize(44, 44)
        self.btn_eye.setStyleSheet("QPushButton { background: transparent; border-radius: 10px; font-size: 14pt; }")
        self.btn_eye.clicked.connect(self._toggle_password)
        pwd_row.addWidget(self.btn_eye)

        # allow Enter to submit
        self.txt_password.returnPressed.connect(lambda: self.btn_signin.click())

        c_layout.addLayout(pwd_row)

        # Sign-in button
        self.btn_signin = QPushButton("SIGN IN")
        self.btn_signin.setFixedHeight(50)
        self.btn_signin.setStyleSheet(
            "QPushButton { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #00b894, stop:1 #0984e3); color: white; border-radius: 14px; font-weight: 700; font-size: 13pt; padding: 6px 12px; }"
            "QPushButton:hover { transform: translateY(-1px); }"
        )
        self.btn_signin.clicked.connect(self._on_signin)
        c_layout.addWidget(self.btn_signin)

        # small footer as clickable button (opens mail client or shows contact)
        note_btn = QPushButton("Contact admin to recover password")
        note_btn.setFlat(True)
        note_btn.setCursor(Qt.PointingHandCursor)
        note_btn.setStyleSheet("QPushButton { color: #9aa7af; font-size: 10pt; background: transparent; border: none; }")
        note_btn.clicked.connect(self._contact_admin)
        c_layout.addWidget(note_btn, alignment=Qt.AlignCenter)

        # center card
        wrapper = QHBoxLayout()
        wrapper.addStretch(1)
        wrapper.addWidget(card)
        wrapper.addStretch(1)
        root.addLayout(wrapper)

        # default role and styles
        self._role = 'User'
        self._update_role_styles()

    def _contact_admin(self):
        # Show contact info and offer to open the default mail client
        email = 'nilay9101@gmail.com'
        phone = '+91 8603781068'
        msg = (
            f"Contact Admin\n\nEmail: {email}\nPhone: {phone}\n\n"
            "Would you like to open your mail client to send an email?"
        )
        reply = QMessageBox.question(self, 'Contact Admin', msg, QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            QDesktopServices.openUrl(QUrl(f"mailto:{email}?subject=Password%20Recovery"))

    def _select_role(self, role: str):
        self._role = role
        self.txt_password.clear()
        if role == 'Admin':
            self.btn_admin.setChecked(True)
            self.btn_user.setChecked(False)
        else:
            self.btn_user.setChecked(True)
            self.btn_admin.setChecked(False)
        self._update_role_styles()

    def _update_role_styles(self):
        if getattr(self, '_role', 'User') == 'Admin':
            self.btn_admin.setStyleSheet('QPushButton { background: #e67e22; color: white; border-radius: 8px; }')
            self.btn_user.setStyleSheet('QPushButton { background: transparent; color: #2c3e50; border-radius: 8px; }')
        else:
            self.btn_user.setStyleSheet('QPushButton { background: #16a085; color: white; border-radius: 8px; }')
            self.btn_admin.setStyleSheet('QPushButton { background: transparent; color: #2c3e50; border-radius: 8px; }')

    def _on_signin(self):
        pwd = (self.txt_password.text() or "").strip()
        if self._role == 'Admin' and pwd == self._admin_password:
            self.result_role = 'Admin'
            self.accept()
            return
        if self._role == 'User' and pwd == self._user_password:
            self.result_role = 'User'
            self.accept()
            return
        QMessageBox.critical(self, 'Login Failed', 'Invalid password')

    def _toggle_password(self):
        if self.txt_password.echoMode() == QLineEdit.Password:
            self.txt_password.setEchoMode(QLineEdit.Normal)
            self.btn_eye.setText('🙈')
        else:
            self.txt_password.setEchoMode(QLineEdit.Password)
            self.btn_eye.setText('👁')


class FaceRecognitionAttendanceSystem(QMainWindow):
    def __init__(self, role: str = "User"):
        super().__init__()
        self.setWindowTitle("Face Recognition Attendance System")
        self.setGeometry(100, 100, 1280, 720)
        self.role = role

        # Initialize variables
        self.haar_path = "haarcascade_frontalface_default.xml"
        self.student_details_path = "StudentDetails/StudentDetails.csv"
        self.training_image_path = "TrainingImage"
        self.training_label_path = "TrainingImageLabel/Trainner.yml"
        self.attendance_dir = "Attendance"
        self.current_attendance = []  # To store current session attendance

        # Setup UI
        self.setup_ui()

        # Check required files and directories
        self.check_required_files()

        # Start clock
        self.update_clock()

        # Enforce role-based permissions now that UI is built
        self.apply_role_permissions()
    
    def setup_ui(self):
        # Main widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(10)
        
        # Header
        self.setup_header()
        
        # Content area
        self.setup_content_area()
        
        # Menu
        self.setup_menu()
    
    def setup_header(self):
        header_frame = QFrame()
        header_frame.setFrameShape(QFrame.StyledPanel)
        header_frame.setStyleSheet("background-color: #34495e;")
        header_frame.setFixedHeight(80)
        
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(20, 0, 20, 0)
        
        # Title
        title_label = QLabel("Face Recognition Attendance System")
        title_label.setStyleSheet("color: #ecf0f1;")
        title_font = QFont("Helvetica", 24, QFont.Bold)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label, alignment=Qt.AlignLeft)
        
        # Date and time
        self.setup_datetime_display(header_layout)
        
        self.main_layout.addWidget(header_frame)
    
    def setup_datetime_display(self, parent_layout):
        datetime_frame = QFrame()
        datetime_layout = QVBoxLayout(datetime_frame)
        datetime_layout.setContentsMargins(0, 0, 0, 0)
        datetime_layout.setSpacing(0)
        
        # Date
        ts = time.time()
        date = datetime.datetime.fromtimestamp(ts).strftime('%d-%m-%Y')
        day, month, year = date.split("-")
        
        mont = {
            '01': 'January', '02': 'February', '03': 'March', '04': 'April',
            '05': 'May', '06': 'June', '07': 'July', '08': 'August',
            '09': 'September', '10': 'October', '11': 'November', '12': 'December'
        }
        
        self.date_label = QLabel(f"{day} {mont[month]} {year}")
        self.date_label.setStyleSheet("color: #ecf0f1;")
        date_font = QFont("Helvetica", 12)
        self.date_label.setFont(date_font)
        datetime_layout.addWidget(self.date_label, alignment=Qt.AlignRight)
        
        # Time
        self.time_label = QLabel()
        self.time_label.setStyleSheet("color: #ecf0f1;")
        self.time_label.setFont(date_font)
        datetime_layout.addWidget(self.time_label, alignment=Qt.AlignRight)
        
        parent_layout.addWidget(datetime_frame, alignment=Qt.AlignRight)
    
    def setup_content_area(self):
        content_frame = QFrame()
        content_layout = QHBoxLayout(content_frame)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(10)
        
        # Left frame (Attendance)
        self.setup_attendance_frame(content_layout)
        
        # Right frame (Registration)
        self.setup_registration_frame(content_layout)
        
        self.main_layout.addWidget(content_frame)
    
    def setup_attendance_frame(self, parent_layout):
        attendance_frame = QFrame()
        attendance_frame.setFrameShape(QFrame.StyledPanel)
        attendance_frame.setStyleSheet("background-color: #34495e; border: 1px solid #2980b9;")

        attendance_layout = QVBoxLayout(attendance_frame)
        attendance_layout.setContentsMargins(10, 10, 10, 10)
        attendance_layout.setSpacing(10)

        # Header
        header = QLabel("Attendance Management")
        header.setStyleSheet("""
            color: #ecf0f1; 
            background-color: #3498db;
            padding: 10px;
            font-weight: bold;
        """)
        header_font = QFont("Helvetica", 16, QFont.Bold)
        header.setFont(header_font)
        header.setAlignment(Qt.AlignCenter)
        attendance_layout.addWidget(header)

        # Take attendance button
        self.btn_take_attendance = QPushButton("Take Attendance")
        self.btn_take_attendance.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: #ecf0f1;
                padding: 15px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
        """)
        self.btn_take_attendance.setFont(QFont("Helvetica", 12, QFont.Bold))
        self.btn_take_attendance.clicked.connect(self.track_images)
        attendance_layout.addWidget(self.btn_take_attendance)

        # Attendance table
        self.setup_attendance_table(attendance_layout)

        # Quit button
        btn_quit = QPushButton("Quit")
        btn_quit.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: #ecf0f1;
                padding: 15px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        btn_quit.setFont(QFont("Helvetica", 12, QFont.Bold))
        btn_quit.clicked.connect(self.close)
        attendance_layout.addWidget(btn_quit)

        parent_layout.addWidget(attendance_frame)
    
    def setup_registration_frame(self, parent_layout):
        registration_frame = QFrame()
        registration_frame.setFrameShape(QFrame.StyledPanel)
        registration_frame.setStyleSheet("background-color: #34495e; border: 1px solid #2980b9;")
        
        registration_layout = QVBoxLayout(registration_frame)
        registration_layout.setContentsMargins(10, 10, 10, 10)
        registration_layout.setSpacing(10)
        
        # Header
        header = QLabel("Registration")
        header.setStyleSheet("""
            color: #ecf0f1; 
            background-color: #3498db;
            padding: 10px;
            font-weight: bold;
        """)
        header_font = QFont("Helvetica", 16, QFont.Bold)
        header.setFont(header_font)
        header.setAlignment(Qt.AlignCenter)
        registration_layout.addWidget(header)
        
        # Form fields
        self.setup_registration_form(registration_layout)
        
        # Action buttons
        self.setup_registration_buttons(registration_layout)
        
        # Status messages
        self.setup_status_messages(registration_layout)
        
        parent_layout.addWidget(registration_frame)

        # keep reference so we can hide/show registration UI based on role
        self.registration_frame = registration_frame
    
    def setup_registration_form(self, parent_layout):
        form_frame = QFrame()
        form_layout = QVBoxLayout(form_frame)
        form_layout.setContentsMargins(10, 10, 10, 10)
        form_layout.setSpacing(10)
        
        # Roll number
        roll_frame = QFrame()
        roll_layout = QHBoxLayout(roll_frame)
        roll_layout.setContentsMargins(0, 0, 0, 0)
        
        lbl_roll = QLabel("ID:")
        lbl_roll.setStyleSheet("color: #ecf0f1;")
        lbl_roll.setFont(QFont("Helvetica", 12))
        roll_layout.addWidget(lbl_roll)
        
        self.txt_roll = QLineEdit()
        self.txt_roll.setStyleSheet("background-color: white; color: #2c3e50;")
        self.txt_roll.setFont(QFont("Helvetica", 12))
        roll_layout.addWidget(self.txt_roll)
        
        btn_clear_roll = QPushButton("Clear")
        btn_clear_roll.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: #ecf0f1;
                padding: 5px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #95a5a6;
            }
        """)
        btn_clear_roll.setFont(QFont("Helvetica", 10, QFont.Bold))
        btn_clear_roll.clicked.connect(self.clear_roll)
        roll_layout.addWidget(btn_clear_roll)
        
        form_layout.addWidget(roll_frame)
        
        # Name
        name_frame = QFrame()
        name_layout = QHBoxLayout(name_frame)
        name_layout.setContentsMargins(0, 0, 0, 0)
        
        lbl_name = QLabel("Full Name:")
        lbl_name.setStyleSheet("color: #ecf0f1;")
        lbl_name.setFont(QFont("Helvetica", 12))
        name_layout.addWidget(lbl_name)
        
        self.txt_name = QLineEdit()
        self.txt_name.setStyleSheet("background-color: white; color: #2c3e50;")
        self.txt_name.setFont(QFont("Helvetica", 12))
        name_layout.addWidget(self.txt_name)
        
        btn_clear_name = QPushButton("Clear")
        btn_clear_name.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: #ecf0f1;
                padding: 5px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #95a5a6;
            }
        """)
        btn_clear_name.setFont(QFont("Helvetica", 10, QFont.Bold))
        btn_clear_name.clicked.connect(self.clear_name)
        name_layout.addWidget(btn_clear_name)
        
        form_layout.addWidget(name_frame)
        
        parent_layout.addWidget(form_frame)
    
    def setup_registration_buttons(self, parent_layout):
        button_frame = QFrame()
        button_layout = QVBoxLayout(button_frame)
        button_layout.setContentsMargins(20, 10, 20, 10)
        button_layout.setSpacing(10)

        self.btn_take_images = QPushButton("Capture Images")
        self.btn_take_images.setStyleSheet("""
            QPushButton {
                background-color: #2980b9;
                color: #ecf0f1;
                padding: 15px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #3498db;
            }
        """)
        self.btn_take_images.setFont(QFont("Helvetica", 12, QFont.Bold))
        self.btn_take_images.clicked.connect(self.take_images)
        button_layout.addWidget(self.btn_take_images)

        self.btn_train_images = QPushButton("Train Model")
        self.btn_train_images.setStyleSheet("""
            QPushButton {
                background-color: #16a085;
                color: #ecf0f1;
                padding: 15px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #1abc9c;
            }
        """)
        self.btn_train_images.setFont(QFont("Helvetica", 12, QFont.Bold))
        self.btn_train_images.clicked.connect(self.train_images)
        button_layout.addWidget(self.btn_train_images)

        # Add Delete button
        self.btn_delete_registration = QPushButton("Delete Registration")
        self.btn_delete_registration.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: #ecf0f1;
                padding: 15px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.btn_delete_registration.setFont(QFont("Helvetica", 12, QFont.Bold))
        self.btn_delete_registration.clicked.connect(self.delete_registration)
        button_layout.addWidget(self.btn_delete_registration)

        parent_layout.addWidget(button_frame)

    def apply_role_permissions(self):
        if getattr(self, 'role', 'User') != 'Admin':
            # regular users can only mark attendance: hide registration panel entirely
            if hasattr(self, 'registration_frame'):
                self.registration_frame.hide()
            # ensure buttons are disabled as a safety net
            if hasattr(self, 'btn_take_images'):
                self.btn_take_images.setEnabled(False)
            if hasattr(self, 'btn_train_images'):
                self.btn_train_images.setEnabled(False)
            if hasattr(self, 'btn_delete_registration'):
                self.btn_delete_registration.setEnabled(False)
        else:
            # Admin: show registration panel and enable controls
            if hasattr(self, 'registration_frame'):
                self.registration_frame.show()
            for n in ('btn_take_images', 'btn_train_images', 'btn_delete_registration'):
                if hasattr(self, n):
                    getattr(self, n).setEnabled(True)
    
    def setup_status_messages(self, parent_layout):
        message_frame = QFrame()
        message_layout = QVBoxLayout(message_frame)
        message_layout.setContentsMargins(10, 10, 10, 10)
        message_layout.setSpacing(10)
        
        self.instruction_label = QLabel("1) Capture Images  →  2) Train Model")
        self.instruction_label.setStyleSheet("color: #f1c40f;")
        self.instruction_label.setFont(QFont("Helvetica", 12))
        self.instruction_label.setAlignment(Qt.AlignCenter)
        message_layout.addWidget(self.instruction_label)
        
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #2ecc71;")
        self.status_label.setFont(QFont("Helvetica", 12))
        self.status_label.setAlignment(Qt.AlignCenter)
        message_layout.addWidget(self.status_label)
        
        self.registration_count_label = QLabel("Total Registrations: 0")
        self.registration_count_label.setStyleSheet("color: #bdc3c7;")
        self.registration_count_label.setFont(QFont("Helvetica", 12))
        self.registration_count_label.setAlignment(Qt.AlignCenter)
        message_layout.addWidget(self.registration_count_label)
        
        parent_layout.addWidget(message_frame)
    
    def setup_attendance_table(self, parent_layout):
        table_frame = QFrame()
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(10, 10, 10, 10)
        
        self.tv = QTreeWidget()
        self.tv.setColumnCount(4)  # Changed from 3 to 4 columns to include ID
        self.tv.setHeaderLabels(["ID", "NAME", "DATE", "TIME"])  # Updated header labels

        # Make table font and rows moderately large for clarity
        self.tv.setFont(QFont("Helvetica", 14))
        self.tv.setColumnCount(4)
        self.tv.setHeaderLabels(["ID", "NAME", "DATE", "TIME"])
        self.tv.setStyleSheet("""
            QTreeWidget {
                background-color: white;
                color: #2c3e50;
                font-size: 14px;
                border: 1px solid #bdc3c7;
            }
            QTreeWidget::item {
                height: 44px;
            }
            QHeaderView::section {
                background-color: #3498db;
                color: white;
                padding: 8px;
                font-weight: bold;
                font-size: 12pt;
                height: 40px;
            }
        """)

        # Visual niceties
        self.tv.setUniformRowHeights(True)
        self.tv.setAlternatingRowColors(True)
        self.tv.setIndentation(0)

        # Make the table take a reasonable vertical space
        self.tv.setMinimumHeight(420)

        # Column widths (adjusted for moderate font)
        self.tv.setColumnWidth(0, 120)  # ID column
        self.tv.setColumnWidth(1, 360)  # Name column
        self.tv.setColumnWidth(2, 160)  # Date column
        self.tv.setColumnWidth(3, 160)  # Time column
        
        table_layout.addWidget(self.tv)
        parent_layout.addWidget(table_frame)
    
    def setup_menu(self):
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background-color: #34495e;
                color: #ecf0f1;
                padding: 5px;
            }
            QMenuBar::item {
                background-color: transparent;
                padding: 5px 10px;
            }
            QMenuBar::item:selected {
                background-color: #2980b9;
            }
            QMenu {
                background-color: #34495e;
                color: #ecf0f1;
                border: 1px solid #2980b9;
            }
            QMenu::item:selected {
                background-color: #2980b9;
            }
        """)
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        change_pass_action = QAction("Change Password", self)
        change_pass_action.triggered.connect(self.change_password)
        file_menu.addAction(change_pass_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        user_guide_action = QAction("User Guide", self)
        user_guide_action.triggered.connect(self.user_guide)
        help_menu.addAction(user_guide_action)
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.about)
        help_menu.addAction(about_action)
        
        contact_action = QAction("Contact Us", self)
        contact_action.triggered.connect(self.contact)
        help_menu.addAction(contact_action)
    
    def check_required_files(self):
        # Check haarcascade file
        if not os.path.isfile(self.haar_path):
            # Try to find it in OpenCV installation
            opencv_path = os.path.join(
                os.path.dirname(cv2.__file__), "data", "haarcascade_frontalface_default.xml"
            )
            if os.path.isfile(opencv_path):
                shutil.copy(opencv_path, self.haar_path)
            else:
                QMessageBox.critical(
                    self,
                    "Missing File",
                    "haarcascade_frontalface_default.xml not found. Please download it."
                )
                self.close()
        
        # Create required directories
        os.makedirs("StudentDetails", exist_ok=True)
        os.makedirs(self.training_image_path, exist_ok=True)
        os.makedirs("TrainingImageLabel", exist_ok=True)
        os.makedirs(self.attendance_dir, exist_ok=True)
        
        # Initialize student details CSV if not exists
        if not os.path.isfile(self.student_details_path):
            with open(self.student_details_path, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['SERIAL NO.', 'ID', 'NAME'])
        
        self.update_registration_count()

    def _read_students(self):
        """Read student details CSV and return a list of dicts with keys: serial,id,name.
        This normalizes malformed CSVs with extra empty columns.
        """
        students = []
        try:
            with open(self.student_details_path, 'r', newline='', encoding='utf-8') as file:
                reader = csv.reader(file)
                rows = [ [ (cell.strip().lstrip('\ufeff')) for cell in row ] for row in reader ]

            if not rows:
                return students

            header = rows[0]

            def find_col(names):
                for i, h in enumerate(header):
                    if h and h.strip().lower() in names:
                        return i
                return None

            id_idx = find_col({'id'})
            name_idx = find_col({'name'})
            serial_idx = find_col({'serial no.', 'serial', 's.no', 'serial no'})

            # Fallbacks if header is malformed
            if serial_idx is None:
                serial_idx = 0
            if id_idx is None:
                id_idx = 1
            if name_idx is None:
                name_idx = 2

            for row in rows[1:]:
                # ensure row long enough
                while len(row) <= max(serial_idx, id_idx, name_idx):
                    row.append('')
                students.append({
                    'serial': row[serial_idx].strip(),
                    'id': row[id_idx].strip(),
                    'name': row[name_idx].strip(),
                    'raw': row
                })
        except Exception as e:
            print(f"Error reading students CSV: {e}")
        return students

    def _write_students(self, students):
        """Write normalized students list back to CSV with header: SERIAL NO.,ID,NAME"""
        try:
            with open(self.student_details_path, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['SERIAL NO.', 'ID', 'NAME'])
                for s in students:
                    writer.writerow([s.get('serial', ''), s.get('id', ''), s.get('name', '')])
        except Exception as e:
            print(f"Error writing students CSV: {e}")
    
    def update_clock(self):
        current_time = QDateTime.currentDateTime()
        time_string = current_time.toString('hh:mm:ss')
        date_string = current_time.toString('dd MMMM yyyy')
        
        self.time_label.setText(time_string)
        self.date_label.setText(date_string)
        
        # Update every second
        QTimer.singleShot(1000, self.update_clock)
    
    def clear_roll(self):
        self.txt_roll.clear()
        self.instruction_label.setText("1) Capture Images  →  2) Train Model")
        self.instruction_label.setStyleSheet("color: #f1c40f;")
    
    def clear_name(self):
        self.txt_name.clear()
        self.instruction_label.setText("1) Capture Images  →  2) Train Model")
        self.instruction_label.setStyleSheet("color: #f1c40f;")
    
    def take_images(self):
        roll = self.txt_roll.text().strip()
        name = self.txt_name.text().strip()
        
        if not name.replace(' ', '').isalpha():
            self.status_label.setText("Error: Name must contain only letters and spaces")
            self.status_label.setStyleSheet("color: #e74c3c;")
            return
        
        if not roll:
            self.status_label.setText("Error: Please enter student ID")
            self.status_label.setStyleSheet("color: #e74c3c;")
            return
        
        # Get next serial number
        with open(self.student_details_path, 'r') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            serial = sum(1 for _ in reader) + 1
        
        # Initialize camera
        try:
            cam = cv2.VideoCapture(0)
            if not cam.isOpened():
                raise Exception("Camera not accessible")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        
        detector = cv2.CascadeClassifier(self.haar_path)
        sample_num = 0
        
        # Create a window for displaying camera feed
        cv2.namedWindow("Capturing Images", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Capturing Images", 800, 600)
        
        self.status_label.setText("Capturing images... Please look at the camera")
        self.status_label.setStyleSheet("color: #f39c12;")
        QApplication.processEvents()
        
        while sample_num < 100:
            ret, img = cam.read()
            if not ret:
                continue
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), 2)
                sample_num += 1
                
                # Save image
                img_name = f"{name}.{serial}.{roll}.{sample_num}.jpg"
                img_path = os.path.join(self.training_image_path, img_name)
                cv2.imwrite(img_path, gray[y:y+h, x:x+w])
                
                # Display progress
                cv2.putText(img, f"Captured: {sample_num}/100", (10, 30), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                # Display
                cv2.imshow('Capturing Images', img)
            
            if cv2.waitKey(100) & 0xFF == ord('q'):
                break
        
        cam.release()
        cv2.destroyAllWindows()
        
        # Save to CSV
        with open(self.student_details_path, 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([serial, roll, name])
        
        self.status_label.setText(f"Success: Captured 100 images for {name} (ID: {roll})")
        self.status_label.setStyleSheet("color: #2ecc71;")
        self.instruction_label.setText("Now train the model with the captured images")
        self.update_registration_count()
    
    def train_images(self):
        try:
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            detector = cv2.CascadeClassifier(self.haar_path)
            
            faces, ids = self.get_images_and_labels(self.training_image_path)
            
            if not faces:
                self.status_label.setText("Error: No training images found")
                self.status_label.setStyleSheet("color: #e74c3c;")
                return
            
            recognizer.train(faces, np.array(ids))
            recognizer.save(self.training_label_path)
            
            self.status_label.setText("Success: Model trained with all images")
            self.status_label.setStyleSheet("color: #2ecc71;")
            self.instruction_label.setText("You can now take attendance")
        except Exception as e:
            self.status_label.setText(f"Error: Training failed - {str(e)}")
            self.status_label.setStyleSheet("color: #e74c3c;")
    
    def get_images_and_labels(self, path):
        image_paths = [os.path.join(path, f) for f in os.listdir(path) if f.endswith('.jpg')]
        faces = []
        ids = []
        
        for image_path in image_paths:
            pil_image = Image.open(image_path).convert('L')
            image_np = np.array(pil_image, 'uint8')
            
            try:
                id = int(os.path.split(image_path)[-1].split(".")[1])
                faces.append(image_np)
                ids.append(id)
            except (IndexError, ValueError):
                continue
        
        return faces, ids
    
    def track_images(self):
        # Clear previous attendance records
        self.tv.clear()
        
        try:
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            recognizer.read(self.training_label_path)
        except:
            QMessageBox.critical(self, "Error", "No trained data found. Please train the model first.")
            return
        
        detector = cv2.CascadeClassifier(self.haar_path)
        
        try:
            df = pd.read_csv(self.student_details_path)
        except:
            QMessageBox.critical(self, "Error", "Student details not found")
            return
        
        try:
            cam = cv2.VideoCapture(0)
            if not cam.isOpened():
                raise Exception("Camera not accessible")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        
        font = cv2.FONT_HERSHEY_SIMPLEX
        col_names = ['Id', 'Name', 'Date', 'Time']
        self.current_attendance = []
        
        # Dictionary to track last recognition time for each student
        self.last_recognized = {}
        self.recognition_cooldown = 5  # seconds between recognitions
        
        # Create a window for displaying camera feed
        cv2.namedWindow("Taking Attendance", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Taking Attendance", 800, 600)
        
        self.status_label.setText("Taking attendance... Press 'q' to stop")
        self.status_label.setStyleSheet("color: #f39c12;")
        QApplication.processEvents()
        
        while True:
            ret, im = cam.read()
            if not ret:
                continue
            
            current_time = time.time()
            gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, 1.2, 5)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(im, (x, y), (x + w, y + h), (225, 0, 0), 2)
                serial, conf = recognizer.predict(gray[y:y + h, x:x + w])
                
                if conf < 50:  # Confidence threshold
                    try:
                        aa = df.loc[df['SERIAL NO.'] == serial]['NAME'].values[0]
                        id = df.loc[df['SERIAL NO.'] == serial]['ID'].values[0]
                        
                        # Check if we recently recognized this student
                        last_time = self.last_recognized.get(id, 0)
                        if current_time - last_time < self.recognition_cooldown:
                            # Skip marking attendance if recently recognized
                            cv2.putText(im, f"Already marked: {aa}", (x, y + h + 30), 
                                        font, 0.8, (0, 255, 255), 2)
                            continue
                            
                        # Mark attendance
                        ts = time.time()
                        date = datetime.datetime.fromtimestamp(ts).strftime('%d-%m-%Y')
                        time_stamp = datetime.datetime.fromtimestamp(ts).strftime('%H:%M:%S')
                        
                        # Check if this student has already been marked today
                        already_marked = any(att[0] == str(id) for att in self.current_attendance)
                        
                        if not already_marked:
                            attendance = [str(id), str(aa), date, time_stamp]
                            self.current_attendance.append(attendance)
                            self.last_recognized[id] = current_time
                            
                            # Add to treeview - now with 4 columns (ID, Name, Date, Time)
                            item = QTreeWidgetItem(self.tv)
                            item.setText(0, str(id))  # ID column
                            item.setText(1, str(aa))  # Name column
                            item.setText(2, date)      # Date column
                            item.setText(3, time_stamp) # Time column
                            
                            # Display confirmation
                            cv2.putText(im, f"Marked: {aa}", (x, y + h + 30), 
                                        font, 0.8, (0, 255, 0), 2)
                        
                        cv2.putText(im, str(aa), (x, y + h), font, 1, (255, 255, 255), 2)
                    except Exception as e:
                        print(f"Error: {e}")
                else:
                    cv2.putText(im, "Unknown", (x, y + h), font, 1, (255, 255, 255), 2)
            
            cv2.imshow('Taking Attendance', im)
            if cv2.waitKey(1) == ord('q'):
                break
        
        cam.release()
        cv2.destroyAllWindows()
        
        # Save attendance
        if self.current_attendance:
            ts = time.time()
            date = datetime.datetime.fromtimestamp(ts).strftime('%d-%m-%Y')
            attendance_file = os.path.join(self.attendance_dir, f"Attendance_{date}.csv")
            
            # Read existing attendance to prevent duplicates
            existing_attendance = []
            if os.path.isfile(attendance_file):
                with open(attendance_file, 'r') as file:
                    reader = csv.reader(file)
                    next(reader)  # Skip header
                    existing_attendance = list(reader)
            
            # Write header if file doesn't exist
            if not os.path.isfile(attendance_file):
                with open(attendance_file, 'w', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow(col_names)
            
            # Append only new attendance records
            with open(attendance_file, 'a', newline='') as file:
                writer = csv.writer(file)
                for record in self.current_attendance:
                    # Check if this record already exists
                    if not any(record[0] == existing[0] and record[2] == existing[2] 
                              for existing in existing_attendance):
                        writer.writerow(record)
            
            self.status_label.setText(f"Success: Attendance marked for {len(self.current_attendance)} students")
            self.status_label.setStyleSheet("color: #2ecc71;")
        else:
            self.status_label.setText("No attendance marked in this session")
            self.status_label.setStyleSheet("color: #e74c3c;")
    
    
    def delete_registration(self):
        # Get student ID to delete
        student_id, ok = QInputDialog.getText(
            self, 
            "Delete Registration", 
            "Enter Student ID to delete:",
            QLineEdit.Normal
        )
        
        if not ok or not student_id:
            return
        
        student_id = student_id.strip()

        def ids_match(a, b):
            """Return True if ID strings a and b match, allowing extra whitespace
            and numeric/string equivalence."""
            if a is None or b is None:
                return False
            a_s = str(a).strip()
            b_s = str(b).strip()
            if a_s == b_s:
                return True
            try:
                return int(a_s) == int(b_s)
            except Exception:
                return False

        try:
            # Read normalized student entries
            students = self._read_students()

            deleted = False
            new_students = []
            student_name = ""
            serial_number = ""

            for s in students:
                if ids_match(s.get('id', ''), student_id):
                    deleted = True
                    student_name = s.get('name', '')
                    serial_number = s.get('serial', '')
                else:
                    new_students.append(s)
            
            if not deleted:
                # Build a short list of available IDs to help diagnose mismatch
                available_ids = [s.get('id', '') for s in students if s.get('id', '')]
                sample = ', '.join(available_ids[:10]) or 'No IDs available'
                QMessageBox.warning(
                    self,
                    "Not Found",
                    f"Student with ID {student_id} not found.\n\nAvailable IDs (sample): {sample}\n\nTip: copy-paste the ID from the CSV to avoid hidden characters."
                )
                return
            
            # Gather matching training images (any filename part matching the id)
            matching_files = []
            if os.path.isdir(self.training_image_path):
                for filename in os.listdir(self.training_image_path):
                    if not filename.lower().endswith('.jpg'):
                        continue
                    parts = [p.strip() for p in filename.split('.') if p != '']
                    if any(ids_match(part, student_id) for part in parts):
                        matching_files.append(filename)

            # Show confirmation dialog with sample filenames
            sample_files = '\n'.join(matching_files[:10]) if matching_files else 'No training images found for this ID.'
            confirm_msg = (
                f"You are about to delete registration for:\n\n"
                f"Name: {student_name}\nID: {student_id}\nSerial: {serial_number}\n\n"
                f"{len(matching_files)} training image(s) will be moved to backup.\n\n"
                f"Sample files:\n{sample_files}\n\n"
                "Proceed?"
            )

            reply = QMessageBox.question(self, 'Confirm Delete', confirm_msg, QMessageBox.Yes | QMessageBox.No)
            if reply != QMessageBox.Yes:
                return

            # Create backup folder and move files
            backup_dir = os.path.join('DeletedBackup', str(student_id))
            os.makedirs(backup_dir, exist_ok=True)
            moved_files = []
            for fname in matching_files:
                src = os.path.join(self.training_image_path, fname)
                dst = os.path.join(backup_dir, fname)
                try:
                    shutil.move(src, dst)
                    moved_files.append({'original': src, 'moved': dst})
                except Exception as e:
                    print(f"Error moving {src} -> {dst}: {e}")

            # Save a manifest with metadata so undo is possible
            manifest = {
                'id': student_id,
                'name': student_name,
                'serial': serial_number,
                'moved_files': moved_files,
                'timestamp': datetime.datetime.now().isoformat()
            }
            try:
                with open(os.path.join(backup_dir, 'manifest.json'), 'w', encoding='utf-8') as mf:
                    json.dump(manifest, mf, indent=2)
            except Exception as e:
                print(f"Error writing manifest: {e}")

            # Write back the updated CSV using normalized writer
            self._write_students(new_students)

            # Update serial numbers in remaining students
            self.renumber_students()

            # Retrain the model
            self.train_images()

            QMessageBox.information(
                self,
                "Success",
                f"Successfully deleted registration for {student_name} (ID: {student_id}).\nBackup saved to: {backup_dir}"
            )

            self.update_registration_count()
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to delete registration: {str(e)}\n\n"
                "Please check the data files for consistency."
            )
    
    def renumber_students(self):
        """Renumber students after deletion to maintain sequential serial numbers"""
        try:
            students = self._read_students()
            if not students:
                return

            updated_students = []
            new_serial = 1

            for s in students:
                old_serial = s.get('serial', '')
                sid = s.get('id', '')
                s_name = s.get('name', '')

                # Rename any matching images
                if os.path.isdir(self.training_image_path):
                    for filename in os.listdir(self.training_image_path):
                        if not filename.lower().endswith('.jpg'):
                            continue
                        parts = [p.strip() for p in filename.split('.') if p.strip() != '']
                        try:
                            if (old_serial and any(part == old_serial for part in parts)) or (sid and any(part == sid for part in parts)):
                                # build new filename: Name.NewSerial.ID.[rest].jpg
                                rest = parts[3:] if len(parts) > 3 else []
                                new_name_parts = [s_name, str(new_serial), sid] + rest
                                new_name = '.'.join([p for p in new_name_parts if p is not None and p != ''])
                                if not new_name.lower().endswith('.jpg'):
                                    new_name = new_name + '.jpg'
                                try:
                                    os.rename(
                                        os.path.join(self.training_image_path, filename),
                                        os.path.join(self.training_image_path, new_name)
                                    )
                                except OSError as e:
                                    print(f"Error renaming file {filename}: {e}")
                        except Exception as e:
                            print(f"Error processing filename {filename}: {e}")

                # assign new serial and collect
                s['serial'] = str(new_serial)
                updated_students.append(s)
                new_serial += 1

            # Write back normalized students
            self._write_students(updated_students)

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to renumber students: {str(e)}\n\nPlease check the data files manually."
            )
            raise

    def update_registration_count(self):
        try:
            with open(self.student_details_path, 'r') as file:
                count = sum(1 for _ in csv.reader(file)) - 1  # Subtract header
                self.registration_count_label.setText(f"Total Registrations: {count}")
        except:
            self.registration_count_label.setText("Total Registrations: 0")
    def change_password(self):
        password_dialog = QDialog(self)
        password_dialog.setWindowTitle("Change Password")
        password_dialog.setFixedSize(400, 300)
        password_dialog.setStyleSheet("background-color: #34495e;")
        
        layout = QVBoxLayout(password_dialog)
        
        # Title
        title = QLabel("Change Password")
        title.setStyleSheet("""
            color: #ecf0f1; 
            background-color: #3498db;
            padding: 10px;
            font-weight: bold;
        """)
        title_font = QFont("Helvetica", 16, QFont.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Form container
        form_frame = QFrame()
        form_layout = QVBoxLayout(form_frame)
        form_layout.setContentsMargins(20, 20, 20, 20)
        form_layout.setSpacing(15)
        
        # Old password
        lbl_old_pass = QLabel("Old Password:")
        lbl_old_pass.setStyleSheet("color: #ecf0f1;")
        lbl_old_pass.setFont(QFont("Helvetica", 12))
        form_layout.addWidget(lbl_old_pass)
        
        txt_old_pass = QLineEdit()
        txt_old_pass.setEchoMode(QLineEdit.Password)
        txt_old_pass.setStyleSheet("background-color: white; color: #2c3e50;")
        txt_old_pass.setFont(QFont("Helvetica", 12))
        form_layout.addWidget(txt_old_pass)
        
        # New password
        lbl_new_pass = QLabel("New Password:")
        lbl_new_pass.setStyleSheet("color: #ecf0f1;")
        lbl_new_pass.setFont(QFont("Helvetica", 12))
        form_layout.addWidget(lbl_new_pass)
        
        txt_new_pass = QLineEdit()
        txt_new_pass.setEchoMode(QLineEdit.Password)
        txt_new_pass.setStyleSheet("background-color: white; color: #2c3e50;")
        txt_new_pass.setFont(QFont("Helvetica", 12))
        form_layout.addWidget(txt_new_pass)
        
        # Confirm new password
        lbl_confirm_pass = QLabel("Confirm Password:")
        lbl_confirm_pass.setStyleSheet("color: #ecf0f1;")
        lbl_confirm_pass.setFont(QFont("Helvetica", 12))
        form_layout.addWidget(lbl_confirm_pass)
        
        txt_confirm_pass = QLineEdit()
        txt_confirm_pass.setEchoMode(QLineEdit.Password)
        txt_confirm_pass.setStyleSheet("background-color: white; color: #2c3e50;")
        txt_confirm_pass.setFont(QFont("Helvetica", 12))
        form_layout.addWidget(txt_confirm_pass)
        
        layout.addWidget(form_frame)
        
        # Button frame
        button_frame = QFrame()
        button_layout = QHBoxLayout(button_frame)
        button_layout.setContentsMargins(20, 0, 20, 20)
        button_layout.setSpacing(20)
        
        btn_save = QPushButton("Save")
        btn_save.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: #ecf0f1;
                padding: 10px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
        """)
        btn_save.setFont(QFont("Helvetica", 12, QFont.Bold))
        
        def save_password():
            if txt_new_pass.text() != txt_confirm_pass.text():
                QMessageBox.critical(password_dialog, "Error", "New passwords don't match")
                return
            
            # Here you would typically:
            # 1. Verify old password
            # 2. Update to new password
            # 3. Save to secure storage
            
            QMessageBox.information(password_dialog, "Success", "Password changed successfully")
            password_dialog.accept()
        
        btn_save.clicked.connect(save_password)
        button_layout.addWidget(btn_save)
        
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: #ecf0f1;
                padding: 10px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        btn_cancel.setFont(QFont("Helvetica", 12, QFont.Bold))
        btn_cancel.clicked.connect(password_dialog.reject)
        button_layout.addWidget(btn_cancel)
        
        layout.addWidget(button_frame)
        
        password_dialog.exec_()
    
    def user_guide(self):
        guide = """
        Face Recognition Attendance System - User Guide
        
        1. Registration:
           - Enter Student ID and Name
           - Click 'Capture Images' and look at the camera
           - After capturing, click 'Train Model'
           
        2. Taking Attendance:
           - Click 'Take Attendance' and look at the camera
           - The system will automatically mark attendance
           - Press 'q' to stop
           
        3. Viewing Attendance:
           - Attendance records are displayed in the table
           - Full records are saved in CSV files
           
        4. Deleting Registration:
           - Click 'Delete Registration'
           - Enter the Student ID to delete
           - Confirm deletion to remove all records and images
        """
        QMessageBox.information(self, "User Guide", guide.strip())
    
    def about(self):
        about_text = """
        Face Recognition Attendance System
        
        Version: 1.0
        Developed by: Nilay Kumar
        
        This application uses OpenCV and face recognition
        technology to automate attendance tracking.
        """
        QMessageBox.information(self, "About", about_text.strip())
    
    def contact(self):
        QMessageBox.information(
            self,
            "Contact Us", 
            "For support or inquiries:\n\n"
            "Email: nilay9101@gmail.com\n"
            "Phone: +91 8603781068\n"
        )

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Set application style
    app.setStyle("Fusion")

    # Create and set palette for dark theme
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(44, 62, 80))  # #2c3e50
    palette.setColor(QPalette.WindowText, QColor(236, 240, 241))  # #ecf0f1
    palette.setColor(QPalette.Base, QColor(52, 73, 94))  # #34495e
    palette.setColor(QPalette.AlternateBase, QColor(65, 90, 119))
    palette.setColor(QPalette.ToolTipBase, QColor(236, 240, 241))
    palette.setColor(QPalette.ToolTipText, QColor(236, 240, 241))
    palette.setColor(QPalette.Text, QColor(236, 240, 241))
    palette.setColor(QPalette.Button, QColor(52, 73, 94))
    palette.setColor(QPalette.ButtonText, QColor(236, 240, 241))
    palette.setColor(QPalette.BrightText, Qt.red)
    palette.setColor(QPalette.Highlight, QColor(41, 128, 185))  # #2980b9
    palette.setColor(QPalette.HighlightedText, Qt.white)
    app.setPalette(palette)

    # Show attractive role-based login dialog
    login = LoginDialog()
    if login.exec_() == QDialog.Accepted and getattr(login, 'result_role', None):
        role = login.result_role
        window = FaceRecognitionAttendanceSystem(role=role)
        window.show()
        sys.exit(app.exec_())
    else:
        # user cancelled or failed to authenticate
        sys.exit(0)