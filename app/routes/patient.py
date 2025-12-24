from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Patient, Doctor, Appointment, Department, User, Treatment, Availability
from app.forms import UpdatePatientForm, BookAppointmentForm
from datetime import datetime, timedelta

patient_bp = Blueprint('patient', __name__, url_prefix='/patient')

@patient_bp.before_request
def check_patient():
    if not current_user.is_authenticated or current_user.role != 'patient':
        flash('You do not have access to this page.', 'danger')
        return redirect(url_for('main.index'))

@patient_bp.route('/dashboard')
@login_required
def dashboard():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    
    today = datetime.utcnow().date()
    week_end = today + timedelta(days=7)
    
    upcoming_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.appointment_date >= today,
        Appointment.status == 'Booked'
    ).order_by(Appointment.appointment_date).all()
    
    departments = Department.query.all()
    
    return render_template('patient/dashboard.html',
                         patient=patient,
                         appointments=upcoming_appointments,
                         departments=departments)

@patient_bp.route('/appointments')
@login_required
def view_appointments():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    page = request.args.get('page', 1, type=int)
    
    appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(
        Appointment.appointment_date.desc()
    ).paginate(page=page, per_page=10)
    
    return render_template('patient/appointments.html', appointments=appointments)

@patient_bp.route('/appointments/book', methods=['GET', 'POST'])
@login_required
def book_appointment():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    form = BookAppointmentForm()
    form.doctor_id.choices = [(d.id, f"{d.user.name} - {d.department.name}") for d in Doctor.query.all()]
    
    if form.validate_on_submit():
        # Check if doctor has availability on that date
        availability = Availability.query.filter_by(
            doctor_id=form.doctor_id.data,
            available_date=form.appointment_date.data,
            is_available=True
        ).first()
        
        if not availability:
            flash('Doctor is not available on the selected date.', 'danger')
            return redirect(url_for('patient.book_appointment'))
        
        # Parse appointment time
        appt_time_str = form.appointment_time.data.strftime('%H:%M')  # type: ignore
        appt_time_obj = datetime.strptime(appt_time_str, '%H:%M').time()
        
        # Guard against None date (form validation should prevent this, but type checker requires it)
        if form.appointment_date.data is None:
            flash('Invalid appointment date selected.', 'danger')
            return redirect(url_for('patient.book_appointment'))
        
        # Check for 30-minute time slot conflict with existing booked appointments
        existing_appointments = Appointment.query.filter_by(
            doctor_id=form.doctor_id.data,
            appointment_date=form.appointment_date.data,
            status='Booked'
        ).all()
        
        appointment_start = datetime.combine(form.appointment_date.data, appt_time_obj)
        appointment_end = appointment_start + timedelta(minutes=30)
        
        for existing in existing_appointments:
            existing_time_obj = datetime.strptime(existing.appointment_time, '%H:%M').time()
            existing_start = datetime.combine(form.appointment_date.data, existing_time_obj)
            existing_end = existing_start + timedelta(minutes=30)
            
            # Check for overlap: if new appointment overlaps with existing one
            if appointment_start < existing_end and appointment_end > existing_start:
                flash('Doctor is not available at this time. Please choose a different time slot.', 'danger')
                return redirect(url_for('patient.book_appointment'))
        
        # Check if patient already has appointment at that time
        patient_existing = Appointment.query.filter_by(
            patient_id=patient.id,
            appointment_date=form.appointment_date.data,
            appointment_time=appt_time_str,
            status='Booked'
        ).first()
        
        if patient_existing:
            flash('You already have an appointment at this time.', 'danger')
            return redirect(url_for('patient.book_appointment'))
        
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=form.doctor_id.data,
            appointment_date=form.appointment_date.data,
            appointment_time=appt_time_str,
            reason=form.reason.data,
            status='Booked'
        )
        db.session.add(appointment)
        db.session.commit()
        flash('Appointment booked successfully.', 'success')
        return redirect(url_for('patient.view_appointments'))
    
    return render_template('patient/book_appointment.html', form=form)

@patient_bp.route('/appointments/<int:appointment_id>/cancel', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if appointment.patient_id != patient.id:
        flash('You do not have access to this appointment.', 'danger')
        return redirect(url_for('patient.view_appointments'))
    
    if appointment.status == 'Completed':
        flash('Cannot cancel a completed appointment.', 'danger')
        return redirect(url_for('patient.view_appointments'))
    
    appointment.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled.', 'success')
    return redirect(url_for('patient.view_appointments'))

@patient_bp.route('/doctors')
@login_required
def search_doctors():
    specialization = request.args.get('specialization')
    department = None
    doctors = []
    
    if specialization and specialization != '':
        # Only show doctors when a specialization is selected
        department = Department.query.filter_by(name=specialization).first()
        if department:
            doctors = Doctor.query.filter_by(department_id=department.id).all()
    
    departments = Department.query.all()
    return render_template('patient/search_doctors.html', doctors=doctors, departments=departments, selected=specialization)

@patient_bp.route('/doctors/<int:doctor_id>')
@login_required
def view_doctor_profile(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    
    today = datetime.utcnow().date()
    week_end = today + timedelta(days=7)
    
    availabilities = Availability.query.filter(
        Availability.doctor_id == doctor.id,
        Availability.available_date >= today,
        Availability.available_date <= week_end,
        Availability.is_available == True
    ).order_by(Availability.available_date).all()
    
    return render_template('patient/doctor_profile.html', doctor=doctor, availabilities=availabilities)

@patient_bp.route('/treatment-history')
@login_required
def treatment_history():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    
    completed_appointments = Appointment.query.filter_by(
        patient_id=patient.id,
        status='Completed'
    ).order_by(Appointment.appointment_date.desc()).all()
    
    return render_template('patient/treatment_history.html', appointments=completed_appointments)

@patient_bp.route('/profile')
@login_required
def view_profile():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    return render_template('patient/profile.html', patient=patient)

@patient_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    form = UpdatePatientForm()
    
    if form.validate_on_submit():
        patient.user.name = form.name.data
        patient.user.phone = form.phone.data
        patient.date_of_birth = form.date_of_birth.data
        patient.gender = form.gender.data
        patient.address = form.address.data
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('patient.view_profile'))
    
    elif request.method == 'GET':
        form.name.data = patient.user.name
        form.phone.data = patient.user.phone
        form.date_of_birth.data = patient.date_of_birth
        form.gender.data = patient.gender
        form.address.data = patient.address
    
    return render_template('patient/edit_profile.html', form=form)
