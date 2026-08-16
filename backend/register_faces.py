from pathlib import Path
import pickle, sys
import cv2
import face_recognition

BASE = Path(__file__).resolve().parent
DATASET = BASE / "face_dataset"
OUTPUT = BASE / "face_encodings.pkl"

def main():
    wanted = sys.argv[1] if len(sys.argv) > 1 else None
    if not DATASET.exists():
        print("Missing:", DATASET); return 1
    encodings, ids = [], []
    for d in sorted(DATASET.iterdir()):
        if not d.is_dir() or (wanted and d.name != wanted): continue
        for p in sorted(d.iterdir()):
            if p.suffix.lower() not in {".jpg",".jpeg",".png",".webp"}: continue
            img=cv2.imread(str(p))
            if img is None: print("Unreadable:",p); continue
            rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
            loc=face_recognition.face_locations(rgb)
            if len(loc)!=1:
                print(f"SKIP {p.name}: expected 1 face, found {len(loc)}"); continue
            enc=face_recognition.face_encodings(rgb,loc)[0]
            encodings.append(enc); ids.append(d.name); print("OK:",d.name,p.name)
    if wanted and not any(x==wanted for x in ids):
        print("No valid images for",wanted); return 1
    with OUTPUT.open("wb") as f: pickle.dump({"encodings":encodings,"ids":ids},f)
    print(f"Saved {len(encodings)} encodings for {len(set(ids))} students.")
    return 0
if __name__=="__main__": raise SystemExit(main())
