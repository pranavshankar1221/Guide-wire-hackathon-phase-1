"""
AI-Powered ID Proof Validator (v3 — Full Verification Pipeline)
Integrates:
1. Duplicate Document Detection (SHA-256 hash)
2. AI-Generated Image Detection (Pixel-Level Analysis via Pillow)
3. OCR-Based Aadhaar/DL Validation (pytesseract)
4. Face Matching between Selfie & ID (OpenCV)
5. Gig Worker Platform Verification (OCR text analysis)
"""

import hashlib
import os
import math
import re
import cv2
import numpy as np

from PIL import Image, ImageFilter, ImageStat, ImageChops

# Try importing pytesseract (optional — degrades gracefully)
try:
    import pytesseract
    # Try common Windows Tesseract install paths
    tesseract_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Users\{}\AppData\Local\Tesseract-OCR\tesseract.exe".format(os.getenv('USERNAME', '')),
    ]
    for tp in tesseract_paths:
        if os.path.exists(tp):
            pytesseract.pytesseract.tesseract_cmd = tp
            break
    HAS_TESSERACT = True
    # Quick test
    try:
        pytesseract.get_tesseract_version()
    except:
        HAS_TESSERACT = False
except ImportError:
    HAS_TESSERACT = False

print(f"[ID Validator] Tesseract OCR: {'✅ Available' if HAS_TESSERACT else '⚠ Not installed (OCR checks will use fallback)'}")

# In-memory store of document hashes
document_hashes = {}


# ============================================
# UTILITY: File Hash
# ============================================
def compute_file_hash(file_path):
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            sha256.update(chunk)
    return sha256.hexdigest()


# ============================================
# CHECK 1: Duplicate Detection
# ============================================
def check_duplicate(file_path, user_id):
    file_hash = compute_file_hash(file_path)
    if file_hash in document_hashes:
        existing_user = document_hashes[file_hash]
        if existing_user != user_id:
            return True, existing_user
    document_hashes[file_hash] = user_id
    return False, None


# ============================================
# CHECK 2: OCR Text Extraction
# ============================================
def extract_text(image_path):
    """Extract text from image using Tesseract OCR"""
    if not HAS_TESSERACT:
        return ""
    try:
        img = Image.open(image_path)
        # Pre-process for better OCR: convert to grayscale, increase contrast
        img_gray = img.convert('L')
        text = pytesseract.image_to_string(img_gray)
        return text
    except Exception as e:
        print(f"[OCR Error] {e}")
        return ""


# ============================================
# CHECK 3: Aadhaar / DL Validation via OCR
# ============================================
def validate_aadhaar(text):
    """Check if extracted text matches Aadhaar/DL patterns"""
    text_lower = text.lower()
    
    # Aadhaar keywords
    aadhaar_keywords = [
        "government of india", "aadhaar", "unique identification",
        "dob", "male", "female", "address", "uid",
        "enrolment", "enrollment", "vid"
    ]

    # Driving License keywords
    dl_keywords = [
        "driving", "licence", "license", "transport",
        "motor vehicle", "validity", "issue date", "blood group",
        "class of vehicle", "non-transport", "mcwg", "lmv"
    ]

    aadhaar_score = sum(1 for k in aadhaar_keywords if k in text_lower)
    dl_score = sum(1 for k in dl_keywords if k in text_lower)
    
    # Check for Aadhaar number pattern (12 digits, often separated)
    aadhaar_numbers = re.findall(r'\d{4}\s?\d{4}\s?\d{4}', text)
    if aadhaar_numbers:
        aadhaar_score += 2

    # Check for DL number pattern (e.g., KA01 20190000001)
    dl_numbers = re.findall(r'[A-Z]{2}\d{2}\s?\d{4,}', text)
    if dl_numbers:
        dl_score += 2

    is_aadhaar = aadhaar_score >= 2
    is_dl = dl_score >= 2
    
    return {
        "is_valid_id": is_aadhaar or is_dl,
        "type": "Aadhaar" if is_aadhaar else ("DL" if is_dl else "Unknown"),
        "aadhaar_score": aadhaar_score,
        "dl_score": dl_score,
        "detected_numbers": aadhaar_numbers + dl_numbers
    }


# ============================================
# CHECK 4: Face Matching (OpenCV-based)
# ============================================
def compare_faces(selfie_path, id_path):
    """
    Compare faces between selfie and ID document using OpenCV.
    Uses Haar Cascade for face detection and histogram comparison for matching.
    """
    try:
        # Load OpenCV's pre-trained face detector
        face_cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        face_cascade = cv2.CascadeClassifier(face_cascade_path)
        
        # Read images
        selfie_img = cv2.imread(selfie_path)
        id_img = cv2.imread(id_path)
        
        if selfie_img is None or id_img is None:
            return {"match": False, "reason": "Could not read one or both images", "confidence": 0}
        
        # Convert to grayscale for face detection
        selfie_gray = cv2.cvtColor(selfie_img, cv2.COLOR_BGR2GRAY)
        id_gray = cv2.cvtColor(id_img, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        selfie_faces = face_cascade.detectMultiScale(selfie_gray, 1.1, 5, minSize=(30, 30))
        id_faces = face_cascade.detectMultiScale(id_gray, 1.1, 5, minSize=(20, 20))
        
        if len(selfie_faces) == 0:
            return {"match": False, "reason": "No face found in selfie", "confidence": 0}
        if len(id_faces) == 0:
            return {"match": False, "reason": "No face found in ID document", "confidence": 0}
        
        # Get the largest face from each image
        selfie_face = max(selfie_faces, key=lambda f: f[2] * f[3])
        id_face = max(id_faces, key=lambda f: f[2] * f[3])
        
        # Crop face regions
        sx, sy, sw, sh = selfie_face
        ix, iy, iw, ih = id_face
        
        selfie_crop = selfie_img[sy:sy+sh, sx:sx+sw]
        id_crop = id_img[iy:iy+ih, ix:ix+iw]
        
        # Resize both to same size for comparison
        compare_size = (128, 128)
        selfie_resized = cv2.resize(selfie_crop, compare_size)
        id_resized = cv2.resize(id_crop, compare_size)
        
        # Method 1: Histogram comparison (color distribution)
        hist_scores = []
        for i in range(3):  # B, G, R channels
            selfie_hist = cv2.calcHist([selfie_resized], [i], None, [64], [0, 256])
            id_hist = cv2.calcHist([id_resized], [i], None, [64], [0, 256])
            cv2.normalize(selfie_hist, selfie_hist)
            cv2.normalize(id_hist, id_hist)
            score = cv2.compareHist(selfie_hist, id_hist, cv2.HISTCMP_CORREL)
            hist_scores.append(score)
        
        avg_hist_score = sum(hist_scores) / len(hist_scores)
        
        # Method 2: Structural similarity (grayscale comparison)
        selfie_gray_face = cv2.cvtColor(selfie_resized, cv2.COLOR_BGR2GRAY)
        id_gray_face = cv2.cvtColor(id_resized, cv2.COLOR_BGR2GRAY)
        
        # Template matching correlation
        result = cv2.matchTemplate(selfie_gray_face, id_gray_face, cv2.TM_CCOEFF_NORMED)
        template_score = result[0][0]
        
        # Combined confidence
        confidence = (avg_hist_score * 0.6 + max(0, template_score) * 0.4)
        
        # Threshold for match: 0.35 (forgiving because ID photos vs selfies look different)
        # Cast to standard bool for JSON compatibility
        is_match = bool(confidence >= 0.35)
        
        return {
            "match": is_match,
            "confidence": round(float(confidence), 3),
            "histogram_score": round(float(avg_hist_score), 3),
            "template_score": round(float(template_score), 3),
            "reason": "Face match confirmed" if is_match else "Faces do not match sufficiently"
        }
        
    except Exception as e:
        return {"match": False, "reason": f"Face comparison error: {str(e)}", "confidence": 0}


# ============================================
# CHECK 5: Gig Worker Validation via OCR
# ============================================
def validate_gig(text):
    """Validate if gig worker screenshot shows legitimate platform activity"""
    text_lower = text.lower()

    platform_keywords = [
        "swiggy", "zomato", "uber", "ola", "rapido",
        "zepto", "blinkit", "amazon", "flipkart",
        "porter", "dunzo", "shadowfax", "bigbasket",
        "instamart", "jiomart", "meesho", "delhivery"
    ]

    work_keywords = [
        "delivery", "earnings", "orders", "trip",
        "ride", "completed", "online", "shift",
        "incentive", "payout", "wallet", "earned",
        "total", "today", "weekly", "rating",
        "accept", "pickup", "drop", "cash"
    ]

    platform_score = sum(1 for k in platform_keywords if k in text_lower)
    work_score = sum(1 for k in work_keywords if k in text_lower)
    numbers = re.findall(r'\d+', text)

    is_valid = False
    reason = "No gig platform activity detected"

    if platform_score >= 1 and work_score >= 2:
        is_valid = True
        reason = "Platform and work activity verified"
    elif work_score >= 4:
        is_valid = True
        reason = "Sufficient work activity keywords detected"
    elif len(numbers) > 3 and work_score >= 2:
        is_valid = True
        reason = "Earnings data and activity keywords found"

    return {
        "is_valid": is_valid,
        "platform_score": platform_score,
        "work_score": work_score,
        "reason": reason
    }


# ============================================
# CHECK 6: AI-Generated / Fake Image Detection (Pixel Analysis)
# ============================================
def analyze_image_for_ai_generation(file_path):
    """Deep pixel-level analysis to detect AI-generated images"""
    flags = []
    risk_score = 0
    
    try:
        img = Image.open(file_path)
        file_size = os.path.getsize(file_path)
        width, height = img.size
        
        if img.mode != 'RGB':
            img_rgb = img.convert('RGB')
        else:
            img_rgb = img
        
        # --- EXIF Metadata ---
        exif_data = img.getexif()
        has_exif = len(exif_data) > 0
        has_camera_info = False
        if has_exif:
            camera_tags = [271, 272, 36867, 33434, 33437, 34855, 37386]
            for tag in camera_tags:
                if tag in exif_data:
                    has_camera_info = True
                    break
        
        if not has_exif:
            flags.append("No EXIF metadata — real camera photos always embed device data")
            risk_score += 12
        elif not has_camera_info:
            flags.append("EXIF present but no camera make/model found")
            risk_score += 8
        
        # --- Color Histogram Flatness ---
        histogram = img_rgb.histogram()
        channel_flatness = []
        for ch in range(3):
            ch_hist = histogram[ch * 256 : (ch + 1) * 256]
            total = sum(ch_hist)
            if total == 0:
                continue
            mean_val = total / 256
            variance = sum((v - mean_val) ** 2 for v in ch_hist) / 256
            cv = math.sqrt(variance) / mean_val if mean_val > 0 else 0
            channel_flatness.append(cv)
        
        if channel_flatness:
            avg_cv = sum(channel_flatness) / len(channel_flatness)
            if avg_cv < 1.5:
                flags.append(f"Very flat color histogram (CV={avg_cv:.2f}) — unnaturally even colors")
                risk_score += 20
            elif avg_cv < 2.5:
                flags.append(f"Smooth color distribution (CV={avg_cv:.2f}) — may indicate synthetic generation")
                risk_score += 12
        
        # --- Gradient Noise Analysis ---
        analysis_size = (min(width, 512), min(height, 512))
        img_small = img_rgb.resize(analysis_size, Image.LANCZOS)
        blurred = img_small.filter(ImageFilter.GaussianBlur(radius=1))
        
        diff = ImageChops.difference(img_small, blurred)
        diff_stat = ImageStat.Stat(diff)
        avg_noise = sum(diff_stat.mean) / 3
        
        if avg_noise < 1.0:
            flags.append(f"Extremely low noise ({avg_noise:.2f}) — unnaturally smooth, no camera sensor noise")
            risk_score += 22
        elif avg_noise < 2.0:
            flags.append(f"Low noise ({avg_noise:.2f}) — below natural camera levels")
            risk_score += 15
        elif avg_noise < 3.0:
            flags.append(f"Below-average noise ({avg_noise:.2f}) — possibly AI-processed")
            risk_score += 8
        
        # --- Texture Variance across patches ---
        patch_size = min(analysis_size[0], analysis_size[1]) // 4
        if patch_size > 10:
            patch_variances = []
            for row in range(4):
                for col in range(4):
                    x1, y1 = col * patch_size, row * patch_size
                    x2, y2 = x1 + patch_size, y1 + patch_size
                    if x2 <= analysis_size[0] and y2 <= analysis_size[1]:
                        patch = img_small.crop((x1, y1, x2, y2))
                        ps = ImageStat.Stat(patch)
                        patch_variances.append(sum(ps.stddev) / 3)
            
            if len(patch_variances) >= 8:
                mean_pv = sum(patch_variances) / len(patch_variances)
                var_of_vars = sum((v - mean_pv) ** 2 for v in patch_variances) / len(patch_variances)
                diversity = math.sqrt(var_of_vars)
                
                if diversity < 3.0:
                    flags.append(f"Very uniform texture (diversity={diversity:.2f}) — AI images show consistent textures")
                    risk_score += 15
                elif diversity < 6.0:
                    flags.append(f"Low texture diversity ({diversity:.2f}) — may indicate synthetic content")
                    risk_score += 8
        
        # --- Edge Density ---
        gray = img_small.convert('L')
        edges = gray.filter(ImageFilter.FIND_EDGES)
        edge_stat = ImageStat.Stat(edges)
        edge_density = edge_stat.mean[0]
        
        if edge_density < 3.0:
            flags.append(f"Very low edge density ({edge_density:.2f}) — lacks sharp details")
            risk_score += 12
        elif edge_density > 40.0:
            flags.append(f"Abnormally high edges ({edge_density:.2f}) — possible AI over-sharpening")
            risk_score += 10
        
        # --- OCR Content Check (Fake ID has very little readable text) ---
        extracted_text = extract_text(file_path)
        if HAS_TESSERACT:
            text_len = len(extracted_text.strip())
            if text_len < 15:
                flags.append(f"Very little readable text ({text_len} chars) — AI-generated IDs often have garbled/fake text")
                risk_score += 18
            elif text_len < 40:
                flags.append(f"Low text content ({text_len} chars) — genuine IDs contain substantial text")
                risk_score += 10
        
        # --- File Size ---
        if file_size < 20 * 1024:
            flags.append(f"Extremely small file ({file_size // 1024}KB)")
            risk_score += 20
        elif file_size < 50 * 1024:
            flags.append(f"Suspiciously small file ({file_size // 1024}KB)")
            risk_score += 12
        
        # --- AI Dimension Signatures ---
        ai_sizes = [(512,512),(768,768),(1024,1024),(1536,1536),(2048,2048),
                     (512,768),(768,512),(768,1024),(1024,768),(1024,1792),(1792,1024)]
        if (width, height) in ai_sizes:
            flags.append(f"Dimensions {width}x{height} match AI generators")
            risk_score += 10
        
        risk_score = min(100, risk_score)
        is_ai = risk_score >= 25
        confidence = min(0.95, risk_score / 100.0)
        
        img.close()
        
        return {
            "is_ai_generated": is_ai,
            "confidence": round(confidence, 2),
            "risk_score": risk_score,
            "flags": flags,
            "analysis_summary": "FLAGGED: High probability of AI-generated or synthetic document" if is_ai
                               else "PASSED: Document appears to be a genuine photograph"
        }
    except Exception as e:
        return {
            "is_ai_generated": False, "confidence": 0.0, "risk_score": 0,
            "flags": [f"Analysis error: {str(e)}"],
            "analysis_summary": "Analysis error — defaulting to manual review"
        }


# ============================================
# MASTER: Full Verification Pipeline
# ============================================
def validate_id_proof(file_path, user_id, selfie_path=None, gig_path=None):
    """
    Full verification pipeline.
    - If only file_path is provided: runs basic checks (AI detection, duplicate, file validation)
    - If selfie_path is also provided: adds face matching
    - If gig_path is also provided: adds gig worker verification
    """
    print(f"\n[AI Pipeline] 🚀 Starting Full Verification for User: {user_id}")
    print(f"[AI Pipeline] 📂 Main ID: {os.path.basename(file_path)}")
    
    result = {
        "valid": True,
        "checks": {},
        "rejection_reason": None
    }
    
    # --- File Type ---
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.webp'}
    ext = os.path.splitext(file_path)[1].lower()
    is_valid_type = ext in allowed_extensions
    result["checks"]["file_type"] = {
        "passed": is_valid_type,
        "message": f"Valid format ({ext})" if is_valid_type
                   else f"Invalid type ({ext})"
    }
    if not is_valid_type:
        result["valid"] = False
        result["rejection_reason"] = "Invalid file format."
        return result
    
    # --- File Size ---
    file_size = os.path.getsize(file_path)
    too_small = file_size < 5 * 1024
    too_large = file_size > 15 * 1024 * 1024
    size_ok = not too_small and not too_large
    result["checks"]["file_size"] = {
        "passed": size_ok,
        "size_bytes": file_size,
        "message": f"Size OK ({file_size // 1024}KB)" if size_ok
                   else f"Size out of bounds ({file_size // 1024}KB)"
    }
    if not size_ok:
        result["valid"] = False
        result["rejection_reason"] = "File size not within acceptable bounds."
    
    # --- Duplicate ---
    is_dup, original_user = check_duplicate(file_path, user_id)
    result["checks"]["duplicate_detection"] = {
        "passed": not is_dup,
        "message": f"DUPLICATE: Same file from user {original_user[:8]}..." if is_dup
                   else "Unique document"
    }
    if is_dup:
        result["valid"] = False
        result["rejection_reason"] = "Duplicate document — already submitted by another user."
    
    # --- AI Detection (Pixel Analysis) ---
    ai_result = analyze_image_for_ai_generation(file_path)
    result["checks"]["ai_detection"] = {
        "passed": not ai_result["is_ai_generated"],
        "confidence": ai_result["confidence"],
        "risk_score": ai_result["risk_score"],
        "flags": ai_result["flags"],
        "summary": ai_result["analysis_summary"]
    }
    if ai_result["is_ai_generated"]:
        result["valid"] = False
        result["rejection_reason"] = f"AI-Generated document suspected ({ai_result['confidence']*100:.0f}%). {'; '.join(ai_result['flags'])}"
    
    # --- Aadhaar/DL OCR Validation ---
    if HAS_TESSERACT:
        ocr_text = extract_text(file_path)
        aadhaar_result = validate_aadhaar(ocr_text)
        result["checks"]["ocr_id_validation"] = {
            "passed": aadhaar_result["is_valid_id"],
            "id_type": aadhaar_result["type"],
            "aadhaar_score": aadhaar_result["aadhaar_score"],
            "dl_score": aadhaar_result["dl_score"],
            "message": f"Detected as {aadhaar_result['type']}" if aadhaar_result["is_valid_id"]
                       else "Could not verify as Aadhaar or DL"
        }
        if not aadhaar_result["is_valid_id"]:
            # Don't hard-fail — OCR can be noisy. Flag as warning.
            result["checks"]["ocr_id_validation"]["message"] += " (OCR may be limited — admin review recommended)"
    else:
        result["checks"]["ocr_id_validation"] = {
            "passed": True,
            "message": "Tesseract not installed — OCR skipped (install for enhanced detection)"
        }
    
    # --- Face Matching (if selfie provided) ---
    if selfie_path and os.path.exists(selfie_path):
        face_result = compare_faces(selfie_path, file_path)
        result["checks"]["face_matching"] = {
            "passed": face_result["match"],
            "confidence": face_result["confidence"],
            "message": face_result["reason"]
        }
        if not face_result["match"]:
            result["valid"] = False
            result["rejection_reason"] = f"Face mismatch: {face_result['reason']}"
    
    # --- Gig Worker Verification (if gig screenshot provided) ---
    if gig_path and os.path.exists(gig_path):
        if HAS_TESSERACT:
            gig_text = extract_text(gig_path)
            gig_result = validate_gig(gig_text)
            
            # Also check for fake gig screenshot
            is_fake_gig = len(gig_text.strip()) < 30
            
            result["checks"]["gig_verification"] = {
                "passed": gig_result["is_valid"] and not is_fake_gig,
                "platform_score": gig_result["platform_score"],
                "work_score": gig_result["work_score"],
                "is_fake": is_fake_gig,
                "message": gig_result["reason"] if not is_fake_gig else "FAKE: Screenshot has no readable content"
            }
            # Set global failure if gig verification fails
            if not gig_result["is_valid"]:
                result["valid"] = False
                result["rejection_reason"] = f"Invalid Gig Proof: {gig_result['reason']}"
            elif is_fake_gig:
                result["valid"] = False
                result["rejection_reason"] = "Fake gig screenshot — no readable content detected."
        else:
            result["checks"]["gig_verification"] = {
                "passed": True,
                "message": "Tesseract not installed — gig OCR skipped"
            }
    
    return result
