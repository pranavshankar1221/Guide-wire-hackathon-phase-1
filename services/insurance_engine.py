import uuid
import datetime
from models.db import users, policies, claims, settings
from services.weather_api import get_current_conditions
from services.ai_scoring import detect_fraud

def create_policy(user_id):
    user = users.get(user_id)
    if not user:
        return None, "User not found"
        
    if user['status'] != 'verified':
        return None, "User not verified yet. Try again later."
        
    if not user.get('account_linked', False):
        return None, "Please link a Bank Account/UPI ID before buying a policy."
        
    for p in policies.values():
        if p['user_id'] == user_id and p['status'] == 'active':
            return None, "User already has an active policy"
        
    policy_id = str(uuid.uuid4())
    start_time = datetime.datetime.now()
    end_time = start_time + datetime.timedelta(days=7)
    
    policy = {
        "id": policy_id,
        "user_id": user_id,
        "premium": user['premium'],
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "status": "active",
        "coverage_amount": settings['coverage_amount'],
        "cycle": settings['billing_cycle']
    }
    
    policies[policy_id] = policy
    return policy, "Policy created for 7 days."

def check_triggers():
    for policy_id, policy in policies.items():
        if policy['status'] != 'active':
            continue
            
        user = users.get(policy['user_id'])
        if not user:
            continue
            
        user_recent_claims = sorted([c for c in claims.values() if c['policy_id'] == policy_id], key=lambda x: x['timestamp'])
        simulated_gps_location = user['location'] 
        
        is_fraud, fraud_reason = detect_fraud(user, simulated_gps_location, policy, user_recent_claims)
        if is_fraud:
            continue
            
        conditions = get_current_conditions(user['location'])
        triggered = False
        reason = ""
        
        if conditions['rain_mm'] > 80:
            triggered = True
            reason = f"Torrential Rain Trigger ({conditions['rain_mm']}mm)"
        elif conditions['aqi'] > 300:
            triggered = True
            reason = f"Severe Toxic Air Trigger ({conditions['aqi']} points)"
        elif conditions['curfew_active']:
            triggered = True
            reason = "State Night Curfew Imposed Trigger"
            
        if triggered:
            claim_id = str(uuid.uuid4())
            # Directly routing to linked UPI instead of isolated system wallet
            target_upi = user.get('upi_id', 'Unlinked Account')
            
            claims[claim_id] = {
                "id": claim_id,
                "policy_id": policy_id,
                "user_id": user['id'],
                "amount": policy['coverage_amount'],
                "reason": reason,
                "status": f"Sent to {target_upi}",
                "timestamp": datetime.datetime.now().isoformat()
            }
            user['wallet'] += policy['coverage_amount']
