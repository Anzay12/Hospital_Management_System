# Routes initialization
from app.routes.auth import auth_bp
from app.routes.main import main_bp
from app.routes.admin import admin_bp
from app.routes.doctor import doctor_bp
from app.routes.patient import patient_bp

__all__ = ['auth_bp', 'main_bp', 'admin_bp', 'doctor_bp', 'patient_bp']
