import sys
import json
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QTableWidget, QTableWidgetItem, QFileDialog,
                             QMessageBox, QTabWidget, QTextEdit, QHeaderView,
                             QGroupBox, QStatusBar, QProgressBar, QFrame)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QPalette, QColor
import requests
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt


class ApiWorker(QThread):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)

    def __init__(self, operation, *args, **kwargs):
        super().__init__()
        self.operation = operation
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            if self.operation == 'upload':
                self.progress.emit('Reading CSV file...')
                result = self.upload_file(*self.args, **self.kwargs)
            elif self.operation == 'summary':
                self.progress.emit('Fetching summary data...')
                result = self.get_summary(*self.args, **self.kwargs)
            elif self.operation == 'history':
                self.progress.emit('Loading history...')
                result = self.get_history(*self.args, **self.kwargs)
            elif self.operation == 'report':
                self.progress.emit('Generating PDF report...')
                result = self.download_report(*self.args, **self.kwargs)
            else:
                result = None
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))

    def upload_file(self, file_path, credentials):
        url = 'http://localhost:8000/api/upload/'
        self.progress.emit('Uploading file to server...')
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(url, files=files, auth=credentials)
        return response.json()

    def get_summary(self, credentials):
        response = requests.get('http://localhost:8000/api/summary/', auth=credentials)
        if response.status_code == 404:
            return {'error': 'No data available', 'total_equipment_count': 0, 'average_flowrate': 0, 'average_pressure': 0, 'average_temperature': 0, 'equipment_type_distribution': {}}
        return response.json()

    def get_history(self, credentials):
        response = requests.get('http://localhost:8000/api/history/', auth=credentials)
        return response.json()

    def download_report(self, report_id, credentials, file_path):
        url = f'http://localhost:8000/api/report/{report_id}/'
        response = requests.get(url, auth=credentials)
        with open(file_path, 'wb') as f:
            f.write(response.content)
        return file_path


class LoginWindow(QMainWindow):
    login_successful = pyqtSignal(tuple)

    def __init__(self):
        super().__init__()
        self.setWindowTitle('Chemical Equipment Visualizer - Login')
        self.setFixedSize(450, 350)
        self.init_ui()
        self.apply_styles()

    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 #667eea, stop:1 #764ba2);
            }
            QLabel {
                color: white;
                font-weight: bold;
            }
            QLineEdit {
                background: white;
                border: 2px solid #ddd;
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #667eea;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #27ae60, stop:1 #229954);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #229954, stop:1 #1e8449);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #1e8449, stop:1 #27ae60);
            }
        """)

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)

        title = QLabel('Chemical Equipment Visualizer')
        title.setFont(QFont('Arial', 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel('Login to Access Dashboard')
        subtitle.setFont(QFont('Arial', 12))
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        layout.addSpacing(20)

        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('Enter Username')
        form_layout.addWidget(QLabel('Username:'))
        form_layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Enter Password')
        self.password_input.setEchoMode(QLineEdit.Password)
        form_layout.addWidget(QLabel('Password:'))
        form_layout.addWidget(self.password_input)

        layout.addLayout(form_layout)

        login_btn = QPushButton('🔐 Login')
        login_btn.clicked.connect(self.login)
        layout.addWidget(login_btn)

        demo_label = QLabel('Demo Credentials: admin / admin123')
        demo_label.setFont(QFont('Arial', 10))
        demo_label.setAlignment(Qt.AlignCenter)
        demo_label.setStyleSheet('color: rgba(255,255,255,0.8);')
        layout.addWidget(demo_label)

        layout.addStretch()

    def login(self):
        username = self.username_input.text()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, 'Error', 'Please enter username and password')
            return

        try:
            response = requests.get('http://localhost:8000/api/summary/', 
                                  auth=(username, password))
            # Check if authentication was successful (200 for data, 404 for no data but auth successful)
            if response.status_code in [200, 404]:
                self.login_successful.emit((username, password))
                self.close()
            elif response.status_code == 401:
                QMessageBox.warning(self, 'Error', 'Invalid username or password')
            else:
                QMessageBox.warning(self, 'Error', 'Authentication failed')
        except requests.exceptions.ConnectionError:
            QMessageBox.critical(self, 'Error', 'Cannot connect to server. Make sure Django backend is running on localhost:8000')
        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Login failed: {str(e)}')


class ChartWidget(FigureCanvas):
    def __init__(self, parent=None):
        self.fig = Figure(figsize=(10, 6), facecolor='white')
        super().__init__(self.fig)
        self.setParent(parent)
        self.axes = self.fig.add_subplot(111)

    def plot_equipment_distribution(self, data):
        self.axes.clear()
        if data:
            equipment_types = list(data.keys())
            counts = list(data.values())
            
            colors = ['#3498db', '#e74c3c', '#f39c12', '#27ae60', '#9b59b6', '#1abc9c']
            bars = self.axes.bar(equipment_types, counts, color=colors[:len(equipment_types)], 
                                edgecolor='white', linewidth=1, alpha=0.8)
            
            self.axes.set_title('Equipment Type Distribution', fontsize=16, fontweight='bold', pad=20)
            self.axes.set_xlabel('Equipment Type', fontsize=12, fontweight='bold')
            self.axes.set_ylabel('Count', fontsize=12, fontweight='bold')
            
            # Add value labels on bars
            for bar, count in zip(bars, counts):
                height = bar.get_height()
                self.axes.text(bar.get_x() + bar.get_width()/2., height + 0.3,
                              f'{int(count)}', ha='center', va='bottom', 
                              fontweight='bold', fontsize=11)
            
            # Style the grid
            self.axes.grid(True, alpha=0.3, linestyle='--')
            self.axes.set_axisbelow(True)
            
            # Rotate x-axis labels
            plt.setp(self.axes.get_xticklabels(), rotation=45, ha='right', fontweight='bold')
            
            # Add background color
            self.axes.set_facecolor('#f8f9fa')
        
        self.fig.tight_layout()
        self.draw()


class DashboardWindow(QMainWindow):
    def __init__(self, credentials):
        super().__init__()
        self.credentials = credentials
        self.setWindowTitle('Chemical Equipment Visualizer')
        self.setGeometry(100, 100, 1400, 900)
        self.apply_styles()
        self.init_ui()
        self.load_data()

    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8f9fa;
            }
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #dee2e6;
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #2c3e50;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #27ae60, stop:1 #229954);
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #229954, stop:1 #1e8449);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #1e8449, stop:1 #27ae60);
            }
            QPushButton:disabled {
                background: #95a5a6;
            }
            QLabel {
                color: #2c3e50;
            }
            QTextEdit {
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 8px;
                background-color: #f8f9fa;
            }
            QTableWidget {
                border: 1px solid #dee2e6;
                border-radius: 6px;
                background-color: white;
                gridline-color: #e9ecef;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #e9ecef;
            }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #34495e, stop:1 #2c3e50);
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
                font-size: 12px;
            }
        """)

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)

        # Header
        header_layout = QHBoxLayout()
        title = QLabel('🏭 Chemical Equipment Dashboard')
        title.setFont(QFont('Arial', 20, QFont.Bold))
        title.setStyleSheet('color: #2c3e50;')
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        logout_btn = QPushButton('🚪 Logout')
        logout_btn.clicked.connect(self.logout)
        logout_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #e74c3c, stop:1 #c0392b);
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #c0392b, stop:1 #a93226);
            }
        """)
        header_layout.addWidget(logout_btn)
        
        layout.addLayout(header_layout)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage('Ready')

        # Tab widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                background-color: white;
                border-radius: 6px;
            }
            QTabBar::tab {
                background: #e9ecef;
                padding: 8px 16px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background: white;
                border-bottom: 2px solid #3498db;
            }
        """)
        layout.addWidget(self.tabs)

        # Dashboard tab
        dashboard_tab = QWidget()
        dashboard_layout = QVBoxLayout(dashboard_tab)
        dashboard_layout.setSpacing(15)

        # Upload Section
        upload_group = QGroupBox("📁 CSV Upload")
        upload_layout = QVBoxLayout(upload_group)
        
        file_select_layout = QHBoxLayout()
        self.file_path_label = QLabel('No file selected')
        self.file_path_label.setStyleSheet('color: #6c757d; font-style: italic;')
        file_select_layout.addWidget(self.file_path_label)
        
        browse_btn = QPushButton('📂 Browse CSV')
        browse_btn.clicked.connect(self.browse_file)
        file_select_layout.addWidget(browse_btn)
        
        upload_btn = QPushButton('📤 Upload')
        upload_btn.clicked.connect(self.upload_file)
        file_select_layout.addWidget(upload_btn)
        
        upload_layout.addLayout(file_select_layout)
        dashboard_layout.addWidget(upload_group)

        # Summary Section
        summary_group = QGroupBox("📊 Summary Statistics")
        summary_layout = QVBoxLayout(summary_group)
        
        self.summary_text = QTextEdit()
        self.summary_text.setMaximumHeight(120)
        self.summary_text.setReadOnly(True)
        self.summary_text.setFont(QFont('Courier', 10))
        summary_layout.addWidget(self.summary_text)
        
        dashboard_layout.addWidget(summary_group)

        # Chart Section
        chart_group = QGroupBox("📈 Equipment Type Distribution")
        chart_layout = QVBoxLayout(chart_group)
        
        self.chart = ChartWidget()
        chart_layout.addWidget(self.chart)
        
        dashboard_layout.addWidget(chart_group)

        self.tabs.addTab(dashboard_tab, '📊 Dashboard')

        # History tab
        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)
        
        history_group = QGroupBox("📋 Upload History (Last 5 uploads)")
        history_group_layout = QVBoxLayout(history_group)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(['📄 Filename', '📅 Upload Time', '🔢 Total Count', '⚙️ Actions'])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.history_table.verticalHeader().setVisible(False)
        history_group_layout.addWidget(self.history_table)
        
        history_layout.addWidget(history_group)
        
        self.tabs.addTab(history_tab, '📚 History')

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, 'Select CSV File', '', 'CSV files (*.csv)')
        if file_path:
            self.selected_file = file_path
            file_name = file_path.split('/')[-1].split('\\')[-1]
            self.file_path_label.setText(f'📄 {file_name}')
            self.file_path_label.setStyleSheet('color: #27ae60; font-weight: bold;')

    def upload_file(self):
        if not hasattr(self, 'selected_file'):
            QMessageBox.warning(self, '⚠️ Warning', 'Please select a CSV file first')
            return

        self.status_bar.showMessage('Uploading file...')
        self.worker = ApiWorker('upload', self.selected_file, self.credentials)
        self.worker.finished.connect(self.on_upload_finished)
        self.worker.error.connect(self.on_error)
        self.worker.progress.connect(self.status_bar.showMessage)
        self.worker.start()

    def load_data(self):
        self.status_bar.showMessage('Loading data...')
        self.load_summary()
        self.load_history()

    def load_summary(self):
        self.worker = ApiWorker('summary', self.credentials)
        self.worker.finished.connect(self.on_summary_loaded)
        self.worker.error.connect(self.on_error)
        self.worker.progress.connect(self.status_bar.showMessage)
        self.worker.start()

    def load_history(self):
        self.worker = ApiWorker('history', self.credentials)
        self.worker.finished.connect(self.on_history_loaded)
        self.worker.error.connect(self.on_error)
        self.worker.progress.connect(self.status_bar.showMessage)
        self.worker.start()

    def on_upload_finished(self, data):
        if 'error' in data:
            QMessageBox.critical(self, '❌ Error', data['error'])
            self.status_bar.showMessage('Upload failed')
        else:
            QMessageBox.information(self, '✅ Success', 'File uploaded successfully!')
            self.status_bar.showMessage('Upload completed')
            self.load_summary()
            self.load_history()
            self.file_path_label.setText('No file selected')
            self.file_path_label.setStyleSheet('color: #6c757d; font-style: italic;')

    def on_summary_loaded(self, data):
        if 'error' in data:
            self.summary_text.setText(f'Error: {data["error"]}')
            self.status_bar.showMessage('No data available')
            return

        summary_text = f"""🏭 Total Equipment Count: {data.get('total_equipment_count', 'N/A')}
💧 Average Flowrate: {data.get('average_flowrate', 'N/A')}
🔧 Average Pressure: {data.get('average_pressure', 'N/A')}
🌡️ Average Temperature: {data.get('average_temperature', 'N/A')}"""
        
        self.summary_text.setText(summary_text)
        
        # Update chart
        equipment_dist = data.get('equipment_type_distribution', {})
        self.chart.plot_equipment_distribution(equipment_dist)
        
        self.status_bar.showMessage('Summary loaded')

    def on_history_loaded(self, data):
        self.history_table.setRowCount(len(data))
        
        for row, item in enumerate(data):
            self.history_table.setItem(row, 0, QTableWidgetItem(item.get('filename', '')))
            self.history_table.setItem(row, 1, QTableWidgetItem(item.get('upload_time', '')))
            self.history_table.setItem(row, 2, QTableWidgetItem(str(item.get('total_count', ''))))
            
            download_btn = QPushButton('📄 Download Report')
            download_btn.clicked.connect(lambda checked, id=item['id']: self.download_report(id))
            self.history_table.setCellWidget(row, 3, download_btn)
        
        self.status_bar.showMessage('History loaded')

    def download_report(self, report_id):
        file_path, _ = QFileDialog.getSaveFileName(self, 'Save Report', f'equipment_report_{report_id}.pdf', 'PDF files (*.pdf)')
        if file_path:
            self.status_bar.showMessage('Generating PDF report...')
            self.worker = ApiWorker('report', report_id, self.credentials, file_path)
            self.worker.finished.connect(lambda path: QMessageBox.information(self, '✅ Success', f'Report saved to {path}'))
            self.worker.error.connect(self.on_error)
            self.worker.progress.connect(self.status_bar.showMessage)
            self.worker.start()

    def on_error(self, error_msg):
        QMessageBox.critical(self, '❌ Error', error_msg)
        self.status_bar.showMessage('Error occurred')

    def logout(self):
        self.close()
        self.login_window = LoginWindow()
        self.login_window.login_successful.connect(self.show_dashboard)
        self.login_window.show()

    def show_dashboard(self, credentials):
        self.credentials = credentials
        self.show()
        self.load_data()


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Set application font
    font = QFont('Segoe UI', 9)
    app.setFont(font)
    
    login_window = LoginWindow()
    dashboard_window = None

    def show_dashboard(credentials):
        nonlocal dashboard_window
        dashboard_window = DashboardWindow(credentials)
        dashboard_window.show()

    login_window.login_successful.connect(show_dashboard)
    login_window.show()

    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
