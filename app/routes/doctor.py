from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Doctor, Appointment, Patient, User, Treatment, Availability
from app.forms import AvailabilityForm, TreatmentForm
from app.forms import ChangePasswordForm
from datetime import datetime, timedelta

doctor_bp = Blueprint('doctor', __name__, url_prefix='/doctor')

@doctor_bp.before_request
def check_doctor():
    if not current_user.is_authenticated or current_user.role != 'doctor':
        flash('You do not have access to this page.', 'danger')
        return redirect(url_for('main.index'))

@doctor_bp.route('/dashboard')
@login_required
def dashboard():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    
    today = datetime.utcnow().date()
    week_end = today + timedelta(days=7)
    
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date >= today,
        Appointment.appointment_date <= week_end,
        Appointment.status == 'Booked'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()
    
    total_patients = db.session.query(Patient).join(Appointment).filter(
        Appointment.doctor_id == doctor.id
    ).distinct().count()
    
    return render_template('doctor/dashboard.html',
                         doctor=doctor,
                         appointments=upcoming_appointments,
                         total_patients=total_patients)

@doctor_bp.route('/appointments')
@login_required
def view_appointments():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', 'all')
    
    query = Appointment.query.filter_by(doctor_id=doctor.id)
    if status != 'all':
        query = query.filter_by(status=status)
    
    appointments = query.order_by(Appointment.appointment_date.desc()).paginate(page=page, per_page=10)
    return render_template('doctor/appointments.html', appointments=appointments, status=status)

@doctor_bp.route('/patients')
@login_required
def view_patients():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    
    # Get unique patients for this doctor
    patients = db.session.query(Patient).join(Appointment).filter(
        Appointment.doctor_id == doctor.id
    ).distinct().all()
    
    return render_template('doctor/patients.html', patients=patients)

@doctor_bp.route('/patients/<int:patient_id>/history')
@login_required
def patient_history(patient_id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    patient = Patient.query.get_or_404(patient_id)
    
    # Verify patient has appointments with this doctor
    has_appointment = Appointment.query.filter_by(
        doctor_id=doctor.id,
        patient_id=patient_id
    ).first()
    
    if not has_appointment:
        flash('Patient not found.', 'danger')
        return redirect(url_for('doctor.view_patients'))
    
    # Get all appointments and treatments
    appointments = Appointment.query.filter_by(
        patient_id=patient_id,
        doctor_id=doctor.id
    ).order_by(Appointment.appointment_date.desc()).all()
    
    return render_template('doctor/patient_history.html', patient=patient, appointments=appointments)

@doctor_bp.route('/appointments/<int:appointment_id>/complete', methods=['GET', 'POST'])
@login_required
def complete_appointment(appointment_id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if appointment.doctor_id != doctor.id:
        flash('You do not have access to this appointment.', 'danger')
        return redirect(url_for('doctor.view_appointments'))
    
    form = TreatmentForm()
    if form.validate_on_submit():
        # Create treatment record
        treatment = Treatment(
            appointment_id=appointment.id,
            patient_id=appointment.patient_id,
            doctor_id=doctor.id,
            diagnosis=form.diagnosis.data,
            prescription=form.prescription.data,
            notes=form.notes.data
        )
        db.session.add(treatment)
        
        # Update appointment status
        appointment.status = 'Completed'
        db.session.commit()
        
        flash('Appointment marked as completed.', 'success')
        return redirect(url_for('doctor.view_appointments'))
    
    return render_template('doctor/complete_appointment.html', form=form, appointment=appointment)

@doctor_bp.route('/appointments/<int:appointment_id>/cancel', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if appointment.doctor_id != doctor.id:
        flash('You do not have access to this appointment.', 'danger')
        return redirect(url_for('doctor.view_appointments'))
    
    appointment.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled.', 'success')
    return redirect(url_for('doctor.view_appointments'))

@doctor_bp.route('/availability')
@login_required
def manage_availability():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    page = request.args.get('page', 1, type=int)
    
    availabilities = Availability.query.filter_by(doctor_id=doctor.id).order_by(
        Availability.available_date.desc()
    ).paginate(page=page, per_page=10)
    
    return render_template('doctor/availability.html', availabilities=availabilities)


@doctor_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash('Current password is incorrect.', 'danger')
            return redirect(url_for('doctor.change_password'))
        current_user.set_password(form.new_password.data)
        db.session.commit()
        flash('Password changed successfully.', 'success')
        return redirect(url_for('doctor.dashboard'))
    return render_template('doctor/change_password.html', form=form)

@doctor_bp.route('/availability/add', methods=['GET', 'POST'])
@login_required
def add_availability():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    form = AvailabilityForm()
    
    if form.validate_on_submit():
        # Check if already exists
        existing = Availability.query.filter_by(
            doctor_id=doctor.id,
            available_date=form.available_date.data
        ).first()
        
        if existing:
            flash('Availability already exists for this date.', 'warning')
        else:
            # Format time safely
            start_time = form.start_time.data
            end_time = form.end_time.data
            
            if hasattr(start_time, 'strftime'):
                start_time_str = start_time.strftime('%H:%M')  # type: ignore
            else:
                start_time_str = str(start_time)
            
            if hasattr(end_time, 'strftime'):
                end_time_str = end_time.strftime('%H:%M')  # type: ignore
            else:
                end_time_str = str(end_time)
            
            availability = Availability(
                doctor_id=doctor.id,
                available_date=form.available_date.data,
                start_time=start_time_str,
                end_time=end_time_str
            )
            db.session.add(availability)
            db.session.commit()
            flash('Availability added successfully.', 'success')
        
        return redirect(url_for('doctor.manage_availability'))
    
    return render_template('doctor/add_availability.html', form=form)
