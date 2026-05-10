import streamlit as st
import os
import base64
import io
from PIL import Image, ImageOps

# 1. Page Configuration
st.set_page_config(page_title="He Asked... She Said Yes!", page_icon="💍", layout="wide")

# 2. Session State
if 'album_opened' not in st.session_state:
    st.session_state.album_opened = False

# 3. The Ultimate CSS
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .block-container { padding-top: 1.5rem !important; }

    .stApp {
        background: linear-gradient(135deg, #ffe4e1 0%, #d4e6f1 100%);
        background-attachment: fixed;
    }

    /* The glowing border around the whole app */
    .stApp::before {
        content: "";
        position: fixed;
        top: 15px; left: 15px; right: 15px; bottom: 15px;
        pointer-events: none; 
        z-index: 999;
        border: 22px solid transparent;
        border-image: url("data:image/svg+xml;utf8,<svg width='24' height='24' viewBox='0 0 24 24' xmlns='http://www.w3.org/2000/svg'><path d='M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z' fill='%23ff69b4'/></svg>") 30 round;
    }

    @keyframes heartbeat {
        0% { transform: scale(1); }
        15% { transform: scale(1.03); }
        30% { transform: scale(1); }
        45% { transform: scale(1.03); }
        100% { transform: scale(1); }
    }

    [data-testid="stAudio"] { opacity: 0; height: 0px; padding: 0px; margin: 0px; position: absolute; }

    h1, p { color: #000000 !important; text-align: center; position: relative; z-index: 1; }
    h1 { font-family: 'Playfair Display', serif; font-size: 4.5rem; margin-top: 2rem; }
    
    .highlight {
        background-color: transparent; padding: 5px 30px; border: 2px solid rgba(0, 0, 0, 0.15);
        border-radius: 50px; display: inline-block; transform: rotate(-4deg);
        box-shadow: 0 4px 10px rgba(0,0,0,0.05);
    }
    
    p.subtitle { font-family: 'Lato', sans-serif; font-size: 1.5rem; margin-top: 1rem; margin-bottom: 1rem; letter-spacing: 2px; }

    .stImage > img {
        background-color: #ffffff; padding: 10px; border-radius: 12px; box-shadow: 0 8px 20px rgba(0,0,0,0.08);
        width: 100% !important; height: 350px !important; object-fit: cover !important;
        transition: all 0.3s ease; position: relative; z-index: 1;
    }
    .stImage > img:hover { transform: translateY(-8px); box-shadow: 0 15px 30px rgba(0,0,0,0.15); }

    div.stButton { position: relative; z-index: 10; margin-top: 10px; }
    div.stButton > button {
        background-color: rgba(255, 255, 255, 0.8) !important; color: #000 !important;
        border: 2px solid #ff69b4 !important; border-radius: 30px !important; padding: 15px 50px !important;
        font-size: 1.5rem !important; font-family: 'Playfair Display', serif !important; transition: all 0.3s ease !important;
        display: block; margin: 0 auto; box-shadow: 0 8px 20px rgba(255, 105, 180, 0.2);
    }
    div.stButton > button:hover { background-color: #ff69b4 !important; color: #fff !important; transform: scale(1.05); box-shadow: 0 12px 25px rgba(255, 105, 180, 0.4); }

    /* 🏷️ Stylish Tabs Configuration */
    div[data-baseweb="tab-list"] {
        display: flex; justify-content: center; background-color: rgba(255, 255, 255, 0.4);
        border-radius: 50px; padding: 5px; margin-bottom: 30px; box-shadow: 0 4px 15px rgba(0,0,0,0.05);
    }
    div[data-baseweb="tab"] {
        font-family: 'Playfair Display', serif !important; font-size: 1.3rem !important;
        padding: 10px 30px !important; color: #555 !important;
    }
    div[aria-selected="true"] {
        background-color: #ff69b4 !important; color: white !important; border-radius: 40px !important;
    }
    </style>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,700&family=Lato:wght@400;700&display=swap" rel="stylesheet">
    """, unsafe_allow_html=True)

# ==========================================
# HELPER FUNCTIONS
# ==========================================
@st.cache_data(show_spinner=False)
def get_fast_image(img_path):
    try:
        img = Image.open(img_path)
        img = ImageOps.exif_transpose(img)
        img.thumbnail((800, 800)) 
        return img
    except: return None

def pil_to_base64(img):
    buffered = io.BytesIO()
    if img.mode != 'RGB':
        img = img.convert('RGB')
    img.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode()

@st.cache_data
def get_image_paths(folder):
    if not os.path.exists(folder): return []
    images = [f for f in sorted(os.listdir(folder)) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
    return [os.path.join(folder, img) for img in images]

def render_gallery(folder_path):
    image_paths = get_image_paths(folder_path)
    if not image_paths:
        st.info(f"Waiting for images in the '{folder_path}' folder...")
        return
    cols = st.columns(3, gap="large")
    with st.spinner('Loading memories...'):
        for i, img_path in enumerate(image_paths):
            with cols[i % 3]:
                display_img = get_fast_image(img_path)
                if display_img:
                    st.image(display_img, use_container_width=True)

def image_to_base64(img_path):
    try:
        img = Image.open(img_path)
        img = ImageOps.exif_transpose(img)
        img.thumbnail((1200, 1200)) 
        buffered = io.BytesIO()
        if img.mode != 'RGB':
            img = img.convert('RGB')
        img.save(buffered, format="JPEG", quality=85)
        return base64.b64encode(buffered.getvalue()).decode()
    except Exception as e:
        return ""

def render_cinematic_show(folder_path):
    image_paths = get_image_paths(folder_path)
    if len(image_paths) < 2:
        st.warning("Please make sure the AI has added at least 2 photos to the 'couple_pics' folder!")
        return
    st.markdown("<p style='font-style: italic; color: #ff69b4 !important;'>Enjoy the show... 🍿</p>", unsafe_allow_html=True)
    num_images = len(image_paths)
    time_per_slide = 6
    total_duration = num_images * time_per_slide
    
    slides_html = ""
    for i, img_path in enumerate(image_paths):
        b64_data = image_to_base64(img_path)
        if not b64_data: continue
        delay = i * time_per_slide
        slides_html += f"""
        <div class="cinematic-slide" style="background-image: url('data:image/jpeg;base64,{b64_data}'); animation-delay: {delay}s;"></div>
        """

    html_code = f"""
    <style>
        .cinematic-container {{
            position: relative; width: 100%; max-width: 900px; height: 600px; 
            margin: 0 auto; overflow: hidden; border-radius: 20px;
            box-shadow: 0 20px 50px rgba(0,0,0,0.2); border: 8px solid white;
            background-color: #000;
        }}
        .cinematic-slide {{
            position: absolute; top: 0; left: 0; width: 100%; height: 100%;
            background-size: cover; background-position: center;
            opacity: 0; 
            animation: kenburns {total_duration}s infinite linear;
        }}
        @keyframes kenburns {{
            0% {{ opacity: 0; transform: scale(1.0); }}
            { (1 / total_duration) * 100 }% {{ opacity: 1; }}
            { (time_per_slide / total_duration) * 100 }% {{ opacity: 1; transform: scale(1.15) rotate(1deg); }}
            { ((time_per_slide + 1) / total_duration) * 100 }% {{ opacity: 0; transform: scale(1.2); }}
            100% {{ opacity: 0; }}
        }}
    </style>
    <div class="cinematic-container">{slides_html}</div>
    """
    st.components.v1.html(html_code, height=650)


# ==========================================
# THE APP LOGIC
# ==========================================

if not st.session_state.album_opened:
    # --- SCREEN 1: THE WELCOME ENVELOPE ---
    st.markdown("<h1>He Asked… <br><br><span class='highlight'>She Said Yes!</span></h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>You are invited to view our engagement memories...</p>", unsafe_allow_html=True)
    
    # 📸 The Beating Heart Cover Photo - Now pushed lower into the center!
    cover_col1, cover_col2, cover_col3 = st.columns([1, 1.5, 1]) 
    with cover_col2:
        cover_img = None
        if os.path.exists("cover.jpg"):
            cover_img = get_fast_image("cover.jpg")
        elif os.path.exists("cover.png"):
            cover_img = get_fast_image("cover.png")
            
        if cover_img:
            img_b64 = pil_to_base64(cover_img)
            
            # Notice the margin-top: 50px and margin-bottom: 40px to lower the heart and give the button space!
            heart_image_html = f"""
            <div style="display: flex; justify-content: center; align-items: center; margin-top: 50px; margin-bottom: 40px; position: relative; z-index: 5;">
                <svg viewBox="0 0 24 24" style="width: 100%; max-width: 500px; filter: drop-shadow(0px 15px 25px rgba(255, 105, 180, 0.4)); animation: heartbeat 1.5s infinite;">
                    <defs>
                        <clipPath id="heart-clip">
                            <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
                        </clipPath>
                    </defs>
                    <image href="data:image/jpeg;base64,{img_b64}" x="0" y="0" width="24" height="24" preserveAspectRatio="xMidYMid slice" clip-path="url(#heart-clip)" />
                    <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" fill="none" stroke="#ff69b4" stroke-width="0.4"/>
                </svg>
            </div>
            """
            st.markdown(heart_image_html, unsafe_allow_html=True)

    # 💌 The Envelope Button - Now placed perfectly right below the heart tip!
    btn_col1, btn_col2, btn_col3 = st.columns([1, 1, 1])
    with btn_col2:
        if st.button("💌 Open the Album"):
            st.session_state.album_opened = True
            st.rerun() 

else:
    # --- SCREEN 2: THE MAIN ALBUM TABS ---
    st.markdown("<h1>He Asked… <br><br><span class='highlight'>She Said Yes!</span></h1>", unsafe_allow_html=True)
    
    st.audio("sng.mp3", format="audio/mpeg", autoplay=True)
    
    ALBUM_FOLDER = "ready_for_album"
    COUPLE_FOLDER = "couple_pics"

    # --- THE 3 TABS ---
    tab1, tab2, tab3 = st.tabs(["💍 The Grand Album", "💑 Couple's Gallery", "✨ Cinematic Show"])

    with tab1:
        st.markdown("<p class='subtitle'>The complete timeline of our special day.</p>", unsafe_allow_html=True)
        render_gallery(ALBUM_FOLDER)

    with tab2:
        st.markdown("<p class='subtitle'>Just the two of us.</p>", unsafe_allow_html=True)
        render_gallery(COUPLE_FOLDER)

    with tab3:
        st.markdown("<p class='subtitle'>Our love in motion.</p>", unsafe_allow_html=True)
        render_cinematic_show(COUPLE_FOLDER)