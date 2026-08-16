# AI Attendance - Fixed
1. Open CMD in this project folder.
2. Run `run_windows.bat` OR:
   `cd backend`
   `py -m venv venv`
   `venv\Scripts\activate`
   `pip install -r requirements.txt`
   `python app.py`
3. Open http://localhost:5000
4. Capture faces with `python capture_faces.py`.
5. Ensure images are in `backend/face_dataset/<STUDENT_ID>/`.
6. Generate encodings: `python register_faces.py`
7. Test Face Attendance with a registered face and an unknown face.
Do not open frontend/index.html directly.
Twilio/WhatsApp requires real credentials and is optional.
