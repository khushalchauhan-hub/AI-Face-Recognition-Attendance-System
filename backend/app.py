from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from face_recognition_system import FaceRecognitionSystem
import os
import json
import cv2
import numpy as np
import pandas as pd
from datetime import datetime
from database import DatabaseManager
import qrcode
from io import BytesIO
import base64
students = []




app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# 👇 YAHAN ADD KAR
from twilio.rest import Client

ACCOUNT_SID = "your_sid"
AUTH_TOKEN = "your_token"
FROM_WHATSAPP = "whatsapp:+14155238886"

client = Client(ACCOUNT_SID, AUTH_TOKEN)

@app.route('/api/send-whatsapp', methods=['POST'])
def send_whatsapp():
    data = request.json
    phone = data.get('phone')
    message = data.get('message')

    try:
        msg = client.messages.create(
            body=message,
            from_=FROM_WHATSAPP,
            to=f"whatsapp:{phone}"
        )
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
# Serve frontend
@app.route('/')
def home():
    return app.send_static_file('index.html')
@app.route('/api/analytics/dashboard')
def analytics_dashboard():
    return {
        "total_students": 100,
        "present": 80,
        "absent": 20
    }

# Initialize systems
db = DatabaseManager('database/attendance.db')
face_system = FaceRecognitionSystem()

# Configuration
UPLOAD_FOLDER = 'face_dataset'
CSV_FOLDER = 'csv_files'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CSV_FOLDER, exist_ok=True)

# ============ STUDENT MANAGEMENT ============
@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all students"""
    students = db.get_all_students()
    return jsonify({'success': True, 'students': students})

@app.route('/api/students/register', methods=['POST'])
def register_student():
    try:
        student_id = request.form.get("student_id")

        frs = FaceRecognitionSystem()

        student_folder = os.path.join("face_dataset", student_id)
        os.makedirs(student_folder, exist_ok=True)

        image_paths = []

        for file in request.files.getlist("face_images"):
            file_path = os.path.join(student_folder, file.filename)
            file.save(file_path)
            image_paths.append(file_path)

        frs.add_student(student_id, image_paths)

        return jsonify({"success": True})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})
      
    

# ============ ATTENDANCE MARKING ============
@app.route('/api/attendance/mark/face', methods=['POST'])
def mark_attendance_face():
    """Mark attendance using actual facial recognition."""
    temp_path = None
    try:
        if 'image' not in request.files:
            return jsonify({'success': False, 'error': 'No image provided'}), 400

        image = request.files['image']
        if not image.filename:
            return jsonify({'success': False, 'error': 'Empty image filename'}), 400

        location = request.form.get('location', 'Unknown')
        course_code = request.form.get('course_code')

        temp_path = os.path.join(BASE_DIR, 'temp_face.jpg')
        image.save(temp_path)

        result = face_system.recognize_face(temp_path)

        if not result.get('success'):
            return jsonify({
                'success': False,
                'error': result.get('error', 'Face not recognized'),
                'suggestions': result.get('suggestions', [])
            }), 400

        student_id = result['student_id']
        confidence = result['confidence']
        student = db.get_student(student_id)

        if not student:
            return jsonify({
                'success': False,
                'error': f'Recognized face belongs to unknown student ID: {student_id}'
            }), 400

        today = datetime.now().strftime('%Y-%m-%d')
        existing = db.get_attendance(student_id, today)
        if existing:
            return jsonify({
                'success': True,
                'message': f"Attendance already marked for {student['full_name']}",
                'student': student,
                'confidence': confidence,
                'already_marked': True,
                'timestamp': datetime.now().isoformat()
            })

        attendance_data = {
            'student_id': student_id,
            'date': today,
            'check_in_time': datetime.now().strftime('%H:%M:%S'),
            'status': 'Present',
            'attendance_method': 'face',
            'location': location,
            'confidence_score': confidence
        }
        if course_code:
            attendance_data['course_code'] = course_code

        db.mark_attendance(attendance_data)

        return jsonify({
            'success': True,
            'message': f"Attendance marked for {student['full_name']}",
            'student': student,
            'confidence': confidence,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

@app.route('/api/attendance/mark/qr', methods=['POST'])
def mark_attendance_qr():
    """Mark attendance using QR code"""
    try:
        data = request.json
        student_id = data.get('student_id')
        location = data.get('location', 'Unknown')
        course_code = data.get('course_code')
        
        # Verify student exists
        student = db.get_student(student_id)
        if not student:
            return jsonify({'success': False, 'error': 'Invalid student ID'}), 400
        
        # Check if already marked today
        today = datetime.now().strftime('%Y-%m-%d')
        existing = db.get_attendance(student_id, today)
        
        if existing:
            # Update check-out time
            db.update_checkout(student_id, today)
            status = 'Checked Out'
        else:
            # Mark check-in
            attendance_data = {
                'student_id': student_id,
                'date': today,
                'check_in_time': datetime.now().strftime('%H:%M:%S'),
                'status': 'Present',
                'attendance_method': 'qr',
                'location': location
            }
            
            if course_code:
                attendance_data['course_code'] = course_code
            
            db.mark_attendance(attendance_data)
            status = 'Checked In'
        
        return jsonify({
            'success': True,
            'message': f'{status} successfully',
            'student': student,
            'status': status,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============ REPORTS & ANALYTICS ============
@app.route('/api/reports/daily', methods=['GET'])
def get_daily_report():
    """Generate daily attendance report"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    department = request.args.get('department')
    
    report_data = db.get_daily_report(date, department)
    
    # Save to CSV
    df = pd.DataFrame(report_data)
    csv_path = os.path.join(CSV_FOLDER, f'daily_report_{date}.csv')
    df.to_csv(csv_path, index=False)
    
    # Generate statistics
    stats = {
        'total': len(report_data),
        'present': len([r for r in report_data if r['status'] == 'Present']),
        'absent': len([r for r in report_data if r['status'] == 'Absent']),
        'late': len([r for r in report_data if 'Late' in r.get('status', '')])
    }
    
    return jsonify({
        'success': True,
        'date': date,
        'stats': stats,
        'data': report_data,
        'csv_url': f'/api/download/csv/daily_report_{date}.csv'
    })

@app.route('/api/reports/student/<student_id>', methods=['GET'])
def get_student_report(student_id):
    """Get attendance report for specific student"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))
    
    attendance = db.get_student_attendance(student_id, start_date, end_date)
    student = db.get_student(student_id)
    
    if not student:
        return jsonify({'success': False, 'error': 'Student not found'}), 404
    
    # Calculate statistics
    total_days = len(attendance)
    present_days = len([a for a in attendance if a['status'] == 'Present'])
    attendance_rate = (present_days / total_days * 100) if total_days > 0 else 0
    
    # Save to CSV
    df = pd.DataFrame(attendance)
    csv_path = os.path.join(CSV_FOLDER, f'student_{student_id}_report.csv')
    df.to_csv(csv_path, index=False)
    
    return jsonify({
        'success': True,
        'student': student,
        'attendance': attendance,
        'stats': {
            'total_days': total_days,
            'present_days': present_days,
            'attendance_rate': round(attendance_rate, 2),
            'start_date': start_date,
            'end_date': end_date
        },
        'csv_url': f'/api/download/csv/student_{student_id}_report.csv'
    })

@app.route('/api/analytics/dashboard', methods=['GET'])
def get_dashboard_analytics():
    """Get dashboard analytics data"""
    # Today's attendance
    today = datetime.now().strftime('%Y-%m-%d')
    today_attendance = db.get_daily_report(today)
    
    # Monthly statistics
    month = datetime.now().strftime('%Y-%m')
    monthly_stats = db.get_monthly_attendance(month)
    
    # Department-wise statistics
    dept_stats = db.get_department_stats()
    
    # Recent activity
    recent_activity = db.get_recent_activity(limit=10)
    
    return jsonify({
        'success': True,
        'today_stats': {
            'total': len(today_attendance),
            'present': len([a for a in today_attendance if a['status'] == 'Present']),
            'absent': len([a for a in today_attendance if a['status'] == 'Absent'])
        },
        'monthly_stats': monthly_stats,
        'department_stats': dept_stats,
        'recent_activity': recent_activity
    })

# ============ UTILITY ENDPOINTS ============
@app.route('/api/students/<student_id>/qr', methods=['GET'])
def get_student_qr(student_id):
    """Get student QR code"""
    qr_path = f'qrcodes/{student_id}.png'
    if os.path.exists(qr_path):
        return send_file(qr_path, mimetype='image/png')
    else:
        return jsonify({'success': False, 'error': 'QR code not found'}), 404

@app.route('/api/download/csv/<filename>', methods=['GET'])
def download_csv(filename):
    """Download CSV file"""
    filepath = os.path.join(CSV_FOLDER, filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    else:
        return jsonify({'success': False, 'error': 'File not found'}), 404

@app.route('/api/backup/database', methods=['POST'])
def backup_database():
    """Create database backup"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = f'database/backups/attendance_backup_{timestamp}.db'
    os.makedirs('database/backups', exist_ok=True)
    
    db.backup_database(backup_path)
    
    return jsonify({
        'success': True,
        'message': 'Backup created successfully',
        'backup_path': backup_path
    })

# ============ HELPER FUNCTIONS ============
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'jpg', 'jpeg', 'png'}

def generate_student_qr(student_id):
    """Generate QR code for student"""
    qr_data = {
        'student_id': student_id,
        'system': 'AI Attendance System',
        'timestamp': datetime.now().isoformat()
    }
    
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(json.dumps(qr_data))
    qr.make(fit=True)
    
    qr_img = qr.make_image(fill_color="black", back_color="white")
    
    os.makedirs('qrcodes', exist_ok=True)
    qr_img.save(f'qrcodes/{student_id}.png')

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('qrcodes', exist_ok=True)
    os.makedirs('database/backups', exist_ok=True)
    
    # Initialize database
    db.initialize_database()
    
    # Start the server
    app.run(debug=True, host='0.0.0.0', port=5000)