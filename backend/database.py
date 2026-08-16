import sqlite3
import json
from datetime import datetime, timedelta
import csv
import os

class DatabaseManager:
    def __init__(self, db_path='database/attendance.db'):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.connect()
    
    def connect(self):
       """Establish database connection"""
       self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
       self.conn.row_factory = sqlite3.Row
       self.cursor = self.conn.cursor()
    
    def initialize_database(self):
        """Initialize database with schema"""
        schema_file = 'database/schema.sql'
        if os.path.exists(schema_file):
            with open(schema_file, 'r') as f:
                schema = f.read()
            self.cursor.executescript(schema)
            self.conn.commit()
    
    # ============ STUDENT OPERATIONS ============
    def add_student(self, student_data):
        """Add new student to database"""
        query = """
        INSERT INTO students (student_id, full_name, email, phone, department, batch, face_encoding, face_images_count)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        self.cursor.execute(query, (
            student_data['student_id'],
            student_data['full_name'],
            student_data['email'],
            student_data['phone'],
            student_data.get('department'),
            student_data.get('batch'),
            student_data.get('face_encoding'),
            student_data.get('face_images_count', 0)
        ))
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_student(self, student_id):
        """Get student by ID"""
        query = "SELECT * FROM students WHERE student_id = ?"
        self.cursor.execute(query, (student_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def get_all_students(self):
        """Get all students"""
        query = "SELECT * FROM students ORDER BY full_name"
        self.cursor.execute(query)
        return [dict(row) for row in self.cursor.fetchall()]
    
    # ============ ATTENDANCE OPERATIONS ============
    def mark_attendance(self, attendance_data):
        """Mark attendance"""
        # Check if attendance already exists for today
        query = """
        SELECT id FROM attendance 
        WHERE student_id = ? AND date = ? AND course_code = ?
        """
        
        self.cursor.execute(query, (
            attendance_data['student_id'],
            attendance_data['date'],
            attendance_data.get('course_code')
        ))
        
        existing = self.cursor.fetchone()
        
        if existing:
            # Update existing record
            query = """
            UPDATE attendance 
            SET check_out_time = ?, status = ?
            WHERE id = ?
            """
            self.cursor.execute(query, (
                attendance_data.get('check_out_time'),
                attendance_data.get('status'),
                existing['id']
            ))
        else:
            # Insert new record
            query = """
            INSERT INTO attendance 
            (student_id, date, check_in_time, check_out_time, status, attendance_method, location, confidence_score, course_code)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            self.cursor.execute(query, (
                attendance_data['student_id'],
                attendance_data['date'],
                attendance_data.get('check_in_time'),
                attendance_data.get('check_out_time'),
                attendance_data.get('status', 'Present'),
                attendance_data.get('attendance_method'),
                attendance_data.get('location'),
                attendance_data.get('confidence_score'),
                attendance_data.get('course_code')
            ))
        
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_attendance(self, student_id, date):
        """Get attendance for student on specific date"""
        query = """
        SELECT * FROM attendance 
        WHERE student_id = ? AND date = ?
        ORDER BY check_in_time DESC
        LIMIT 1
        """
        self.cursor.execute(query, (student_id, date))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def update_checkout(self, student_id, date):
        """Update checkout time"""
        query = """
        UPDATE attendance 
        SET check_out_time = ?
        WHERE student_id = ? AND date = ? AND check_out_time IS NULL
        """
        
        current_time = datetime.now().strftime('%H:%M:%S')
        self.cursor.execute(query, (current_time, student_id, date))
        self.conn.commit()
    
    # ============ REPORT OPERATIONS ============
    def get_daily_report(self, date, department=None):
        """Get daily attendance report"""
        if department:
            query = """
            SELECT s.student_id, s.full_name, s.department, s.batch,
                   a.check_in_time, a.check_out_time, a.status, a.attendance_method,
                   a.location, a.confidence_score
            FROM students s
            LEFT JOIN attendance a ON s.student_id = a.student_id AND a.date = ?
            WHERE s.department = ?
            ORDER BY s.full_name
            """
            self.cursor.execute(query, (date, department))
        else:
            query = """
            SELECT s.student_id, s.full_name, s.department, s.batch,
                   a.check_in_time, a.check_out_time, a.status, a.attendance_method,
                   a.location, a.confidence_score
            FROM students s
            LEFT JOIN attendance a ON s.student_id = a.student_id AND a.date = ?
            ORDER BY s.department, s.full_name
            """
            self.cursor.execute(query, (date,))
        
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_student_attendance(self, student_id, start_date=None, end_date=None):
        """Get attendance history for student"""
        query = """
        SELECT * FROM attendance 
        WHERE student_id = ?
        """
        
        params = [student_id]
        
        if start_date and end_date:
            query += " AND date BETWEEN ? AND ?"
            params.extend([start_date, end_date])
        elif start_date:
            query += " AND date >= ?"
            params.append(start_date)
        elif end_date:
            query += " AND date <= ?"
            params.append(end_date)
        
        query += " ORDER BY date DESC"
        
        self.cursor.execute(query, params)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_monthly_attendance(self, month):
        """Get monthly attendance statistics"""
        query = """
        SELECT 
            date,
            COUNT(*) as total,
            SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) as present,
            SUM(CASE WHEN status = 'Absent' THEN 1 ELSE 0 END) as absent
        FROM attendance
        WHERE strftime('%Y-%m', date) = ?
        GROUP BY date
        ORDER BY date
        """
        
        self.cursor.execute(query, (month,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_department_stats(self):
        """Get department-wise attendance statistics"""
        query = """
        SELECT 
            s.department,
            COUNT(DISTINCT s.student_id) as total_students,
            COUNT(a.id) as total_attendance,
            ROUND(AVG(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) * 100, 2) as attendance_rate
        FROM students s
        LEFT JOIN attendance a ON s.student_id = a.student_id 
            AND a.date = DATE('now', 'localtime')
        GROUP BY s.department
        ORDER BY attendance_rate DESC
        """
        
        self.cursor.execute(query)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_recent_activity(self, limit=10):
        """Get recent attendance activity"""
        query = """
        SELECT a.*, s.full_name, s.department
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        ORDER BY a.check_in_time DESC
        LIMIT ?
        """
        
        self.cursor.execute(query, (limit,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    # ============ UTILITY METHODS ============
    def backup_database(self, backup_path):
        """Create database backup"""
        backup_conn = sqlite3.connect(backup_path)
        self.conn.backup(backup_conn)
        backup_conn.close()
    
    def export_to_csv(self, table_name, csv_path):
        """Export table to CSV"""
        query = f"SELECT * FROM {table_name}"
        self.cursor.execute(query)
        
        with open(csv_path, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow([description[0] for description in self.cursor.description])
            writer.writerows(self.cursor.fetchall())
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()