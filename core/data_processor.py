import pandas as pd
import os
import re
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import QTableWidgetItem

class DataProcessor:
    def __init__(self, global_data):
        self.global_data = global_data
        
    def run_system(self, main_window):
        """Run the main system processing"""
        product_code_raw = main_window.product_code_d.text()
        self.global_data.product_code = product_code_raw.upper()
        
        main_window.console_bar_log("Checking File Open Status")
        
        if self.global_data.file_status == 0:
            main_window.console_bar_log("!!!!!!!!!!!!!! No File opened !!!!!!!!!")
            main_window.message_box("NO File Open To Run Calculations")
            return
            
        if self.global_data.product_code == "":
            main_window.console_bar_log("Please assign a ////// PRODUCT CODE //////")
            main_window.message_box("Assign a product code")
            return
            
        main_window.console_bar_log("Checking for Boxes checked")
        self.data_extracter()
        self.directory_maker()
        
        # Check which options are selected and run corresponding functions
        # (Implementation continues similar to original run_system method)
        
    def data_extracter(self, df=None):
        """Extract and clean data from DataFrame"""
        if df is not None:
            return self._clean_dataframe(df)
        else:
            # Extract from global data (original implementation)
            pass
            
    def _clean_dataframe(self, df):
        """Clean and process DataFrame"""
        df = df.fillna('')
        
        # Convert text columns to uppercase
        text_columns = ['Names', 'Core', 'Front Lam', 'Back Lam', 'Grain Dir', 
                       'E 1 Name', 'E 2 Name', 'E 3 Name', 'E 4 Name', 
                       'P side', 'P 1 Type', 'P 2 Type']
        
        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].str.upper().fillna('')
                
        # Clean numeric columns
        numeric_columns = ['Lenghts', 'Widths', 'Thickness', 'Lam Thick Front', 
                          'Lam Thick Back', 'E 1 Thick', 'E 2 Thick', 'E 3 Thick', 'E 4 Thick']
        
        for col in numeric_columns:
            if col in df.columns:
                df[col] = self._extract_floats(df[col])
                
        return df
        
    def _extract_floats(self, series):
        """Extract float values from series"""
        clean_values = []
        for value in series:
            if isinstance(value, (int, float)):
                clean_values.append(float(value))
            else:
                match = re.findall(r'-?\d+\.?\d*', str(value))
                clean_values.append(float(match[0]) if match else '')
        return clean_values
        
    def directory_maker(self):
        """Create directory for output files"""
        directory_path = self.global_data.file_path + self.global_data.product_code
        
        try:
            os.mkdir(directory_path)
            print(f"Directory '{directory_path}' created successfully.")
        except FileExistsError:
            print(f"Directory '{directory_path}' already exists.")
        except Exception as e:
            print(f"An error occurred: {e}")
            
    def post_forming_data(self):
        """Process post-forming data"""
        # Implementation from original post_forming_data method
        pass
        
    # Add other processing methods (lam_over_size_d, core_over_size_d, etc.)