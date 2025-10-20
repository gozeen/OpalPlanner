from PyQt5.QtWidgets import (QMainWindow, QFrame, QLabel, QPushButton, QTabWidget, 
                           QCheckBox, QTextBrowser, QStatusBar, QFileDialog, 
                           QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, 
                           QLineEdit, QMessageBox, QShortcut)
from PyQt5 import uic, QtGui
from PyQt5.QtGui import QDragEnterEvent, QDropEvent
from PyQt5.QtCore import Qt
import os

from core.data_processor import DataProcessor
from core.file_manager import FileManager
from core.database import Database
from models.data_models import GlobalData
from ui.styles import get_tab_stylesheet

class MainWindow(QMainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        
        # Initialize components
        self.global_data = GlobalData()
        self.data_processor = DataProcessor(self.global_data)
        self.file_manager = FileManager(self.global_data)
        self.database = Database()
        
        self.setup_ui()
        self.connect_signals()
        self.initialize_application()
        
    def setup_ui(self):
        """Load and setup the UI"""
        uic.loadUi("ZA_DIRECTOR.ui", self)
        self.setWindowIcon(QtGui.QIcon('img/icon.jpg'))
        
        # Find widgets
        self.find_widgets()
        self.setup_main_tab()
        self.setAcceptDrops(True)
        
    def find_widgets(self):
        """Find all UI widgets"""
        self.logo = self.findChild(QLabel, "logo")
        self.open_button = self.findChild(QPushButton, "open_button")
        self.close_button = self.findChild(QPushButton, "close_button")
        self.run_button = self.findChild(QPushButton, "run_button")
        self.lam_over_size = self.findChild(QCheckBox, "lam_ovs")
        self.core_over_size = self.findChild(QCheckBox, "core_ovs")
        self.finish_cut = self.findChild(QCheckBox, "finish_cut")
        self.post_forming = self.findChild(QCheckBox, "post_pf")
        self.edges = self.findChild(QCheckBox, "edges")
        self.labels = self.findChild(QCheckBox, "labels_print")
        self.save_file = self.findChild(QPushButton, "save_button")
        self.status_bar = self.findChild(QStatusBar, "statusbar")
        self.console_bar_2 = self.findChild(QTextBrowser, "consol_bar_2")
        self.product_code_d = self.findChild(QLineEdit, "product_code_box")
        self.save_as = self.findChild(QPushButton, "save_as_button")
        self.last_code_btn = self.findChild(QPushButton, "last_used_code_btn")
        self.center_frame = self.findChild(QFrame, "center")
        self.side_tabs = self.findChild(QTabWidget, "side_tab")
        
    def setup_main_tab(self):
        """Setup the main tab widget"""
        if not self.center_frame.layout():
            self.center_frame.setLayout(QVBoxLayout())
            
        self.main_tab = QTabWidget()
        self.main_tab.setTabPosition(QTabWidget.North)
        self.main_tab.setStyleSheet(get_tab_stylesheet())
        self.center_frame.layout().addWidget(self.main_tab)
        
    def connect_signals(self):
        """Connect all signals and slots"""
        # Button connections
        self.save_as.clicked.connect(self.save_as_file)
        self.save_file.clicked.connect(self.save_file_handler)
        self.open_button.clicked.connect(self.get_file_paths)
        self.close_button.clicked.connect(self.close_file)
        self.run_button.clicked.connect(self.run_system)
        self.last_code_btn.clicked.connect(self.add_last_code)
        
        # Checkbox connections
        self.lam_over_size.stateChanged.connect(self.btn_status)
        self.core_over_size.stateChanged.connect(self.btn_status)
        self.finish_cut.stateChanged.connect(self.btn_status)
        
        # Shortcuts
        self.setup_shortcuts()
        
    def setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        QShortcut(Qt.CTRL + Qt.Key_S, self).activated.connect(self.save_file_handler)
        QShortcut(Qt.CTRL + Qt.Key_O, self).activated.connect(self.get_file_paths)
        QShortcut(Qt.CTRL + Qt.SHIFT + Qt.Key_S, self).activated.connect(self.save_as_file)
        
    def initialize_application(self):
        """Initialize application data"""
        self.database.initialize()
        self.init_setup()
        
    def init_setup(self):
        """Initial setup from database"""
        self.database.get_paths(self.global_data)
        self.last_code_btn.setText(self.global_data.product_code)
        
    # Drag and Drop methods
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()
            
    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.CopyAction)
            event.accept()
        else:
            event.ignore()
            
    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.CopyAction)
            event.accept()
            self.file_manager.handle_dropped_files(event.mimeData().urls(), self)
            
    # Button status handler
    def btn_status(self):
        """Handle checkbox state changes"""
        if not self.lam_over_size.isChecked() and not self.core_over_size.isChecked():
            self.post_forming.setChecked(False)
        elif self.lam_over_size.isChecked() or self.core_over_size.isChecked():
            self.post_forming.setChecked(True)
            
        if not self.finish_cut.isChecked():
            if self.core_over_size.isChecked() or self.lam_over_size.isChecked():
                self.post_forming.setChecked(True)
                self.edges.setChecked(False)
            else:
                self.edges.setChecked(False)
                self.post_forming.setChecked(False)
        elif self.finish_cut.isChecked():
            self.edges.setChecked(True)
            self.post_forming.setChecked(True)
    
    # File operations
    def get_file_paths(self):
        """Open file dialog and load file"""
        self.file_manager.open_file_dialog(self)
        
    def open_file(self, file_path):
        """Open and display file content"""
        self.file_manager.open_file(file_path, self.main_tab, self)
        
    def close_file(self):
        """Close currently opened file"""
        self.file_manager.close_file(self.main_tab, self)
        
    def save_file_handler(self):
        """Save current file"""
        self.file_manager.save_file(self.global_data, self)
        
    def save_as_file(self):
        """Save file with new name"""
        self.file_manager.save_as_file(self.global_data, self)
        
    # System operations
    def run_system(self):
        """Run the main system processing"""
        self.data_processor.run_system(self)
        
    def add_last_code(self):
        """Add last used product code"""
        self.product_code_d.setText(self.global_data.product_code)
        
    # Utility methods
    def message_box(self, message_string):
        """Show message box"""
        msg = QMessageBox()
        msg.setWindowTitle("INFO")
        msg.setText(message_string)
        msg.setIcon(QMessageBox.Information)
        msg.exec_()
        
    def console_bar_log(self, log):
        """Update console log"""
        self.global_data.log_old = self.global_data.log_old + "\n" + log
        self.console_bar_2.setText(self.global_data.log_old)
        self.console_bar_2.moveCursor(QtGui.QTextCursor.End)
        
    def closeEvent(self, event):
        """Handle application close event"""
        self.file_manager.handle_close_event(event, self.global_data, self)