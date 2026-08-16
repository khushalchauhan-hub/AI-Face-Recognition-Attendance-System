import face_recognition_models
import face_recognition
import cv2
import numpy as np
import pickle
import os
from pathlib import Path
from datetime import datetime
import json

class FaceRecognitionSystem:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_ids = []
        self.load_encodings()
        
    def load_encodings(self):
        """Load face encodings from database or file"""
        try:
            encoding_file = Path(__file__).resolve().parent / 'face_encodings.pkl'
            if encoding_file.exists():
                with open(encoding_file, 'rb') as f:
                    data = pickle.load(f)
                    self.known_face_encodings = data['encodings']
                    self.known_face_ids = data['ids']
                print(f"Loaded {len(self.known_face_ids)} face encodings")
        except:
            self.known_face_encodings = []
            self.known_face_ids = []
    
    def save_encodings(self):
        """Save face encodings to file"""
        data = {
            'encodings': self.known_face_encodings,
            'ids': self.known_face_ids
        }
        encoding_file = Path(__file__).resolve().parent / 'face_encodings.pkl'
        with open(encoding_file, 'wb') as f:
            pickle.dump(data, f)
    
    def add_student(self, student_id, image_paths):
        """Add student face to recognition system"""
        for image_path in image_paths:
            try:
                # Load image
                image = face_recognition.load_image_file(image_path)
                
                # Get face encodings
                face_encodings = face_recognition.face_encodings(image)
                
                if len(face_encodings) > 0:
                    # Add encoding for each face found (usually 1)
                    for encoding in face_encodings:
                        self.known_face_encodings.append(encoding)
                        self.known_face_ids.append(student_id)
                    
                    print(f"Added face encoding for {student_id}")
                else:
                    print(f"No face found in {image_path}")
                    
            except Exception as e:
                print(f"Error processing {image_path}: {str(e)}")
        
        # Save updated encodings
        self.save_encodings()
        return True
    
    def get_student_encoding(self, student_id):
        """Get encoding for a specific student"""
        for i, sid in enumerate(self.known_face_ids):
            if sid == student_id:
                return self.known_face_encodings[i]
        return None
    
    def recognize_face(self, image_path, tolerance=0.6):
        """Recognize face from image"""
        try:
            # Load image
            image = face_recognition.load_image_file(image_path)
            
            # Find face locations and encodings
            face_locations = face_recognition.face_locations(image)
            face_encodings = face_recognition.face_encodings(image, face_locations)
            
            if not face_encodings:
                return {
                    'success': False,
                    'error': 'No face detected'
                }
            
            # Compare with known faces
            face_encoding = face_encodings[0]
            
            # Calculate distances to all known faces
            distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
            
            # Find best match
            best_match_index = np.argmin(distances)
            best_distance = distances[best_match_index]
            
            if best_distance < tolerance:
                # Face recognized
                student_id = self.known_face_ids[best_match_index]
                confidence = (1 - best_distance) * 100
                
                return {
                    'success': True,
                    'student_id': student_id,
                    'confidence': round(confidence, 2),
                    'face_location': face_locations[0]
                }
            else:
                # No match found
                suggestions = []
                if len(distances) > 0:
                    # Get top 3 closest matches
                    closest_indices = np.argsort(distances)[:3]
                    suggestions = [
                        {
                            'student_id': self.known_face_ids[i],
                            'confidence': round((1 - distances[i]) * 100, 2)
                        }
                        for i in closest_indices
                    ]
                
                return {
                    'success': False,
                    'error': 'Face not recognized',
                    'suggestions': suggestions
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def recognize_from_camera(self):
        """Real-time face recognition from camera"""
        video_capture = cv2.VideoCapture(0)
        
        process_this_frame = True
        
        while True:
            ret, frame = video_capture.read()
            
            if process_this_frame:
                # Resize frame for faster processing
                small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                rgb_small_frame = small_frame[:, :, ::-1]
                
                # Find faces
                face_locations = face_recognition.face_locations(rgb_small_frame)
                face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
                
                recognized_faces = []
                
                for face_encoding in face_encodings:
                    distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                    
                    if len(distances) > 0:
                        best_match_index = np.argmin(distances)
                        best_distance = distances[best_match_index]
                        
                        if best_distance < 0.6:
                            student_id = self.known_face_ids[best_match_index]
                            confidence = (1 - best_distance) * 100
                            recognized_faces.append({
                                'student_id': student_id,
                                'confidence': confidence
                            })
            
            process_this_frame = not process_this_frame
            
            # Display results
            for face in recognized_faces:
                print(f"Recognized: {face['student_id']} ({face['confidence']:.2f}%)")
            
            # Display video
            cv2.imshow('Face Recognition', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        video_capture.release()
        cv2.destroyAllWindows()