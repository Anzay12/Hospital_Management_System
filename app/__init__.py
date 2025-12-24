from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hospital_management.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'  # type: ignore
    login_manager.login_message = 'Please log in to access this page.'  # type: ignore
    
    with app.app_context():
        # Import models
        from app.models import User, Doctor, Patient, Appointment, Treatment, Department, Availability
        
        # Create tables
        db.create_all()
        
        # Create default admin user
        admin_user = User.query.filter_by(email='admin@hospital.com').first()
        if not admin_user:
            from werkzeug.security import generate_password_hash
            admin_user = User()
            admin_user.email = 'admin@hospital.com'
            admin_user.password_hash = generate_password_hash('admin123')
            admin_user.role = 'admin'
            admin_user.name = 'Hospital Administrator'
            db.session.add(admin_user)
            db.session.commit()
        
        # Create default departments
        departments_data = [
            {'name': 'Cardiology', 'description': 'Heart and cardiovascular diseases'},
            {'name': 'Neurology', 'description': 'Nervous system and brain disorders'},
            {'name': 'Orthopedics', 'description': 'Bones and joints treatment'},
            {'name': 'Pediatrics', 'description': 'Children medical care'},
            {'name': 'Dermatology', 'description': 'Skin disorders and treatment'},
            {'name': 'General Medicine', 'description': 'General medical care'},
        ]
        
        for dept_data in departments_data:
            dept = Department.query.filter_by(name=dept_data['name']).first()
            if not dept:
                dept = Department(name=dept_data['name'], description=dept_data['description'])
                db.session.add(dept)
        
        db.session.commit()
    
    # Register blueprints
    from app.routes import auth_bp, admin_bp, doctor_bp, patient_bp, main_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(main_bp)
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return User.query.get(int(user_id))
    
    return app
