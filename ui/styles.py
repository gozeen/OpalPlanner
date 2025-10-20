def get_tab_stylesheet():
    return """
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
    """

def get_sheet_tab_stylesheet():
    return """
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
    """

def get_table_stylesheet():
    return """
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
    """