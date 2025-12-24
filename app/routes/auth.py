from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, current_user
from werkzeug.security import generate_password_hash
from app import db
from app.models import User, Patient, Doctor, Department
from app.forms import LoginForm, PatientRegistrationForm

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.role == 'doctor':
            return redirect(url_for('doctor.dashboard'))
        else:
            return redirect(url_for('patient.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            if not user.active:
                flash('Your account has been disabled.', 'danger')
                return redirect(url_for('auth.login'))
            
            login_user(user, remember=form.remember_me.data)
            next_page = request.args.get('next')
            if not next_page or url_has_no_scheme(next_page):
                if user.role == 'admin':
                    next_page = url_for('admin.dashboard')
                elif user.role == 'doctor':
                    next_page = url_for('doctor.dashboard')
                else:
                    next_page = url_for('patient.dashboard')
            return redirect(next_page)
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('auth/login.html', form=form)

@auth_bp.route('/patient-register', methods=['GET', 'POST'])
def patient_register():
    if current_user.is_authenticated:
        return redirect(url_for('patient.dashboard'))
    
    form = PatientRegistrationForm()
    if form.validate_on_submit():
        user = User()
        user.email = form.email.data
        user.name = form.name.data
        user.phone = form.phone.data
        user.role = 'patient'
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()
        
        patient = Patient(
            user_id=user.id,
            date_of_birth=form.date_of_birth.data,
            gender=form.gender.data,
            address=form.address.data
        )
        db.session.add(patient)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/patient_register.html', form=form)

# Doctor registration removed — doctors are created by admin only.

@auth_bp.route('/logout')
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))

def url_has_no_scheme(url):
    return not (':' in url and url[0].isalpha())
