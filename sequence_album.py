import os
import shutil
import zipfile
import exifread
from datetime import datetime

ZIP_FILE = "raw_photos.zip"
TEMP_DIR = "temp_unzipped"
OUTPUT_FOLDER = "ready_for_album"

def get_photo_date(file_path):
    """Extracts the exact date and time the photo was taken using EXIF data."""
    try:
        with open(file_path, 'rb') as f:
            tags = exifread.process_file(f, stop_tag="EXIF DateTimeOriginal")
            if "EXIF DateTimeOriginal" in tags:
                date_str = str(tags["EXIF DateTimeOriginal"])
                return datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
    except Exception:
        pass
    # Fallback to file creation time if EXIF is missing
    return datetime.fromtimestamp(os.path.getctime(file_path))

def build_album():
    if not os.path.exists(ZIP_FILE):
        print(f"❌ ERROR: Cannot find '{ZIP_FILE}'. Make sure it's in the same folder!")
        return

    # 1. UNZIP PHASE
    print(f"📦 STEP 1: Unzipping {ZIP_FILE}...")
    if os.path.exists(TEMP_DIR):
        shutil.rmtree(TEMP_DIR)
    
    with zipfile.ZipFile(ZIP_FILE, 'r') as zip_ref:
        zip_ref.extractall(TEMP_DIR)

    # 2. SCAN & READ PHASE
    print("🔍 STEP 2: Scanning extracted folders and reading camera data...")
    image_data = []

    for root, dirs, files in os.walk(TEMP_DIR):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                file_path = os.path.join(root, file)
                date_taken = get_photo_date(file_path)
                image_data.append({
                    'path': file_path,
                    'date': date_taken,
                    'ext': os.path.splitext(file)[1]
                })

    if not image_data:
        print("❌ No images found inside the zip file!")
        shutil.rmtree(TEMP_DIR)
        return

    print("⏳ Sorting images by exact chronological timeline...")
    image_data.sort(key=lambda x: x['date'])

    # 3. SEQUENCE PHASE
    print("📁 STEP 3: Creating your sequenced album...")
    if os.path.exists(OUTPUT_FOLDER):
        shutil.rmtree(OUTPUT_FOLDER)
    os.makedirs(OUTPUT_FOLDER)

    for index, img in enumerate(image_data, start=1):
        new_filename = f"{index:03d}_engagement{img['ext']}"
        new_path = os.path.join(OUTPUT_FOLDER, new_filename)
        shutil.copy2(img['path'], new_path)

    # 4. CLEANUP
    shutil.rmtree(TEMP_DIR)
        
    print(f"\n🎉 BOOM! Success! {len(image_data)} images are perfectly sequenced in '{OUTPUT_FOLDER}'.")

if __name__ == "__main__":
    build_album()