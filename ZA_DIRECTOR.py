#pip install PyQt5 openpyxl python-barcode pillow pandas pywinstyles


from PyQt5.QtWidgets import QMainWindow, QFrame, QApplication, QLabel, QPushButton,QTabWidget, QCheckBox, QTextBrowser, QStatusBar,QFileDialog, QWidget, QVBoxLayout, QTableWidget, QTableWidget ,QTableWidgetItem,QLineEdit, QMessageBox, QShortcut
from PyQt5 import uic, QtGui
from PyQt5.QtGui import QPixmap, QColor, QBrush, QDragEnterEvent, QDropEvent
from PyQt5.QtCore import Qt
import sys
import openpyxl
from barcode import Code128
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw, ImageFont
import os
import pandas as pd
import re
import sqlite3
import pywinstyles


#default_file_path = "G:\\My Drive\\ALL PROJECTS"
log_old = "Console Log"
file_status = 0
all_file_paths = []
file_index = 0
file_name = ""
file_path = ""
save_loc = ""
product_code = ""
names = [] #first column list of data\\\\\ NAMES OF THE PANLES
lenghts = [] # Second column
widths = [] #3rd column
thicknesss =[] #Forth column
core_mat = [] #core material column
front_lam = [] # FRONT LAMINATE NAME
lam_thick_front = []
back_lam = [] # BACKING LAMINATE NAME
lam_thick_back = []
grain_dir = [] #GRAIN DIRECTION  """  ONLY .. L .. W .. IS ALLOWED 'L' = ACROSS THE LENTH AND 'W' = ACROOS TH WIDTH"""
e_1_name = [] # EDGE 1
e_1_thick = []
e_2_name = [] #EDGE 2
e_2_thick = []
e_3_name = [] # EDGE 3
e_3_thick = []
e_4_name = [] #EDGE 4   ////// MAKE SURE THEY ARE REFRENCED IN CLOCKWISE DIRECTION, WHERE '1' IS FIRST PERSON VIEW
e_4_thick = []
p_side = []# POSTFORMIN
p_1_ty = []
p_2_ty = []
excess_lam = 12.0
excess_core = 12.0
max_len = 2438.4
max_wid = 1219.2
lmainate_list = []
lam_thick_list = []
header_names = ["Names","Lenghts","Widths","Thickness","Core","Front Lam","Lam Thick Front","Back Lam","Lam Thick Front","Grain Dir","E 1 Name","E 1 Thick","E 2 Name","E 2 Thick","E 3 Name","E 3 Thick","E 4 Name","E 4 Thick","P side","P 1 Type","P 2 Type"]


class UI(QMainWindow): # APP INITIALIZATION
	def __init__(self):
		super(UI, self).__init__()

		# Load the ui file	
		uic.loadUi("ZA_DIRECTOR.ui", self)

		# Set icon 
		self.setWindowIcon(QtGui.QIcon('img/icon.jpg'))

		# Define our Widgets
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
		self.save_as = self.findChild(QPushButton,"save_as_button")
		self.last_code_btn = self.findChild(QPushButton, "last_used_code_btn")
		self.center_frame = self.findChild(QFrame,"center")
		self.side_tabs = self.findChild(QTabWidget,"side_tab")
		self.main_tab = QTabWidget()

		# lets put up the logo /////////////  ITS BEEN SETUP IN THE 'UI' FILE //////////////
		#self.pixmap = QPixmap("img\\logo.jpg")
		#self.logo.setPixmap(self.pixmap)

		# Set a cheackbox "checked" by default
		#self.finish_cut.setChecked(True)
		self.setAcceptDrops(True)

		# Do something WITH THE BUTTONS
		self.save_as.clicked.connect(self.saveAs)
		self.save_file.clicked.connect(self.saved)
		self.open_button.clicked.connect(self.get_file_paths)
		self.close_button.clicked.connect(self.close_file)
		self.run_button.clicked.connect(self.run_system)
		self.last_code_btn.clicked.connect(self.add_last_code)

		#If set state of the checkboxes automatically
		self.lam_over_size.stateChanged.connect(lambda:self.btnStatus())
		self.core_over_size.stateChanged.connect(lambda:self.btnStatus())
		self.finish_cut.stateChanged.connect(lambda:self.btnStatus())

		# console logs default setter dont worry about it
		self.console_bar_2.setText(f'Console Log')

		# Setup Shortcuts
		self.save_shortcut = QShortcut(Qt.CTRL + Qt.Key_S, self)
		self.save_shortcut.activated.connect(self.saved)
		self.save_shortcut = QShortcut(Qt.CTRL + Qt.Key_O, self)
		self.save_shortcut.activated.connect(self.get_file_paths)
		self.save_shortcut = QShortcut(Qt.CTRL + Qt.SHIFT + Qt.Key_S, self)
		self.save_shortcut.activated.connect(self.saveAs)

		# Assign a layout to center_frame if it doesn't already have one
		if not self.center_frame.layout():
			self.center_frame.setLayout(QVBoxLayout())

		self.main_tab = QTabWidget()
		self.main_tab.setTabPosition(QTabWidget.North)  # Tabs on the top (default)

		# Apply CSS to the main_tab
		self.main_tab.setStyleSheet("""
		    QTabWidget::pane {
		        border-top: 2px solid #1aa3ff;
		        background: rgb(25,25,25);
		    }
		    QTabBar::tab:selected {
		        background: #1aa3ff;
		        color: white;
		    }
		    QTabBar::tab:!selected {
		        background: #262626;
		        color: white;
		    }
		    QTabBar::tab:!selected:hover {
		        background: #999;
		    }
		    QTabBar::tab {
		        padding: 6px;
		        padding-left: 16px;
		        padding-right: 16px;
		    }
		""")
		# Add main_tab to the center_frame's layou
		self.center_frame.layout().addWidget(self.main_tab)
		#self.get_paths()

		# Show The App
		self.show()
		#DATA BASE SETUP
		self.initialize()
		self.init_setup()
		# Auto Maximize the window
		self.showMaximized()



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
		global file_name
		global file_path
		global all_file_paths
		global file_index
		if event.mimeData().hasUrls():
			event.setDropAction(Qt.CopyAction)
			event.accept()
			all_file_paths = [u.toLocalFile() for u in event.mimeData().urls()]
			print(all_file_paths)
			f = 0
			for i in all_file_paths:
				if self.is_excel_file(all_file_paths[f]):
					fnama = all_file_paths[f]
					file_name = all_file_paths[f]
					self.open_file(fnama)

					slash_pos = file_name.rfind('/')
					slash_pos +=1
					file_path = file_name[0:slash_pos]

					self.set_paths()
				else:
					#self.console_bar_log("Not a excel file")
					#self.message_box("ONLY EXCEL FILES ALLOWED !!!!!")
					pass
				f+=1

	def is_excel_file(self,file_path):
		try:
			wb = openpyxl.load_workbook(file_path)
			return True
		except Exception as e:
			return False


	def initialize(self):	
		try:
			#create database 
			conn=sqlite3.connect('opal_director_1.db')
			#cursor
			c = conn.cursor()
			#creat a table
			c.execute("""CREATE TABLE IF NOT EXISTS FILE_PATHS(
				OPENED text,
				SAVED text,
				PRODUCT_CODE text
				)""")
			conn.commit()
		# log erros
		except sqlite3.Error as error:
			self.console_bar_log(f" something went wrong: {error}")
		#close connection
		finally:
			if conn:
				conn.close()
		# CODE END
	def btnStatus(self):
		#//////////////////////////////////////////////////////////////////
		if self.lam_over_size.isChecked() == False:
			self.post_forming.setChecked(False)
			#pass
		elif self.lam_over_size.isChecked() == True or self.core_over_size.isChecked() == True:
			self.post_forming.setChecked(True)
		#//////////////////////////////////////////////////////////////////
		if self.core_over_size.isChecked() == False:
			self.post_forming.setChecked(False)
			#pass
		elif self.core_over_size.isChecked() == True or self.lam_over_size.isChecked() == True:
			self.post_forming.setChecked(True)
		#///////////////////////////////////////////////////////////////////
		if self.finish_cut.isChecked() == False:
			if self.core_over_size.isChecked() == True or self.lam_over_size.isChecked() == True:
				self.post_forming.setChecked(True)
				self.edges.setChecked(False)
			else:
				self.edges.setChecked(False)
				self.post_forming.setChecked(False)
		elif self.finish_cut.isChecked() == True:
			self.edges.setChecked(True)
			self.post_forming.setChecked(True)

	def set_paths(self):
		global save_loc
		global file_path
		global product_code
		try:
			#create database 
			conn=sqlite3.connect('opal_director_1.db')
			#cursor
			c = conn.cursor()
			#delete everything in the table
			c.execute('DELETE FROM FILE_PATHS;',)
			#write data to table
			c.execute("""INSERT INTO FILE_PATHS (OPENED,SAVED,PRODUCT_CODE) VALUES (?,?,?)""",(file_path,save_loc,product_code))
			#c.execute("SELECT * FROM FILE_PATHS")
			#data = c.fetchall()
			#print(data)
			conn.commit()

		except sqlite3.Error as error:
			self.console_bar_log(f" something went wrong: {error}")
			#print(f" something went wrong: {error}")

		finally:
			if conn:
				conn.close()
		# CODE END

	def get_paths(self):
		global save_loc
		global file_path
		global product_code
		try:
			#create database 
			conn=sqlite3.connect('opal_director_1.db')
			#cursor
			c = conn.cursor()
			# get last opened file path
			c.execute("SELECT OPENED FROM FILE_PATHS")
			opened = c.fetchone()
			for opene in opened:
				#print(opene)
				file_path = opene
			# get last saved as file path but this isnt working anyway
			c.execute("SELECT SAVED FROM FILE_PATHS")
			saved = c.fetchone()
			for savee in saved:
				#print(savee)
				save_loc = savee
			#get last used product code
			c.execute("SELECT PRODUCT_CODE FROM FILE_PATHS")
			pro_cod = c.fetchone()
			for pro in pro_cod:
				#print(pro)
				product_code = pro
			conn.commit()

		except sqlite3.Error as error:
			self.console_bar_log(f" something went wrong: {error}")

		finally:
			if conn:
				conn.close()
		# CODE END
	def add_last_code(self):
		global product_code
		self.product_code_box.setText(product_code)
	def init_setup(self):
		global product_code
		self.get_paths()
		self.last_code_btn.setText(product_code)
		#print(product_code)

	def get_file_paths(self):
		global file_name
		global file_path

		#get data from data base of paths
		self.get_paths()

		self.console_bar_log("open a file")
		#open file dialog
		fname = QFileDialog.getOpenFileName(self, "select EXCEL FILES ONLY",file_path, "Excel files(*.xlsx)" )
		fnama = fname[0]
		file_name = fname[0]
		self.open_file(fnama)
		
		slash_pos = file_name.rfind('/')
		slash_pos +=1
		file_path = file_name[0:slash_pos]

		if file_path == '':
			pass
		else:
			self.set_paths()


	# ... other parts of the code remain the same ...

	def open_file(self, fnam):  # Triggered by the open button
		global file_name, file_path
		global file_status
		global file_index
		global header_names
		header_count = len(header_names)

		if fnam == '':
			self.console_bar_log("No file was selected.")
			return  # Fixed missing return indentation
		else:
			try:
				# Load the Excel file with pandas
				self.dfDict = pd.read_excel(fnam, sheet_name=None)

				# Create a secondary QTabWidget for sheets
				sheet_tabs = QTabWidget()
				sheet_tabs.setTabPosition(QTabWidget.South)  # Tabs on the bottom

				# Apply CSS to the sheet_tabs
				sheet_tabs.setStyleSheet("""
					QTabWidget::pane {
						border-bottom: 2px solid #1aa3ff;
						background: rgb(25,25,25);
						border-top:none;
					}
					QTabBar::tab:selected {
						background: #1aa3ff;
						color: white;
					}
					QTabBar::tab:!selected {
						background: #262626;
						color: white;
					}
					QTabBar::tab:!selected:hover {
						background: #999;
					}
					QTabBar::tab {
						padding: 6px;
						padding-left: 16px;
						padding-right: 16px;
					}
				""")
				for sheet_name, df in self.dfDict.items():
					# Ensure the DataFrame has at least  len(header_names)
					num_columns = df.shape[1]
					required_columns = len(header_names)

					if num_columns < required_columns:
						for i in range(num_columns, required_columns):
							df[f'Extra_{i}'] = ''
					if num_columns <= required_columns:
						df.columns = header_names
					else:
						extra_headers = [f"Extra_{i}" for i in range(num_columns - required_columns)]
						df.columns = header_names + extra_headers
					self.dfDict[sheet_name] = df

					# Preprocess data with data_extractor
					self.dfDict[sheet_name] = self.data_extracter(df)

					# Create a tab for each sheet
					sheet_tab = QWidget()
					table_widget = QTableWidget()
					table_widget.setRowCount(self.dfDict[sheet_name].shape[0])
					table_widget.setColumnCount(df.shape[1])
					table_widget.setHorizontalHeaderLabels(df.columns)

					table_widget.setStyleSheet("""
					    QTableWidget {
					        background-color: rgb(50,50,50);
					        color: white;
					        border:none;
					    }
					    QHeaderView::section {
					        background-color: rgb(60,60,60);
					    }
					    QHeaderView:selected {
					        background-color:#1aa3ff;
					    }
					""")

					# Populate the table with data
					for row_idx, row_data in self.dfDict[sheet_name].iterrows():
					    for col_idx, cell_data in enumerate(row_data):
					        table_widget.setItem(row_idx, col_idx, QTableWidgetItem(str(cell_data)))

					# Add the table to the sheet tab
					sheet_layout = QVBoxLayout()
					sheet_layout.addWidget(table_widget)
					sheet_tab.setLayout(sheet_layout)

					# Add the sheet tab to the sheet_tabs QTabWidget
					sheet_tabs.addTab(sheet_tab, sheet_name)


				# Get the file name and set as main tab name
				slash_pos = fnam.rfind('/')
				tab_name = fnam[slash_pos + 1:]
				self.main_tab.addTab(QWidget(), tab_name)

				# Add the secondary sheet_tabs QTabWidget to the main tab
				self.main_tab.widget(file_status).setLayout(QVBoxLayout())
				self.main_tab.widget(file_status).layout().addWidget(sheet_tabs)

				# Update the console log
				self.console_bar_log(f"Loaded file: {file_name}")
				file_status += 1
				file_index += 1
				self.set_paths()

			except Exception as e:
				self.console_bar_log(f"Error loading file: {e}")
				self.message_box(f"Error loading file: {e}")

	def data_extracter(self, df):

		df = df.fillna('')
#//////////////////////////////////////////////////////////////////////////////////////////////
		#convert names to upper case
		df['Names'] = df['Names'].str.upper()
		df['Names'] = df['Names'].fillna('')

		df['Core'] = df['Core'].str.upper()
		df['Core'] = df['Core'].fillna('')

		df['Front Lam'] = df['Front Lam'].str.upper()
		df['Front Lam'] = df['Front Lam'].fillna('')

		df['Back Lam'] = df['Back Lam'].str.upper()
		df['Back Lam'] = df['Back Lam'].fillna('')

		df['Grain Dir'] = df['Grain Dir'].str.upper()
		df['Grain Dir'] = df['Grain Dir'].fillna('')

		df['E 1 Name'] = df['E 1 Name'].str.upper()
		df['E 1 Name'] = df['E 1 Name'].fillna('')

		df['E 2 Name'] = df['E 2 Name'].str.upper()
		df['E 2 Name'] = df['E 2 Name'].fillna('')

		df['E 3 Name'] = df['E 3 Name'].str.upper()
		df['E 3 Name'] = df['E 3 Name'].fillna('')

		df['E 4 Name'] = df['E 4 Name'].str.upper()
		df['E 4 Name'] = df['E 4 Name'].fillna('')

		df['P side'] = df['P side'].str.upper()
		df['P side'] = df['P side'].fillna('')

		df['P 1 Type'] = df['P 1 Type'].str.upper()
		df['P 1 Type'] = df['P 1 Type'].fillna('')

		df['P 2 Type'] = df['P 2 Type'].str.upper()
		df['P 2 Type'] = df['P 2 Type'].fillna('')

#//////////////////////////////////////////////////////////////////////////////////////////////		
		# Extract floats from lengths
		clean_lenghts = []
		for value in df['Lenghts']:
			if isinstance(value, (int , float)):
				clean_lenghts.append(float(value))
			else:
				match = re.findall(r'-?\d+\.?\d*',value)
				clean_lenghts.append(float(match[0]) if match else None)
		df['Lenghts'] = clean_lenghts
		df['Lenghts'] = df['Lenghts'].fillna('')
		#print(df)

#////////////////////////////////////////////////////////////////////////////////////////////////
		# Extract floats
		clean_width = []
		for value in df['Widths']:
			if isinstance(value, (int , float)):
				clean_width.append(float(value))
			else:
				match = re.findall(r'-?\d+\.?\d*',value)
				clean_width.append(float(match[0]) if match else None)
		df['Widths'] = clean_width
		df['Widths'] = df['Widths'].fillna('')
		#print(clean_width)
#////////////////////////////////////////////////////////////////////////////////////////////////
		# Extract floats
		clean_thick = []
		for value in df['Thickness']:
			if isinstance(value, (int , float)):
				clean_thick.append(float(value))
			else:
				match = re.findall(r'-?\d+\.?\d*',value)
				clean_thick.append(float(match[0]) if match else None)
		df['Thickness'] = clean_thick
		df['Thickness'] = df['Thickness'].fillna('')
#////////////////////////////////////////////////////////////////////////////////////////////////
		clean_thick_f = []
		for value in df['Lam Thick Front']:
			if isinstance(value, (int , float)):
				clean_thick_f.append(float(value))
			else:
				match = re.findall(r'-?\d+\.?\d*',value)
				clean_thick_f.append(float(match[0]) if match else None)
		df['Lam Thick Front'] = clean_thick_f
		df['Lam Thick Front'] = df['Lam Thick Front'].fillna('')
#////////////////////////////////////////////////////////////////////////////////////////////////
		clean_thick_b = []
		for value in df['Lam Thick Back']:
			if isinstance(value, (int , float)):
				clean_thick_b.append(float(value))
			else:
				match = re.findall(r'-?\d+\.?\d*',value)
				clean_thick_b.append(float(match[0]) if match else None)
		df['Lam Thick Back'] = clean_thick_b
		df['Lam Thick Back'] = df['Lam Thick Back'].fillna('')
#////////////////////////////////////////////////////////////////////////////////////////////////
		clean_e1 = []
		for value in df['E 1 Name']:
			if isinstance(value, (int , float)):
				clean_e1.append(float(value))
			else:
				match = re.findall(r'-?\d+\.?\d*',value)
				clean_e1.append(float(match[0]) if match else None)
		df['E 1 Name'] = clean_e1
		df['E 1 Name'] = df['E 1 Name'].fillna('')
#////////////////////////////////////////////////////////////////////////////////////////////////
		clean_e2 = []
		for value in df['E 2 Name']:
			if isinstance(value, (int , float)):
				clean_e2.append(float(value))
			else:
				match = re.findall(r'-?\d+\.?\d*',value)
				clean_e2.append(float(match[0]) if match else None)
		df['E 2 Name'] = clean_e2
		df['E 2 Name'] = df['E 2 Name'].fillna('')
#////////////////////////////////////////////////////////////////////////////////////////////////
		clean_e3 = []
		for value in df['E 3 Name']:
			if isinstance(value, (int , float)):
				clean_e3.append(float(value))
			else:
				match = re.findall(r'-?\d+\.?\d*',value)
				clean_e3.append(float(match[0]) if match else None)
		df['E 3 Name'] = clean_e3
		df['E 3 Name'] = df['E 3 Name'].fillna('')
#////////////////////////////////////////////////////////////////////////////////////////////////
		clean_e4 = []
		for value in df['E 4 Name']:
			if isinstance(value, (int , float)):
				clean_e4.append(float(value))
			else:
				match = re.findall(r'-?\d+\.?\d*',value)
				clean_e4.append(float(match[0]) if match else None)
		df['E 4 Name'] = clean_e4
		df['E 4 Name'] = df['E 4 Name'].fillna('')
#////////////////////////////////////////////////////////////////////////////////////////////////		
		return df

	def close_file(self): #check file button function
		global file_status
		if file_status == 0:
			self.console_bar_log("No File opened")
			self.message_box("No File open")
		else:
			self.console_bar_log("closing the opened file")
			current_tab = self.main_tab.currentIndex()
			self.main_tab.removeTab(current_tab)
			file_status -=1

	def run_system(self): #check file button function
		global file_status
		global product_code
		product_code_raw = self.product_code_d.text()
		product_code =product_code_raw.upper()
		self.set_paths()
		self.console_bar_log("Checking File Open Status")
		

		if file_status == 1:
			if product_code == "":
				self.console_bar_log("Please assign a ////// PRODUCT CODE //////")
				self.message_box("Assign a product code")

			else:
				self.console_bar_log("Checking for Boxes checked")
				self.data_extracter()
				self.directory_maker()

				counter = 0
				if self.lam_over_size.isChecked() == True:
					counter+=1
				if self.core_over_size.isChecked() == True:
					counter+=1
				if self.finish_cut.isChecked() == True:
					counter+=1

				if counter >=1:
					# first run laminate over size function and also check if post forming is on
					if self.lam_over_size.isChecked() == True:
						self.console_bar_log("Laminate Over Size Selected")
						if self.post_forming.isChecked() == True:
							self.console_bar_log("Post-Forming Selected")
							self.lam_over_size_d("pf_on")

						else:
							self.lam_over_size_d("pf_off")

					# first run laminate over size function and also check if post forming is on
					if self.core_over_size.isChecked() == True:
						self.console_bar_log("Core Over Size Selected")
						if self.post_forming.isChecked() == True:
							self.console_bar_log("Post-Forming Selected")
							self.core_over_size_d("pf_on")

						else:
							self.core_over_size_d("pf_off")

					# Finish cutting check whether pf and egdes are on then pass the states
					if self.finish_cut.isChecked() == True:
						self.console_bar_log("Finish Cutting Selected")
						if self.post_forming.isChecked() == True:
							pf = "pf_on"
							self.console_bar_log("Post-Forming Selected")

						else:
							pf = "pf_off"

						if self.edges.isChecked() == True:
							ed = "ed_on"
							self.console_bar_log("Edges Selected")

						else:
							ed = "ed_off"

						self.finish_cut_d(pf,ed)


					if self.labels.isChecked() == True:
						
						self.console_bar_log("Labels OPTION ISN'T AVAILABLE AT THE MOMENT  SORRY !!!!!!!!")
						self.message_box("option not available")
						#self.labels_d()

				else :
					self.console_bar_log("Select any of the outputs")
					self.message_box("Select any output options")

		else:
			self.console_bar_log("!!!!!!!!!!!!!!           No File opened         !!!!!!!!!")
			self.message_box(" NO File Open To Run Calculations")

	def directory_maker(self):
		global file_path
		global product_code
		self.console_bar_log("making folders") # make folderssss

		try:
		    os.mkdir(file_path+product_code)
		    self.console_bar_log(f"Directory '{file_path+product_code}' created successfully.")
		except FileExistsError:
		    self.console_bar_log(f"Directory '{file_path+product_code}' already exists.")
		except PermissionError:
		    self.console_bar_log(f"Permission denied: Unable to create '{file_path+product_code}'.")
		except Exception as e:
		    self.console_bar_log(f"An error occurred: {e}")

	
	def post_forming_data(self):
		global p_side
		global p_1_ty
		global p_2_ty
		
		c = 0
		for i in p_1_ty:
			if p_1_ty[c] == "1" or p_1_ty[c] == "PF1":
				p_1_ty[c] = 25.0
			elif p_1_ty[c] == "2" or p_1_ty[c] == "PF2":
				p_1_ty[c] = 50.0
			elif p_1_ty[c] == "3" or p_1_ty[c] == "PF3":
				p_1_ty[c] = 50.0
			elif p_1_ty[c] == "4" or p_1_ty[c] == "PF4":
				p_1_ty[c] = 75.0
			elif p_1_ty[c] == "5" or p_1_ty[c] == "PF5":
				p_1_ty[c] = 50.0
			elif p_1_ty[c] == "6" or p_1_ty[c] == "PF6":
				p_1_ty[c] = 12.5
			elif p_1_ty[c] == "7" or p_1_ty[c] == "PF7":
				p_1_ty[c] = 75.0
			elif p_1_ty[c] == "":
				p_1_ty[c] = 0.0
			elif p_1_ty[c] == "0" or p_1_ty[c] == "0.0":
				p_1_ty[c] = 0.0
			else:
				self.console_bar_log(f"error in col 17 row {c}" )
			c+=1
		c=0
		for i in p_side:
			if p_2_ty[c] == "1" or p_2_ty[c] == "PF1":
				p_2_ty[c] = 25.0
			elif p_2_ty[c] == "2" or p_2_ty[c] == "PF2":
				p_2_ty[c] = 50.0
			elif p_2_ty[c] == "3" or p_2_ty[c] == "PF3":
				p_2_ty[c] = 50.0
			elif p_2_ty[c] == "4" or p_2_ty[c] == "PF4":
				p_2_ty[c] = 75.0
			elif p_2_ty[c] == "5" or p_2_ty[c] == "PF5":
				p_2_ty[c] = 50.0
			elif p_2_ty[c] == "6" or p_2_ty[c] == "PF6":
				p_2_ty[c] = 12.5
			elif p_2_ty[c] == "7" or p_2_ty[c] == "PF7":
				p_2_ty[c] = 75.0
			elif p_2_ty[c] == "":
				p_2_ty[c] = 0.0
			elif p_1_ty[c] == "0" or p_1_ty[c] == "0.0":
				p_1_ty[c] = 0.0
			else:
				self.console_bar_log(f"error in col 17 row {c}" )
			c += 1
	def set_row_color(self, row, color_set):
		row_count = self.excel_board.rowCount()
		row_count += 1
		for j in range(row_count):
			self.excel_board.item(row, j).setBackground(QColor(color_set))
			self.excel_board.item(row, j).setForeground(QBrush(QColor('black')))

	def lam_over_size_d(self,pf):
		self.console_bar_log("Running Laminate Over Sizer\n Generating Data")
		global log_old
		global file_status
		global file_name
		global file_path
		global save_loc
		global product_code
		global names
		global lenghts
		global widths
		global thicknesss
		global core_mat
		global front_lam
		global lam_thick_front
		global back_lam
		global lam_thick_back
		global grain_dir
		global e_1_name
		global e_1_thick
		global e_2_name
		global e_2_thick
		global e_3_name
		global e_3_thick
		global e_4_name
		global e_4_thick
		global p_side
		global p_1_ty
		global p_2_ty
		global excess_lam
		global excess_core
		global max_len
		global max_wid
		global header_names
		global lmainate_list
		global lam_thick_list
		

		"""try:
		    os.mkdir(file_path+product_code+"/"+"laminate "+ product_code)
		    self.console_bar_log(f"Directory '{file_path+product_code+"/"+"laminate "+ product_code}' created successfully.")
		except FileExistsError:
		    self.console_bar_log(f"Directory '{file_path+product_code+"/"+"laminate "+ product_code}' already exists.")
		except PermissionError:
		    self.console_bar_log(f"Permission denied: Unable to create '{file_path+product_code+"/"+"laminate "+ product_code}'.")
		except Exception as e:
		    self.console_bar_log(f"An error occurred: {e}")"""
		#print(pf)

		# lets start making the required cut list////////////////
		self.data_extracter()# for fresh data
		self.post_forming_data() # convert pf to float values

		
		
		i=0
		for f in names:

			le = lenghts[i]
			wid = widths[i]
			gd = grain_dir[i]
			pf_side = p_side[i]
			pf_1 = p_1_ty[i]
			pf_2 = p_2_ty[i]
			#i+=1
			if lenghts[i] == '' and widths[i] == '':
				#print("empty")
				pass
			elif lenghts[i] == '':
				self.set_row_color(i,"#ff6666")
			elif widths[i] == '':
				self.set_row_color(i,"#ff6666")
			else:
				if pf == "pf_on":
					if lenghts[i]<= max_len and widths[i] <= max_wid: # make sure both lenght and width are with in 8 feet and 4 feet respectivly 
						if grain_dir[i] == "W": # ///////////////lets first consider grain direction on widths////////////////////
							if lenghts[i] > max_wid:# make sure lenght is with-in 4feet 'to make sure no non possible'
								#self.console_bar_log("cant handle grain direction on width with longer length ' gd = case 1'")
								self.set_row_color(i,"#ffaa00")
							else:
								if p_side[i] == "L": # sets new widths
									if p_1_ty[i] == 0.0:
										p_1_ty[i]=excess_lam
									if p_2_ty[i] == 0.0:
										p_2_ty[i]=excess_lam
									widths[i] = p_1_ty[i] + widths[i] + p_2_ty[i]
									lenghts[i]= excess_lam + lenghts[i]

								elif p_side[i] == "W": # set new lenghts
									if p_1_ty[i] == 0.0:
										p_1_ty[i]=excess_lam
									if p_2_ty[i] == 0.0:
										p_2_ty[i]=excess_lam
									lenghts[i] = p_1_ty[i] + lenghts[i] + p_2_ty[i]
									widths[i]= excess_lam + widths[i]

								else:
									lenghts[i]= excess_lam + lenghts[i]
									widths[i]= excess_lam + widths[i]

						elif grain_dir[i] == "L": # /////////////then setup data in grain direction in lenghts//////////
							if p_side[i] == "L": # sets new widths
								if p_1_ty[i] == 0.0:
									p_1_ty[i]=excess_lam
								if p_2_ty[i] == 0.0:
									p_2_ty[i]=excess_lam
								widths[i] = p_1_ty[i] + widths[i] + p_2_ty[i]
								lenghts[i]= excess_lam + lenghts[i]

							elif p_side[i] == "W":# set new lenghts
								if p_1_ty[i] == 0.0:
									p_1_ty[i]=excess_lam
								if p_2_ty[i] == 0.0:
									p_2_ty[i]=excess_lam
								lenghts[i] = p_1_ty[i] + lenghts[i] + p_2_ty[i]
								widths[i]= excess_lam + widths[i]

							else:
								lenghts[i]= excess_lam + lenghts[i]
								widths[i]= excess_lam + widths[i]

						else: # ///////////////////////////if no grain direction is mentionsed//////////////////
							if p_side[i] == "L": # sets new widths
								if p_1_ty[i] == 0.0:
									p_1_ty[i]=excess_lam
								if p_2_ty[i] == 0.0:
									p_2_ty[i]=excess_lam
								widths[i] = p_1_ty[i] + widths[i] + p_2_ty[i]
								lenghts[i]= excess_lam + lenghts[i]

							elif p_side[i] == "W":# set new lenghts
								if p_1_ty[i] == 0.0:
									p_1_ty[i]=excess_lam
								if p_2_ty[i] == 0.0:
									p_2_ty[i]=excess_lam
								lenghts[i] = p_1_ty[i] + lenghts[i] + p_2_ty[i]
								widths[i]= excess_lam + widths[i]

							else:
								lenghts[i]= excess_lam + lenghts[i]
								widths[i]= excess_lam + widths[i]
					else:
						#self.console_bar_log("yet to setup joint setup")
						self.set_row_color(i,"#ffaa00")

				elif pf=="pf_off":
					if lenghts[i]<= max_len and widths[i] <= max_wid: # make sure both lenght and width are with in 8 feet and 4 feet respectivly 
						if grain_dir[i] == "W": # ///////////////lets first consider grain direction on widths////////////////////
							if lenghts[i] > max_wid:# make sure lenght is with-in 4feet 'to make sure no non possible'
								#self.console_bar_log("cant handle grain direction on width with longer length ' gd = case 1'")
								self.set_row_color(i,"#ffaa00")
							else:
								lenghts[i]= excess_lam + lenghts[i]
								widths[i]= excess_lam + widths[i]

						elif grain_dir[i] == "L": # /////////////then setup data in grain direction in lenghts//////////
							lenghts[i]= excess_lam + lenghts[i]
							widths[i]= excess_lam + widths[i]

						else: # ///////////////////////////if no grain direction is mentionsed//////////////////
							lenghts[i]= excess_lam + lenghts[i]
							widths[i]= excess_lam + widths[i]
					else:
							#self.console_bar_log("yet to setup joint setup")
							self.set_row_color(i,"#ffaa00")
						
				i+=1
		# EXIT OUT OF LOOP
		self.data_extracter()# for fresh data

		df = pd.DataFrame()

		df['Names'] = pd.Series(names)
		df['Lenghts'] = pd.Series(lenghts)
		df['Widths'] = pd.Series(widths)
		df['Laminate'] = pd.Series(lmainate_list)
		df['Grain Dir'] = pd.Series(grain_dir)
		df['Lam Thickness'] = pd.Series(lam_thick_list)

		"""try:
			os.remove(finish_folder+ product_code+'.xlsx')
		except FileExistsError:
		    self.console_bar_log(f"File already exists.")
		except PermissionError:
		    self.console_bar_log(f"Permission denied:Better close the open excel file: .")
		except Exception as e:
			#print(f"Better close the open excel file, An error occurred: {e}")
			self.console_bar_log(f"Better close the open excel file, An error occurred: {e}")"""
		
		try:
			writer= pd.ExcelWriter(file_path+product_code+"/"+ product_code+'_lam_over_size.xlsx', engine='xlsxwriter')
			df.to_excel(writer,sheet_name='Sheet1',index=False)
			writer._save()
			self.console_bar_log(f"File created and saved.")
		except FileExistsError:
		    self.console_bar_log(f"File already exists.")
		    self.message_box(f"File already exists.")
		except PermissionError:
		    self.console_bar_log(f"Permission denied:Better close the open excel file: .")
		    self.message_box(f"Permission denied:Better close the open excel file")
		except Exception as e:
			#print(f"Better close the open excel file, An error occurred: {e}")
			self.console_bar_log(f"Better close the open excel file, An error occurred: {e}")
			self.message_box(f"Better close the open excel file, An error occurred: {e}")


	def core_over_size_d(self,pf):
		self.console_bar_log("Running Core Over Sizer\n Generating Data")
		global log_old
		global file_status
		global file_name
		global file_path
		global save_loc
		global product_code
		global names
		global lenghts
		global widths
		global thicknesss
		global core_mat
		global front_lam
		global lam_thick_front
		global back_lam
		global lam_thick_back
		global grain_dir
		global e_1_name
		global e_1_thick
		global e_2_name
		global e_2_thick
		global e_3_name
		global e_3_thick
		global e_4_name
		global e_4_thick
		global p_side
		global p_1_ty
		global p_2_ty
		global excess_lam
		global excess_core
		global max_len
		global max_wid
		global header_names

		self.data_extracter()# for fresh data
		self.post_forming_data() # convert pf to float values
		half_excess_core = excess_core/2
		
		i=0
		for f in names:

			le = lenghts[i]
			wid = widths[i]
			th = thicknesss[i]
			pf_side = p_side[i]
			pf_1 = p_1_ty[i]
			pf_2 = p_2_ty[i]
			#i+=1
			if lenghts[i] == '' and widths[i] == '':
				#print("empty")
				pass
			elif lenghts[i] == '':
				self.set_row_color(i,"#ff6666")
			elif widths[i] == '':
				self.set_row_color(i,"#ff6666")
			else:
				if pf == "pf_on":
					if lenghts[i]<= max_len and widths[i] <= max_wid: # make sure both lenght and width are with in 8 feet and 4 feet respectivly 
						if p_1_ty[i] != 0.0 and  p_2_ty[i] != 0.0:
							#print("both side post_forming")
							if p_side[i] == "L": # sets new widths
								widths[i] = excess_core + widths[i]

							elif p_side[i] == "W": # set new lenghts
								lenghts[i] = excess_core + lenghts[i]

							else:
								lenghts[i]= excess_core + lenghts[i]
								widths[i]= excess_core + widths[i]

						else: # /////////////////// means one of the sides are only molded/////////////
							#print("single side post_forming")
							if p_side[i] == "L": # sets new widths
								widths[i] = half_excess_core + widths[i]

							elif p_side[i] == "W": # set new lenghts
								lenghts[i] = half_excess_core + lenghts[i]

							else:
								lenghts[i]= excess_core + lenghts[i]
								widths[i]= excess_core + widths[i]
					else:
						#self.console_bar_log("yet to setup joint setup")
						self.set_row_color(i,"#ffaa00")

				elif pf=="pf_off":
					if lenghts[i]<= max_len and widths[i] <= max_wid: # make sure both lenght and width are with in 8 feet and 4 feet respectivly 
						lenghts[i]= excess_core + lenghts[i]
						widths[i]= excess_core + widths[i]
					else:
						#self.console_bar_log("yet to setup joint setup")
						self.set_row_color(i,"#ffaa00")
						
				i+=1
		# EXIT OUT OF LOOP
		self.data_extracter()# for fresh data

		df = pd.DataFrame()

		df['Names'] = pd.Series(names)
		df['Lenghts'] = pd.Series(lenghts)
		df['Widths'] = pd.Series(widths)
		df['Thickness'] = pd.Series(thicknesss)
		df['Core'] = pd.Series(core_mat)
		df['P side'] = pd.Series(p_side)
		df['P 1 Type'] = pd.Series(p_1_ty)
		df['P 2 Type'] = pd.Series(p_2_ty)

		"""try:
			os.remove(finish_folder+ product_code+'.xlsx')
		except FileExistsError:
		    self.console_bar_log(f"File already exists.")
		except PermissionError:
		    self.console_bar_log(f"Permission denied:Better close the open excel file: .")
		except Exception as e:
			#print(f"Better close the open excel file, An error occurred: {e}")
			self.console_bar_log(f"Better close the open excel file, An error occurred: {e}")"""
		
		try:
			writer= pd.ExcelWriter(file_path+product_code+"/"+ product_code+'_core_over_size.xlsx', engine='xlsxwriter')
			df.to_excel(writer,sheet_name='Sheet1',index=False)
			writer._save()
			self.console_bar_log(f"File created and saved.")
		except FileExistsError:
		    self.console_bar_log(f"File already exists.")
		    self.message_box(f"File already exists.")
		except PermissionError:
		    self.console_bar_log(f"Permission denied:Better close the open excel file: .")
		    self.message_box(f"Permission denied:Better close the open excel file")
		except Exception as e:
			#print(f"Better close the open excel file, An error occurred: {e}")
			self.console_bar_log(f"Better close the open excel file, An error occurred: {e}")
			self.message_box(f"Better close the open excel file, An error occurred: {e}")

		
	def finish_cut_d(self,pf,ed):
		global log_old
		global file_status
		global file_name
		global file_path
		global save_loc
		global product_code
		global names
		global lenghts
		global widths
		global thicknesss
		global core_mat
		global front_lam
		global lam_thick_front
		global back_lam
		global lam_thick_back
		global grain_dir
		global e_1_name
		global e_1_thick
		global e_2_name
		global e_2_thick
		global e_3_name
		global e_3_thick
		global e_4_name
		global e_4_thick
		global p_side
		global p_1_ty
		global p_2_ty
		global excess_lam
		global excess_core
		global max_len
		global max_wid
		global header_names
		self.console_bar_log("Running  Finish Cutting Programes in .XML formate\n Generating Data")

	def labels_d(self,lam,core,finish):
		global file_name
		global file_path
		global project_name
		global names
		global lenghts
		global widths
		global thicknesss
		global names
		global lenghts
		global widths
		global thicknesss
		global core_mat
		global front_lam
		global back_lam
		global grain_dir
		global e_1_name
		global e_1_thick
		global e_2_name
		global e_2_thick
		global e_3_name
		global e_3_thick
		global e_4_name
		global e_4_thick
		global p_side
		global p_1_ty
		global p_2_ty

		self.console_bar_log("Preparing Lables\n Generating Data")

		try:
		    os.mkdir(file_path+product_code+"/"+"labels")
		    self.console_bar_log(f"Directory '{file_path+product_code+"/"+"labels"}' created successfully.")
		except FileExistsError:
		    self.console_bar_log(f"Directory '{file_path+product_code+"/"+"labels"}' already exists.")
		except PermissionError:
		    self.console_bar_log(f"Permission denied: Unable to create '{file_path+product_code+"/"+"labels"}'.")
		except Exception as e:
		    self.console_bar_log(f"An error occurred: {e}")


		options = {
			'write_text': False,
		    'module_height': 8,
		    'quiet_zone': 5,
		    'margin_bottom':8,
		    'margin_top':1
		}

		for i, code in enumerate(names):
			bar = Code128(code, writer=ImageWriter())
			bar.save("C:\\Users\\gozee\\PROJECT\\temp\\"+code,options=options)
			#print(i)
			#myText = "hurry"

			myImage = Image.open('C:\\Users\\gozee\\PROJECT\\temp\\'+code+'.png')
			textFont = ImageFont.truetype("arial.ttf",46)
			editeImage = ImageDraw.Draw(myImage)
			editeImage.text((50,120), code,("black"),font=textFont)
			os.remove("C:\\Users\\gozee\\PROJECT\\temp\\"+code+".png")
			myImage.save("C:\\Users\\gozee\\PROJECT\\YZ\\"+code+'.png')

	def saved(self):
		global log_old
		global file_status
		global file_name
		global file_path
		global save_loc
		global product_code
		global names
		global lenghts
		global widths
		global thicknesss
		global core_mat
		global front_lam
		global lam_thick_front
		global back_lam
		global lam_thick_back
		global grain_dir
		global e_1_name
		global e_1_thick
		global e_2_name
		global e_2_thick
		global e_3_name
		global e_3_thick
		global e_4_name
		global e_4_thick
		global p_side
		global p_1_ty
		global p_2_ty
		global excess_lam
		global excess_core
		global max_len
		global max_wid
		global header_names
		if file_status == 0:
			self.console_bar_log("No file opened to save")
			self.message_box("No File opened to save")

		if file_status == 1:
			self.console_bar_log("Saving File")
			current_tab = self.main_tab.currentIndex()
			self.data_extracter()
			df = pd.DataFrame()
			df['Names'] = pd.Series(names)
			df['Lenghts'] = pd.Series(lenghts)
			df['Widths'] = pd.Series(widths)
			df['Thickness'] = pd.Series(thicknesss)
			df['Core'] = pd.Series(core_mat)
			df['Front Lam'] = pd.Series(front_lam)
			df['Lam Thick Front'] = pd.Series(lam_thick_front)
			df['Back Lam'] = pd.Series(back_lam)
			df['Lam Thick Back'] = pd.Series(lam_thick_back)
			df['Grain Dir'] = pd.Series(grain_dir)
			df['E 1 Name'] = pd.Series(e_1_name)
			df['E 1 Thick'] = pd.Series(e_1_thick)
			df['E 2 Name'] = pd.Series(e_2_name)
			df['E 2 Thick'] = pd.Series(e_2_thick)
			df['E 3 Name'] = pd.Series(e_3_name)
			df['E 3 Thick'] = pd.Series(e_3_thick)
			df['E 4 Name'] = pd.Series(e_4_name)
			df['E 4 Thick'] = pd.Series(e_4_thick)
			df['P side'] = pd.Series(p_side)
			df['P 1 Type'] = pd.Series(p_1_ty)
			df['P 2 Type'] = pd.Series(p_2_ty)

			
			try:
				writer= pd.ExcelWriter(file_name, engine='xlsxwriter')
				df.to_excel(writer,sheet_name='Sheet1',index=False)
				writer._save()
				self.console_bar_log(f"File and saved.")
			except FileExistsError:
			    self.console_bar_log(f"File already exists.")
			    self.message_box(f"File already exists")
			except PermissionError:
			    self.console_bar_log(f"Permission denied:Better close the open excel file: .")
			    self.message_box(f"Permission denied:Better close the open excel file: .")
			except Exception as e:
				#print(f"Better close the open excel file, An error occurred: {e}")
				self.console_bar_log(f"Better close the open excel file, An error occurred: {e}")
				self.message_box(f"Better close the open excel file, An error occurred: {e}")

	def saveAs(self):
		global log_old
		global file_status
		global file_name
		global file_path
		global save_loc
		global product_code
		global names
		global lenghts
		global widths
		global thicknesss
		global core_mat
		global front_lam
		global lam_thick_front
		global back_lam
		global lam_thick_back
		global grain_dir
		global e_1_name
		global e_1_thick
		global e_2_name
		global e_2_thick
		global e_3_name
		global e_3_thick
		global e_4_name
		global e_4_thick
		global p_side
		global p_1_ty
		global p_2_ty
		global excess_lam
		global excess_core
		global max_len
		global max_wid
		global header_names

		if file_status == 0:
			self.console_bar_log("No file opened to save")
			self.message_box("No File opened to save")

		if file_status == 1:
			save_loc = QFileDialog.getSaveFileName(self, "select EXCEL FILES ONLY",save_loc, "Excel files(*.xlsx)" )
			save_loc = save_loc[0]

			if save_loc == "":
				pass
			else:
				self.set_paths()
				self.console_bar_log("Saving File")
				self.data_extracter()
				df = pd.DataFrame()
				df['Names'] = pd.Series(names)
				df['Lenghts'] = pd.Series(lenghts)
				df['Widths'] = pd.Series(widths)
				df['Thickness'] = pd.Series(thicknesss)
				df['Core'] = pd.Series(core_mat)
				df['Front Lam'] = pd.Series(front_lam)
				df['Lam Thick Front'] = pd.Series(lam_thick_front)
				df['Back Lam'] = pd.Series(back_lam)
				df['Lam Thick Back'] = pd.Series(lam_thick_back)
				df['Grain Dir'] = pd.Series(grain_dir)
				df['E 1 Name'] = pd.Series(e_1_name)
				df['E 1 Thick'] = pd.Series(e_1_thick)
				df['E 2 Name'] = pd.Series(e_2_name)
				df['E 2 Thick'] = pd.Series(e_2_thick)
				df['E 3 Name'] = pd.Series(e_3_name)
				df['E 3 Thick'] = pd.Series(e_3_thick)
				df['E 4 Name'] = pd.Series(e_4_name)
				df['E 4 Thick'] = pd.Series(e_4_thick)
				df['P side'] = pd.Series(p_side)
				df['P 1 Type'] = pd.Series(p_1_ty)
				df['P 2 Type'] = pd.Series(p_2_ty)

				
				try:
					writer= pd.ExcelWriter(save_loc, engine='xlsxwriter')
					df.to_excel(writer,sheet_name='Sheet1',index=False)
					writer._save()
					self.console_bar_log(f"File and saved.")
				except FileExistsError:
				    self.console_bar_log(f"File already exists.")
				except PermissionError:
				    self.console_bar_log(f"Permission denied:Better close the open excel file: .")
				except Exception as e:
					#print(f"Better close the open excel file, An error occurred: {e}")
					self.console_bar_log(f"Better close the open excel file, An error occurred: {e}")

	def message_box(self,message_string):
		msg = QMessageBox()
		msg.setWindowTitle("INFO")
		msg.setText(message_string)
		msg.setIcon(QMessageBox.Information)
		x = msg.exec_()
	def console_bar_log(self, log): #console bar function
		global log_old
		self.console_bar_2.setText(log_old+"\n" + log)
		self.console_bar_2.moveCursor(QtGui.QTextCursor.End)
		log_old = log_old +"\n"+ log

	def closeEvent(self, event):
		global file_status
		if file_status == 0:
			#con = QMessageBox.question(self, "Confirmation", "Are you sure you want to close the application?",QMessageBox.Yes | QMessageBox.Close)
			#if con == QMessageBox.Yes:
			#	event.accept()  # Close the app
			#else:
			#	event.ignore() #Dont close the app
			self.close()
		else:
			con = QMessageBox.question(self, "Confirmation", "Are you sure you want to close the application?\n Before saving the file", QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel)
			if con == QMessageBox.No:
				event.accept()  # Close the app
			elif con == QMessageBox.Yes:
				self.saved()
				self.close()
			else:
				event.ignore() #Dont close the app

# Initialize the App
app=QApplication(sys.argv + ['--platform', 'windows:darkmode=1'])
#app=QApplication(sys.argv)
UIWindow = UI()
app.exec_()