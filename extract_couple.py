import os
import shutil
import cv2
import urllib.request

# --- Configuration ---
SOURCE_FOLDER = "ready_for_album"
OUTPUT_FOLDER = "couple_pics"
REFERENCE_IMAGE = "reference.jpg"

# Deep Learning Models (Direct from OpenCV's Official AI Zoo)
YUNET_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
SFACE_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx"

YUNET_FILE = "face_detection_yunet.onnx"
SFACE_FILE = "face_recognition_sface.onnx"

def download_model(url, filename):
    if not os.path.exists(filename):
        print(f"⏳ Downloading AI Model: {filename} (this takes a moment but only happens once)...")
        try:
            urllib.request.urlretrieve(url, filename)
        except Exception as e:
            print(f"❌ Failed to download {filename}. Please check your internet connection. Error: {e}")
            exit()

def run_smart_segregation():
    print("🤖 Booting up OpenCV Deep Learning Facial Recognition...")

    # 1. Download models if missing
    download_model(YUNET_URL, YUNET_FILE)
    download_model(SFACE_URL, SFACE_FILE)

    # 2. Check for reference image
    if not os.path.exists(REFERENCE_IMAGE):
        print(f"❌ Missing reference image! Please place a clear picture of the two of you together and name it '{REFERENCE_IMAGE}'.")
        return

    # 3. Initialize AI Models
    # YuNet for Detection (Finds where faces are)
    detector = cv2.FaceDetectorYN.create(YUNET_FILE, "", (300, 300))
    # SFace for Recognition (Learns WHO the faces belong to)
    recognizer = cv2.FaceRecognizerSF.create(SFACE_FILE, "")

    # 4. Learn the faces from reference.jpg
    print(f"\n🧠 Analyzing '{REFERENCE_IMAGE}' to learn your specific faces...")
    ref_img = cv2.imread(REFERENCE_IMAGE)
    if ref_img is None:
        print("❌ Could not read reference.jpg. Make sure it is a valid image file.")
        return
        
    detector.setInputSize((ref_img.shape[1], ref_img.shape[0]))
    _, ref_faces = detector.detect(ref_img)
    
    if ref_faces is None or len(ref_faces) < 2:
        print("❌ Could not clearly see TWO faces in the reference image. Please try a clearer picture of just the two of you!")
        return

    # Extract the unique "Face ID fingerprints" for the Bride and Groom
    feat1 = recognizer.feature(recognizer.alignCrop(ref_img, ref_faces[0]))
    feat2 = recognizer.feature(recognizer.alignCrop(ref_img, ref_faces[1]))
    print("✅ Successfully learned both faces! Now hunting for matches...\n")

    # 5. Prepare folders
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)
    else:
        for f in os.listdir(OUTPUT_FOLDER):
            try: os.unlink(os.path.join(OUTPUT_FOLDER, f))
            except: pass

    # 6. Scan the album
    all_photos = [f for f in os.listdir(SOURCE_FOLDER) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    match_count = 0

    for index, filename in enumerate(all_photos, start=1):
        file_path = os.path.join(SOURCE_FOLDER, filename)
        
        img = cv2.imread(file_path)
        if img is None: continue
        
        detector.setInputSize((img.shape[1], img.shape[0]))
        _, faces = detector.detect(img)
        
        # We only care if there are at least 2 faces in the photo
        if faces is not None and len(faces) >= 2:
            found_person1 = False
            found_person2 = False
            
            # Check every face in the photo to see if it matches our couple
            for face in faces:
                try:
                    aligned = recognizer.alignCrop(img, face)
                    feat = recognizer.feature(aligned)
                    
                    # Check against Person 1 (Threshold 0.363 is highly accurate for SFace)
                    if not found_person1 and recognizer.match(feat1, feat, cv2.FaceRecognizerSF_FR_COSINE) >= 0.363:
                        found_person1 = True
                        continue 
                        
                    # Check against Person 2
                    if not found_person2 and recognizer.match(feat2, feat, cv2.FaceRecognizerSF_FR_COSINE) >= 0.363:
                        found_person2 = True
                except:
                    continue
                    
            # If BOTH specific people were found in this single photo, it's a match!
            if found_person1 and found_person2:
                print(f"💖 PERFECT MATCH! Found you both in: {filename}")
                shutil.copy2(file_path, os.path.join(OUTPUT_FOLDER, filename))
                match_count += 1
                
        if index % 20 == 0:
            print(f"⏳ Scanned {index}/{len(all_photos)} photos...")

    print(f"\n🎉 Scan Complete! Successfully found {match_count} true matches of the two of you.")
    print("Refresh your Streamlit app and open the Cinematic Show tab!")

if __name__ == "__main__":
    run_smart_segregation()