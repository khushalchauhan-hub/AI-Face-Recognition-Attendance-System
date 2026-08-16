\# AI Face Recognition Attendance System



An AI-powered student attendance management system that uses \*\*facial recognition\*\* to identify registered students and automate attendance marking. The system combines a Python Flask backend with a web-based frontend and uses the `face\_recognition` library, dlib, and OpenCV for face detection and recognition.



\## 🚀 Features



\- Student registration

\- Face image capture and registration

\- Face encoding generation

\- Real-time face recognition

\- Automated attendance marking

\- Student attendance management

\- QR code support

\- Attendance analytics

\- REST API based backend

\- Web-based user interface

\- CORS-enabled Flask backend



\## 🛠️ Technology Stack



\### Backend

\- Python 3.11

\- Flask

\- Flask-CORS

\- face-recognition

\- dlib

\- OpenCV

\- NumPy

\- Pandas

\- Pillow

\- Python-dotenv

\- Requests

\- Twilio



\### Frontend

\- HTML5

\- CSS3

\- JavaScript



\### Database

\- SQL database

\- SQLite/MySQL-compatible database structure



\### Tools

\- Git

\- GitHub

\- VS Code

\- Python Virtual Environment



\## 📁 Project Structure



```text

AI-Face-Recognition-Attendance-System/

│

├── backend/

│   ├── app.py

│   ├── camera\_attendance.py

│   ├── capture\_faces.py

│   ├── database.py

│   ├── face\_recognition\_system.py

│   ├── register\_faces.py

│   ├── requirements.txt

│   │

│   ├── database/

│   │   └── schema.sql

│   │

│   └── qrcodes/

│

├── frontend/

│   ├── index.html

│   ├── analytics.html

│   ├── qr-scanner.html

│   ├── script.js

│   └── css/

│       └── style.css

│

├── .gitignore

├── SETUP.md

└── run\_windows.bat

