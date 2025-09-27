# ----------------------------------------------------------------------
# 📚 Streamlit Interactive Image Processing Course
# ----------------------------------------------------------------------
# كل محاضرة: شرح نظري مختصر + تجربة عملية (رفع صورة / استخدام صورة جاهزة).
# ----------------------------------------------------------------------

import streamlit as st
import numpy as np
import cv2
from PIL import Image
import os
import io

# ====================== إعداد الصفحة ======================
st.set_page_config(page_title="📷 سلسلة محاضرات معالجة الصور", layout="wide")

# ====================== الشعار النصي أعلى الصفحة ======================
st.markdown(
    """
    <div style="
        background-color:#FF6F61; 
        padding:12px 20px; 
        border-radius:8px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.3);
        margin-bottom:20px;
        display:flex;
        justify-content:center;
        align-items:center;
    ">
        <h3 style='color:white; margin:0; font-family:sans-serif;'>💻 عمل / علي محمد النصيري</h3>
    </div>
    """, 
    unsafe_allow_html=True
)

st.title("📚 سلسلة محاضرات تفاعلية في معالجة الصور")

# ====================== تحويلات ======================
def to_cv(img_pil: Image.Image):
    arr = np.array(img_pil)
    if arr.ndim == 2:
        return arr
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)

def to_pil(cv2_img):
    if len(cv2_img.shape) == 2:
        return Image.fromarray(cv2_img)
    return Image.fromarray(cv2.cvtColor(cv2_img, cv2.COLOR_BGR2RGB))

def download_button(image_pil, filename="result.png"):
    buf = io.BytesIO()
    image_pil.save(buf, format="PNG")
    byte_im = buf.getvalue()
    st.download_button("💾 تنزيل الصورة", data=byte_im, file_name=filename, mime="image/png")

# ====================== رفع / اختيار صورة ======================
st.sidebar.header("📂 مصدر الصورة")
uploaded_file = st.sidebar.file_uploader("أرفع صورة", type=["jpg", "jpeg", "png"])

image = None
if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")
elif os.path.exists("images"):
    image_files = os.listdir("images")
    if image_files:
        selected_image = st.sidebar.selectbox("أو اختر من الصور الجاهزة:", image_files)
        if selected_image:
            image = Image.open(os.path.join("images", selected_image)).convert("RGB")

if image is None:
    st.warning("⚠️ Browse files الرجاء رفع صوره لبدء المعالجه . اضغط على  ")
    st.stop()

cv_img = to_cv(image)
st.image(to_pil(cv_img), caption="📷 الصورة الأصلية", use_column_width=True)

# ====================== اختيار المحاضرة ======================
lecture = st.sidebar.radio("📖 اختر المحاضرة:", [
    "1 - مدخل ومعمارية الصور",
    "2 - أنظمة الألوان",
    "3 - العمليات على البكسل",
    "4 - الفلاتر والالتفاف",
    "5 - إزالة الضوضاء",
    "6 - كشف الحواف",
    "7 - العمليات المورفولوجية",
    "8 - التحويلات الهندسية",
    "9 - المشروع الختامي"
])

# ====================== المحاضرات ======================
# المحاضرة 1
if "1" in lecture:
    st.subheader("1 - مدخل ومعمارية الصور الرقمية")
    st.info("الصورة الرقمية تتكون من بكسلات، أبعاد (Height × Width × Channels)، وعمق لوني (Bit Depth).")
    st.write(f"📐 الأبعاد: {cv_img.shape}")
    st.write(f"🔢 عدد القنوات: {cv_img.shape[2] if len(cv_img.shape)==3 else 1}")
    st.image(to_pil(cv_img), caption="الصورة", use_column_width=True)

# المحاضرة 2
elif "2" in lecture:
    st.subheader("2 - أنظمة الألوان (Color Spaces)")
    mode = st.selectbox("اختر التحويل:", ["Gray", "HSV", "RGB Channels"])
    if mode == "Gray":
        new_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    elif mode == "HSV":
        new_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
    else:
        channels = cv2.split(cv_img)
        names = ["R", "G", "B"]
        for i, c in enumerate(channels):
            st.image(c, caption=f"Channel {names[i]}", use_column_width=True)
        new_img = cv_img
    st.image(to_pil(new_img), caption="النتيجة", use_column_width=True)

# المحاضرة 3
elif "3" in lecture:
    st.subheader("3 - العمليات على البكسل")
    brightness = st.slider("السطوع", -100, 100, 0)
    contrast = st.slider("التباين", -100, 100, 0)
    new_img = cv2.convertScaleAbs(cv_img, alpha=1 + contrast/100, beta=brightness)
    if st.checkbox("Negative"):
        new_img = cv2.bitwise_not(new_img)
    if st.checkbox("Thresholding"):
        gray = cv2.cvtColor(new_img, cv2.COLOR_BGR2GRAY)
        t_type = st.selectbox("اختر النوع:", ["بسيط", "Otsu"])
        if t_type == "بسيط":
            _, new_img = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        else:
            _, new_img = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    col1, col2 = st.columns(2)
    col1.image(to_pil(cv_img), caption="قبل", use_column_width=True)
    col2.image(to_pil(new_img), caption="بعد", use_column_width=True)
    download_button(to_pil(new_img))

# المحاضرة 4
elif "4" in lecture:
    st.subheader("4 - الفلاتر والالتفاف")
    method = st.selectbox("اختر الفلتر:", ["Sharpen", "Blur", "Gaussian Blur", "Median Blur"])
    if method == "Sharpen":
        kernel = np.array([[0,-1,0], [-1,5,-1], [0,-1,0]])
        new_img = cv2.filter2D(cv_img, -1, kernel)
    elif method == "Blur":
        new_img = cv2.blur(cv_img, (5,5))
    elif method == "Gaussian Blur":
        k = st.slider("حجم Kernel", 1, 21, 5, step=2)
        new_img = cv2.GaussianBlur(cv_img, (k,k), 0)
    else:
        k = st.slider("حجم Kernel", 1, 21, 5, step=2)
        new_img = cv2.medianBlur(cv_img, k)
    col1, col2 = st.columns(2)
    col1.image(to_pil(cv_img), caption="قبل", use_column_width=True)
    col2.image(to_pil(new_img), caption="بعد", use_column_width=True)
    download_button(to_pil(new_img))

# المحاضرة 5
elif "5" in lecture:
    st.subheader("5 - إزالة الضوضاء")
    noisy = cv_img.copy()
    if st.checkbox("إضافة ضوضاء Salt & Pepper"):
        prob = 0.02
        rnd = np.random.rand(*noisy.shape[:2])
        noisy[rnd < prob/2] = 0
        noisy[rnd > 1 - prob/2] = 255
    method = st.selectbox("اختر الفلتر:", ["Median", "Bilateral"])
    if method == "Median":
        new_img = cv2.medianBlur(noisy, 5)
    else:
        new_img = cv2.bilateralFilter(noisy, 9, 75, 75)
    col1, col2 = st.columns(2)
    col1.image(to_pil(noisy), caption="الصورة بضوضاء", use_column_width=True)
    col2.image(to_pil(new_img), caption="بعد المعالجة", use_column_width=True)
    download_button(to_pil(new_img))

# المحاضرة 6
elif "6" in lecture:
    st.subheader("6 - كشف الحواف")
    method = st.selectbox("اختر الطريقة:", ["Sobel", "Laplacian", "Canny"])
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    if method == "Sobel":
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1)
        new_img = cv2.magnitude(sobelx, sobely)
        new_img = cv2.convertScaleAbs(new_img)
    elif method == "Laplacian":
        new_img = cv2.Laplacian(gray, cv2.CV_64F)
        new_img = cv2.convertScaleAbs(new_img)
    else:
        t1 = st.slider("Threshold 1", 0, 255, 100)
        t2 = st.slider("Threshold 2", 0, 255, 200)
        new_img = cv2.Canny(gray, t1, t2)
    col1, col2 = st.columns(2)
    col1.image(to_pil(cv_img), caption="قبل", use_column_width=True)
    col2.image(to_pil(new_img), caption="بعد", use_column_width=True)
    download_button(to_pil(new_img))

# المحاضرة 7
elif "7" in lecture:
    st.subheader("7 - العمليات المورفولوجية")
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    op = st.selectbox("اختر العملية:", ["Erosion", "Dilation", "Opening", "Closing"])
    k = st.slider("حجم Kernel", 1, 21, 5, step=2)
    kernel = np.ones((k,k), np.uint8)
    if op == "Erosion":
        new_img = cv2.erode(binary, kernel, iterations=1)
    elif op == "Dilation":
        new_img = cv2.dilate(binary, kernel, iterations=1)
    elif op == "Opening":
        new_img = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
    else:
        new_img = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    col1, col2 = st.columns(2)
    col1.image(binary, caption="Binary", use_column_width=True)
    col2.image(new_img, caption="بعد العملية", use_column_width=True)
    download_button(to_pil(new_img))

# المحاضرة 8
elif "8" in lecture:
    st.subheader("8 - التحويلات الهندسية")
    op = st.selectbox("اختر العملية:", ["Rotate", "Scale", "Flip", "Crop"])
    h, w = cv_img.shape[:2]
    if op == "Rotate":
        angle = st.slider("زاوية الدوران", -180, 180, 0)
        M = cv2.getRotationMatrix2D((w//2, h//2), angle, 1)
        new_img = cv2.warpAffine(cv_img, M, (w, h))
    elif op == "Scale":
        scale = st.slider("نسبة التكبير/التصغير", 10, 200, 100)/100
        new_img = cv2.resize(cv_img, None, fx=scale, fy=scale)
    elif op == "Flip":
        flip_type = st.selectbox("نوع الانعكاس:", ["أفقي", "رأسي"])
        new_img = cv2.flip(cv_img, 1 if flip_type=="أفقي" else 0)
    else:
        x1 = st.slider("x1", 0, w-1, 0)
        y1 = st.slider("y1", 0, h-1, 0)
        x2 = st.slider("x2", 0, w, w)
        y2 = st.slider("y2", 0, h, h)
        new_img = cv_img[y1:y2, x1:x2]
    col1, col2 = st.columns(2)
    col1.image(to_pil(cv_img), caption="قبل", use_column_width=True)
    col2.image(to_pil(new_img), caption="بعد", use_column_width=True)
    download_button(to_pil(new_img))

# المحاضرة 9
elif "9" in lecture:
    st.subheader("9 - المشروع الختامي")
    st.info("اختر سلسلة عمليات (Pipeline) لتطبيقها بالترتيب.")
    steps = st.multiselect("اختر العمليات:", ["Gray", "Blur", "Edges"])
    result = cv_img.copy()
    for step in steps:
        if step == "Gray":
            result = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
        elif step == "Blur":
            result = cv2.GaussianBlur(result, (5,5), 0)
        elif step == "Edges":
            gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY) if len(result.shape)==3 else result
            result = cv2.Canny(gray, 100, 200)
    col1, col2 = st.columns(2)
    col1.image(to_pil(cv_img), caption="قبل", use_column_width=True)
    col2.image(to_pil(result), caption="بعد", use_column_width=True)
    download_button(to_pil(result))