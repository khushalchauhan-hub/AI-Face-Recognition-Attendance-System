CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    full_name TEXT,
    email TEXT,
    phone TEXT,
    department TEXT,
    batch TEXT,
    face_encoding TEXT,
    face_images_count INTEGER
);

CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    date TEXT,
    check_in_time TEXT,
    check_out_time TEXT,
    status TEXT,
    attendance_method TEXT,
    location TEXT,
    confidence_score REAL,
    course_code TEXT
);