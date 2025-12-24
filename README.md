# Hospital Management System (HMS)

A comprehensive web application built with Flask, SQLite, and Bootstrap for managing patients, doctors, appointments, and treatments in a hospital environment.

## Features

### Admin (Hospital Staff)
- View total number of doctors, patients, and appointments on dashboard
- Add, update, and delete doctor profiles
- View and manage all appointments
- Search for patients or doctors by name, email, or phone
- Edit doctor and patient information
- Blacklist/delete doctors and patients from the system

### Doctor
- Dashboard displaying upcoming appointments for the week
- View list of patients assigned to the doctor
- Mark appointments as Completed or Cancelled
- Provide availability for the next 7 days
- Update patient treatment history (diagnosis, treatment, prescriptions)
- View patient history for informed consultation

### Patient
- Register and login to the system
- View all available specializations/departments
- View doctors' availability for the coming 7 days and read their profiles
- Book, reschedule, and cancel appointments
- View appointment history with diagnosis and prescriptions
- Edit their profile
- View treatment history

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite (created programmatically)
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **Authentication**: Flask-Login
- **Forms**: Flask-WTF
- **ORM**: SQLAlchemy

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Step 1: Clone/Download the Project
```bash
cd mad1_2
```

### Step 2: Create a Virtual Environment (Recommended)
```bash
python -m venv venv
```

Activate the virtual environment:
- **Windows**: `venv\Scripts\activate`
- **macOS/Linux**: `source venv/bin/activate`

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
python run.py
```

The application will start on `http://localhost:5000`

### Step 5: Access the Application
Open your web browser and navigate to: `http://localhost:5000`

## Default Admin Credentials

The system creates a default admin account automatically:

- **Email**: admin@hospital.com
- **Password**: admin123

## Database

The SQLite database (`hospital_management.db`) is created automatically when you first run the application. It includes:

- **Users**: Admin, Doctor, and Patient accounts
- **Doctors**: Doctor profiles with specialization and availability
- **Patients**: Patient profiles with medical history
- **Appointments**: Scheduled meetings between patients and doctors
- **Treatments**: Medical care records with diagnosis and prescriptions
- **Departments**: Medical specializations
- **Availabilities**: Doctor availability slots

## Usage

### For Admin
1. Login with admin credentials
2. Navigate to Dashboard to view system statistics
3. Use "Doctors" to manage doctor profiles
4. Use "Patients" to manage patient profiles
5. Use "Appointments" to view all appointments
6. Use "Search" to find specific doctors or patients

### For Doctor
1. Register as a new doctor (requires email, phone, department, license)
2. Login with your credentials
3. Set your availability for the next 7 days
4. View upcoming appointments
5. Complete appointments by adding diagnosis and prescriptions
6. View patient medical history

### For Patient
1. Register as a new patient
2. Login with your credentials
3. Search for doctors by specialization
4. View doctor profiles and availability
5. Book appointments
6. Cancel appointments (before completion)
7. View treatment history
8. Update your profile

## Key Functionalities

✅ Role-based access control
✅ Appointment scheduling with conflict prevention
✅ Doctor availability management (7-day system)
✅ Treatment history tracking
✅ Responsive Bootstrap UI
✅ Form validation (frontend & backend)
✅ Search functionality for doctors and patients
✅ Status tracking (Booked → Completed → Cancelled)
✅ Patient-Doctor relationship management
✅ Automatic database creation on startup

## Project Structure

```
mad1_2/
├── app/
│   ├── __init__.py              # App initialization & configuration
│   ├── models.py                # Database models
│   ├── forms.py                 # WTForms forms
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py              # Authentication routes
│   │   ├── main.py              # Home & about pages
│   │   ├── admin.py             # Admin routes
│   │   ├── doctor.py            # Doctor routes
│   │   └── patient.py           # Patient routes
│   ├── templates/
│   │   ├── base.html            # Base template
│   │   ├── index.html           # Home page
│   │   ├── about.html           # About page
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   ├── patient_register.html
│   │   │   └── doctor_register.html
│   │   ├── admin/               # Admin templates
│   │   ├── doctor/              # Doctor templates
│   │   └── patient/             # Patient templates
│   └── static/
│       ├── css/
│       │   └── style.css        # Custom styles
│       └── js/
│           └── script.js        # JavaScript utilities
├── run.py                       # Application entry point
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Features Implemented

### Core Features
- ✅ Admin pre-existing account created programmatically
- ✅ Doctor management (add, update, delete)
- ✅ Patient management (add, update, delete)
- ✅ Appointment booking and management
- ✅ Treatment history with diagnosis & prescriptions
- ✅ Department/Specialization management
- ✅ Doctor availability (7-day system)
- ✅ Search functionality (by name, email, phone, specialization)
- ✅ Status tracking (Booked, Completed, Cancelled)
- ✅ Prevent duplicate appointments at same time for same doctor

### Additional Features
- ✅ Beautiful and responsive Bootstrap UI
- ✅ Frontend form validation (HTML5)
- ✅ Backend validation in controllers
- ✅ Flash messages for user feedback
- ✅ Pagination for large datasets
- ✅ Role-based navigation
- ✅ Patient-Doctor appointment history

## Troubleshooting

### Database Issues
If you encounter database issues, delete `hospital_management.db` and restart the application. A new database will be created automatically.

### Port Already in Use
If port 5000 is already in use, modify the port in `run.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Module Not Found Errors
Ensure you've activated the virtual environment and installed all dependencies:
```bash
pip install -r requirements.txt
```

## Future Enhancements

- Email notifications for appointments
- SMS reminders
- Appointment rescheduling
- Doctor ratings and reviews
- Prescription history PDF export
- Advanced reporting and analytics
- Multi-language support
- Two-factor authentication
- Appointment video consultation integration

## License

This project is created for educational purposes as part of an academic assignment.

## Support

For issues or questions, please refer to the documentation or create an issue in the project repository.

---

**Happy coding! 🏥**
