class GlobalData:
    def __init__(self):
        # File management
        self.log_old = "Console Log"
        self.file_status = 0
        self.all_file_paths = []
        self.file_index = 0
        self.file_name = ""
        self.file_path = ""
        self.save_loc = ""
        self.product_code = ""
        
        # Data arrays
        self.names = []
        self.lenghts = []
        self.widths = []
        self.thicknesss = []
        self.core_mat = []
        self.front_lam = []
        self.lam_thick_front = []
        self.back_lam = []
        self.lam_thick_back = []
        self.grain_dir = []
        self.e_1_name = []
        self.e_1_thick = []
        self.e_2_name = []
        self.e_2_thick = []
        self.e_3_name = []
        self.e_3_thick = []
        self.e_4_name = []
        self.e_4_thick = []
        self.p_side = []
        self.p_1_ty = []
        self.p_2_ty = []
        
        # Constants
        self.excess_lam = 12.0
        self.excess_core = 12.0
        self.max_len = 2438.4
        self.max_wid = 1219.2
        self.laminate_list = []
        self.lam_thick_list = []
        
        # Headers
        self.header_names = [
            "Names", "Lenghts", "Widths", "Thickness", "Core", "Front Lam", 
            "Lam Thick Front", "Back Lam", "Lam Thick Front", "Grain Dir", 
            "E 1 Name", "E 1 Thick", "E 2 Name", "E 2 Thick", "E 3 Name", 
            "E 3 Thick", "E 4 Name", "E 4 Thick", "P side", "P 1 Type", "P 2 Type"
        ]