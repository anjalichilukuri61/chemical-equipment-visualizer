# Chemical Equipment Parameter Visualizer (Hybrid Web + Desktop)

A full-stack hybrid application that allows users to upload CSV files containing chemical equipment data, analyze the data using Django REST API, and visualize the results through both a web interface (React) and a desktop application (PyQt5).

## Project Structure

```
chemical_equipment_project/
│
├── backend/                    # Django REST API
│   ├── chemical_equipment_backend/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── equipment/              # Django app
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   └── admin.py
│   ├── manage.py
│   ├── requirements.txt
│   └── db.sqlite3
│
├── chemical_web/               # React web frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.js
│   │   │   ├── Dashboard.js
│   │   │   ├── EquipmentChart.js
│   │   │   ├── Login.css
│   │   │   └── Dashboard.css
│   │   ├── App.js
│   │   └── App.css
│   ├── package.json
│   └── public/
│
├── chemical_desktop/           # PyQt5 desktop application
│   ├── main.py
│   └── requirements.txt
│
├── sample_equipment_data.csv   # Sample data for testing
└── README.md
```

## Features

### Backend (Django + DRF)
- CSV file upload and processing with Pandas
- Data validation and summary statistics calculation
- SQLite database with history tracking (last 5 uploads)
- PDF report generation
- Basic authentication
- RESTful API endpoints

### Web Frontend (React)
- User authentication interface
- CSV file upload functionality
- Real-time data visualization with Chart.js
- Summary statistics display
- Upload history with PDF download
- Responsive design

### Desktop Frontend (PyQt5)
- Login window with authentication
- Main dashboard with file upload
- Matplotlib charts for data visualization
- History table with report download

## 📋 Prerequisites

- Python 3.8+
- Node.js 14+
- npm or yarn

## 🛠️ Installation & Setup

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Apply database migrations
python manage.py migrate

# Create superuser (optional, for admin access)
python manage.py createsuperuser

# Start Django server
python manage.py runserver
```

The backend will be available at `http://localhost:8000`

### 2. Web Frontend Setup

```bash
# Navigate to web frontend directory
cd chemical_web

# Install dependencies
npm install

# Start React development server
npm start
```

The web application will be available at `http://localhost:3000`

### 3. Desktop Application Setup

```bash
# Navigate to desktop directory
cd chemical_desktop

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run desktop application
python main.py
```

## 🔐 Default Credentials

- **Username**: `admin`
- **Password**: `admin123`

## 📊 Sample Data

A sample CSV file (`sample_equipment_data.csv`) is provided with the following structure:

```csv
Equipment Name,Type,Flowrate,Pressure,Temperature
Pump-001,Pump,150.5,5.2,25.5
Valve-001,Valve,75.2,2.1,24.8
Compressor-001,Compressor,300.0,8.5,35.6
...
Heat Exchanger 1,Heat Exchanger,120.6,1.8,220.4
```

## Testing the Application

### 1. Start the Backend
```bash
cd backend
python manage.py runserver
```

### 2. Start the Web Frontend
```bash
cd chemical_web
npm start
```

### 3. Run the Desktop Application
```bash
cd chemical_desktop
python main.py
```

### 4. Test with Sample Data
1. Use the provided `sample_equipment_data.csv` file
2. Upload it through either the web or desktop interface
3. View the generated statistics and charts
4. Download the PDF report

## Key Features Demonstration

### Data Processing
- Automatic calculation of average values (Flowrate, Pressure, Temperature)
- Equipment type distribution analysis
- Data validation and error handling

### Visualization
- **Web**: Interactive Chart.js bar charts
- **Desktop**: Static Matplotlib charts with color-coded bars

### Report Generation
- PDF reports containing:
  - File information and upload timestamp
  - Summary statistics
  - Equipment type distribution
- Downloadable from both interfaces

### History Management
- Automatic cleanup (keeps only last 5 uploads)
- Timestamp tracking
- Quick access to previous analyses

## Technology Stack

### Backend
- **Django 4.2.7** - Web framework
- **Django REST Framework 3.14.0** - API framework
- **Pandas 2.1.3** - Data processing
- **ReportLab 4.0.4** - PDF generation
- **SQLite** - Database

### Web Frontend
- **React.js** - UI framework
- **Chart.js** - Data visualization
- **Axios** - HTTP client
- **CSS3** - Styling

### Desktop Frontend
- **PyQt5** - GUI framework
- **Matplotlib** - Data visualization
- **Requests** - HTTP client
- **Threading** - Async operations

## Error Handling

- Invalid CSV format detection
- Missing column validation
- Network error handling
- Authentication failure handling
- File upload size limits

## Security Considerations

- Basic authentication for API access
- CORS configuration for web frontend
- Input validation and sanitization
- File type restrictions (CSV only)

## Performance Features

- Multi-threaded desktop application
- Efficient data processing with Pandas
- Database query optimization
- Automatic history cleanup

## Future Enhancements

- User registration system
- More advanced visualizations
- Real-time data streaming
- Export to multiple formats (Excel, JSON)
- Equipment performance predictions

## Troubleshooting

### Common Issues

1. **Connection Refused Error**
   - Ensure Django server is running on `localhost:8000`
   - Check firewall settings

2. **Authentication Failed**
   - Verify username/password (admin/admin123)
   - Check if user exists in Django admin

3. **CSV Upload Error**
   - Ensure CSV has required columns
   - Check file format and encoding

4. **React Build Issues**
   - Clear node_modules and reinstall: `rm -rf node_modules && npm install`
   - Check Node.js version compatibility

5. **PyQt5 Installation Issues**
   - Install PyQt5 separately: `pip install PyQt5`
   - Check Python version compatibility

### Port Configuration
- Django API: `8000`
- React App: `3000`
- Both can be changed in respective configuration files

## License

This project is created for educational and demonstration purposes.

## Contact

For questions or issues, please refer to the project documentation or create an issue in the repository.
