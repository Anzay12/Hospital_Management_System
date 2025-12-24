from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import User, Doctor, Patient, Appointment, Department, Treatment, Availability
from app.forms import AddDoctorForm, UpdateDoctorForm, UpdatePatientForm, SearchForm
from app.forms import ResetPasswordForm
import secrets
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.before_request
def check_admin():
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('You do not have access to this page.', 'danger')
        return redirect(url_for('main.index'))

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    total_doctors = Doctor.query.count()
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()
    
    upcoming_appointments = Appointment.query.filter(
        Appointment.appointment_date >= datetime.utcnow().date(),
        Appointment.status == 'Booked'
    ).count()
    
    return render_template('admin/dashboard.html',
                         total_doctors=total_doctors,
                         total_patients=total_patients,
                         total_appointments=total_appointments,
                         upcoming_appointments=upcoming_appointments)

@admin_bp.route('/doctors')
@login_required
def manage_doctors():
    page = request.args.get('page', 1, type=int)
    doctors = Doctor.query.paginate(page=page, per_page=10)
    return render_template('admin/doctors.html', doctors=doctors)


@admin_bp.route('/doctors/<int:doctor_id>/reset-password', methods=['GET', 'POST'])
@login_required
def reset_doctor_password(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    form = ResetPasswordForm()
    if form.validate_on_submit():
        # If admin provided a password use it, otherwise generate a secure random one
        if form.new_password.data:
            new_pw = form.new_password.data
        else:
            new_pw = secrets.token_urlsafe(10)
        doctor.user.set_password(new_pw)
        db.session.commit()
        flash(f"Password reset for {doctor.user.name}. New password: {new_pw}", 'success')
        return redirect(url_for('admin.manage_doctors'))
    return render_template('admin/reset_password.html', form=form, doctor=doctor)

@admin_bp.route('/doctors/add', methods=['GET', 'POST'])
@login_required
def add_doctor():
    form = AddDoctorForm()
    form.department_id.choices = [(d.id, d.name) for d in Department.query.all()]
    
    if form.validate_on_submit():
        # Check if email exists
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            flash('Email already in use.', 'danger')
            return redirect(url_for('admin.add_doctor'))
        
        # Create user
        user = User()
        user.email = form.email.data
        user.name = form.name.data
        user.phone = form.phone.data
        user.role = 'doctor'
        # Use provided password if set, otherwise use temporary password
        if hasattr(form, 'password') and form.password.data:
            user.set_password(form.password.data)
            temp_msg = ''
        else:
            user.set_password('temppassword123')  # Temporary password
            temp_msg = ' Temporary password: temppassword123'
        db.session.add(user)
        db.session.flush()
        
        # Create doctor
        doctor = Doctor(
            user_id=user.id,
            department_id=form.department_id.data,
            license_number=form.license_number.data,
            experience_years=form.experience_years.data or 0,
            bio=form.bio.data
        )
        db.session.add(doctor)
        db.session.commit()
        
        flash(f'Doctor {form.name.data} added successfully.' + temp_msg, 'success')
        return redirect(url_for('admin.manage_doctors'))
    
    return render_template('admin/add_doctor.html', form=form)

@admin_bp.route('/doctors/<int:doctor_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    form = UpdateDoctorForm()
    form.department_id.choices = [(d.id, d.name) for d in Department.query.all()]
    
    if form.validate_on_submit():
        doctor.user.name = form.name.data
        doctor.user.phone = form.phone.data
        doctor.department_id = form.department_id.data
        doctor.experience_years = form.experience_years.data or 0
        doctor.bio = form.bio.data
        # If admin provided a new password, update it
        if hasattr(form, 'password') and form.password.data:
            doctor.user.set_password(form.password.data)
        db.session.commit()
        flash('Doctor updated successfully.', 'success')
        return redirect(url_for('admin.manage_doctors'))
    
    elif request.method == 'GET':
        form.name.data = doctor.user.name
        form.phone.data = doctor.user.phone
        form.department_id.data = doctor.department_id
        form.experience_years.data = doctor.experience_years
        form.bio.data = doctor.bio
    
    return render_template('admin/edit_doctor.html', form=form, doctor=doctor)

@admin_bp.route('/doctors/<int:doctor_id>/delete', methods=['POST'])
@login_required
def delete_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    user = doctor.user
    db.session.delete(doctor)
    db.session.delete(user)
    db.session.commit()
    flash('Doctor deleted successfully.', 'success')
    return redirect(url_for('admin.manage_doctors'))

@admin_bp.route('/patients')
@login_required
def manage_patients():
    page = request.args.get('page', 1, type=int)
    patients = Patient.query.paginate(page=page, per_page=10)
    return render_template('admin/patients.html', patients=patients)

@admin_bp.route('/patients/<int:patient_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    form = UpdatePatientForm()
    
    if form.validate_on_submit():
        patient.user.name = form.name.data
        patient.user.phone = form.phone.data
        patient.date_of_birth = form.date_of_birth.data
        patient.gender = form.gender.data
        patient.address = form.address.data
        db.session.commit()
        flash('Patient updated successfully.', 'success')
        return redirect(url_for('admin.manage_patients'))
    
    elif request.method == 'GET':
        form.name.data = patient.user.name
        form.phone.data = patient.user.phone
        form.date_of_birth.data = patient.date_of_birth
        form.gender.data = patient.gender
        form.address.data = patient.address
    
    return render_template('admin/edit_patient.html', form=form, patient=patient)

@admin_bp.route('/patients/<int:patient_id>/delete', methods=['POST'])
@login_required
def delete_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    user = patient.user
    db.session.delete(patient)
    db.session.delete(user)
    db.session.commit()
    flash('Patient deleted successfully.', 'success')
    return redirect(url_for('admin.manage_patients'))

@admin_bp.route('/appointments')
@login_required
def manage_appointments():
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', 'all')
    
    query = Appointment.query
    if status != 'all':
        query = query.filter_by(status=status)
    
    appointments = query.order_by(Appointment.appointment_date.desc()).paginate(page=page, per_page=10)
    return render_template('admin/appointments.html', appointments=appointments, status=status)

@admin_bp.route('/search', methods=['GET', 'POST'])
@login_required
def search():
    form = SearchForm()
    results = None
    search_type = None
    
    if form.validate_on_submit():
        query = form.search_query.data
        search_type = form.search_type.data
        
        if search_type == 'name':
            doctors = Doctor.query.join(User).filter(User.name.ilike(f'%{query}%')).all()
            patients = Patient.query.join(User).filter(User.name.ilike(f'%{query}%')).all()
            results = {'doctors': doctors, 'patients': patients}
        elif search_type == 'email':
            users = User.query.filter(User.email.ilike(f'%{query}%')).all()
            results = {'users': users}
        elif search_type == 'phone':
            users = User.query.filter(User.phone.ilike(f'%{query}%')).all()
            results = {'users': users}
    
    return render_template('admin/search.html', form=form, results=results, search_type=search_type)
