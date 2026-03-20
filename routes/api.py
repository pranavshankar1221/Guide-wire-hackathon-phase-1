from flask import Blueprint, request, jsonify, current_app
import uuid
import threading
import time
import os
from werkzeug.utils import secure_filename
from models.db import users, policies, claims
from services.ai_scoring import calculate_risk_score
from services.insurance_engine import create_policy
from services.weather_api import get_current_conditions
from services.id_validator import validate_id_proof

api = Blueprint('api', __name__)

@api.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    for u in users.values():
        if u['username'] == username:
            return jsonify({"success": False, "message": "Username exists"}), 400
            
    user_id = str(uuid.uuid4())
    
    # Auto settings for simplified registration
    display_name = data.get('name') or username
    city = data.get('city') or "Default City"
    work_type = data.get('work_type') or "Gig Services"
    working_hours = data.get('working_hours') or "Auto"

    risk_info = calculate_risk_score(city, work_type, working_hours)
    
    users[user_id] = {
        "id": user_id,
        "username": username,
        "password": password,
        "name": display_name,
        "location": city,
        "work_type": work_type,
        "working_hours": working_hours,
        "status": "pending",
        "wallet": 0,
        "risk_score": risk_info['score'],
        "premium": risk_info['premium_amount'],
        "risk_level": risk_info['risk_level'],
        "proof_url": None,
        "account_linked": False,
        "upi_id": None
    }
    
    return jsonify({"success": True, "user_id": user_id, "user": users[user_id]})

@api.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    for u in users.values():
        if u['username'] == username and u['password'] == password:
            return jsonify({"success": True, "user_id": u['id'], "user": u})
            
    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@api.route('/upload_proof/<user_id>', methods=['POST'])
def upload_proof(user_id):
    if user_id not in users:
        return jsonify({"success": False, "message": "User not found"}), 404
        
    if 'file' not in request.files:
        return jsonify({"success": False, "message": "No file part"}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "message": "No selected file"}), 400
        
    if file:
        filename = secure_filename(file.filename)
        save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f"{user_id}_{filename}")
        file.save(save_path)
        
        # Save optional additional files (selfie & gig screenshot)
        selfie_path = None
        gig_path = None
        
        if 'selfie' in request.files and request.files['selfie'].filename:
            selfie_file = request.files['selfie']
            selfie_name = secure_filename(selfie_file.filename)
            selfie_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f"{user_id}_selfie_{selfie_name}")
            selfie_file.save(selfie_path)
        
        if 'gig' in request.files and request.files['gig'].filename:
            gig_file = request.files['gig']
            gig_name = secure_filename(gig_file.filename)
            gig_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f"{user_id}_gig_{gig_name}")
            gig_file.save(gig_path)
        
        # ===== FULL AI VERIFICATION PIPELINE =====
        validation = validate_id_proof(save_path, user_id, selfie_path=selfie_path, gig_path=gig_path)
        
        # Always set status to pending_verification so Admin can decide, 
        # but store the AI validation result.
        users[user_id]['proof_url'] = f"/static/uploads/{user_id}_{filename}"
        users[user_id]['status'] = "pending_verification"
        users[user_id]['validation_report'] = validation
        
        msg = "✅ Document submitted! Admin review required." if not validation["valid"] else "✅ Verification checks passed. Waiting for final admin approval."
        
        return jsonify({
            "success": True, 
            "message": msg,
            "validation_report": {
                "valid": validation["valid"],
                "checks": validation["checks"]
            }
        })

@api.route('/verify/<user_id>', methods=['POST'])
def verify_user(user_id):
    data = request.json or {}
    action = data.get('action', 'approve')
    
    if user_id in users:
        if action == 'approve':
            users[user_id]['status'] = 'verified'
            msg = "User verified successfully."
        else:
            users[user_id]['status'] = 'rejected'
            users[user_id]['proof_url'] = None
            msg = "User proof rejected."
            
        return jsonify({"success": True, "message": msg})
    return jsonify({"success": False, "message": "User not found."}), 404

@api.route('/link_account/<user_id>', methods=['POST'])
def link_account(user_id):
    if user_id not in users:
        return jsonify({"success": False, "message": "User not found"}), 404
        
    data = request.json
    upi_id = data.get('upi_id')
    if not upi_id:
        return jsonify({"success": False, "message": "UPI ID or Bank Details required to link."}), 400
        
    users[user_id]['upi_id'] = upi_id
    users[user_id]['account_linked'] = True
    return jsonify({"success": True, "message": f"Account securely linked to {upi_id}!"})

@api.route('/policy/create/<user_id>', methods=['POST'])
def buy_policy(user_id):
    policy, msg = create_policy(user_id)
    if policy:
        return jsonify({"success": True, "policy": policy})
    return jsonify({"success": False, "message": msg}), 400

@api.route('/simulate_rain', methods=['POST'])
def simulate_rain():
    get_current_conditions.simulate_rain = True
    def reset_rain():
        time.sleep(10)
        get_current_conditions.simulate_rain = False
        
    threading.Thread(target=reset_rain).start()
    return jsonify({"success": True, "message": "Simulating heavy rain. Wait a few seconds."})

@api.route('/dashboard/user/<user_id>', methods=['GET'])
def user_dashboard(user_id):
    user = users.get(user_id)
    if not user:
        return jsonify({"success": False}), 404
        
    user_policies = [p for p in policies.values() if p['user_id'] == user_id]
    user_claims = [c for c in claims.values() if c['user_id'] == user_id]
    
    return jsonify({
        "success": True,
        "user": user,
        "policies": user_policies,
        "claims": user_claims
    })

@api.route('/config', methods=['GET', 'POST'])
def handle_config():
    from models.db import settings
    if request.method == 'POST':
        data = request.json
        if 'coverage_amount' in data:
            settings['coverage_amount'] = int(data['coverage_amount'])
        if 'billing_cycle' in data:
            settings['billing_cycle'] = data['billing_cycle']
        return jsonify({"success": True, "settings": settings})
    return jsonify({"success": True, "settings": settings})

@api.route('/manual_trigger', methods=['POST'])
def manual_trigger():
    from services.insurance_engine import check_triggers
    check_triggers()
    return jsonify({"success": True, "message": "Oracle scan triggered manually!"})

@api.route('/dashboard/admin', methods=['GET'])
def admin_dashboard():
    from models.db import settings
    return jsonify({
        "success": True,
        "total_users": len(users),
        "total_policies": len(policies),
        "total_claims": len(claims),
        "users": list(users.values()),
        "claims": list(claims.values()),
        "settings": settings
    })
