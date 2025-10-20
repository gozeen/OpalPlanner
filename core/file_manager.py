import os
import pandas as pd
from PyQt5.QtWidgets import (QFileDialog, QTabWidget, QWidget, QVBoxLayout, 
                           QTableWidget, QMessageBox)
from PyQt5.QtCore import QUrl

class FileManager:
    def __init__(self, global_data):
        self.global_data = global_data
        
    def is_excel_file(self, file_path):
        """Check if file is a valid Excel file"""
        try:
            pd.read_excel(file_path)
            return True
        except Exception:
            return False
            
    def handle_dropped_files(self, urls, main_window):
        """Handle files dropped onto the application"""
        file_paths = [url.toLocalFile() for url in urls]
        
        for file_path in file_paths:
            if self.is_excel_file(file_path):
                self.open_file(file_path, main_window.main_tab, main_window)
                
    def open_file_dialog(self, main_window):
        """Open file dialog and load selected file"""
        file_path = self.global_data.file_path or ""
        fname = QFileDialog.getOpenFileName(main_window, "Select EXCEL FILES ONLY", 
                                           file_path, "Excel files (*.xlsx)")
        file_path = fname[0]
        
        if file_path:
            self.open_file(file_path, main_window.main_tab, main_window)
            
    def open_file(self, file_path, main_tab, main_window):
        """Open and display Excel file"""
        if not file_path:
            main_window.console_bar_log("No file was selected.")
            return
            
        try:
            # Load Excel file
            df_dict = pd.read_excel(file_path, sheet_name=None)
            
            # Update global data
            self.global_data.file_name = file_path
            self.global_data.file_path = os.path.dirname(file_path) + "/"
            
            # Create UI for the file (implementation continues...)
            # This would include creating tabs and tables similar to original open_file method
            
            main_window.console_bar_log(f"Loaded file: {file_path}")
            self.global_data.file_status += 1
            
        except Exception as e:
            main_window.console_bar_log(f"Error loading file: {e}")
            main_window.message_box(f"Error loading file: {e}")
            
    def close_file(self, main_tab, main_window):
        """Close currently opened file"""
        if self.global_data.file_status == 0:
            main_window.console_bar_log("No File opened")
            main_window.message_box("No File open")
        else:
            main_window.console_bar_log("closing the opened file")
            current_tab = main_tab.currentIndex()
            main_tab.removeTab(current_tab)
            self.global_data.file_status -= 1
            
    def save_file(self, global_data, main_window):
        """Save current file"""
        if global_data.file_status == 0:
            main_window.console_bar_log("No file opened to save")
            main_window.message_box("No File opened to save")
            return
            
        # Implementation continues...
        
    def save_as_file(self, global_data, main_window):
        """Save file with new name"""
        if global_data.file_status == 0:
            main_window.console_bar_log("No file opened to save")
            main_window.message_box("No File opened to save")
            return
            
        # Implementation continues...
        
    def handle_close_event(self, event, global_data, main_window):
        """Handle application close event"""
        if global_data.file_status == 0:
            main_window.close()
        else:
            reply = QMessageBox.question(main_window, "Confirmation", 
                                       "Are you sure you want to close the application?\nBefore saving the file", 
                                       QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel)
            if reply == QMessageBox.No:
                event.accept()
            elif reply == QMessageBox.Yes:
                self.save_file(global_data, main_window)
                main_window.close()
            else:
                event.ignore()