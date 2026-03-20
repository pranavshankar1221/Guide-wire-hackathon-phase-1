let USER_ID = localStorage.getItem('USER_ID');

if (!USER_ID && window.location.pathname === '/dashboard') {
    window.location.href = '/login';
}

function logout() {
    localStorage.removeItem('USER_ID');
    window.location.href = '/login';
}

function fetchDashboard() {
    fetch(`/api/dashboard/user/${USER_ID}`)
    .then(res => {
        if(res.status === 404) {
            logout();
            return null;
        }
        return res.json();
    })
    .then(data => {
        if (!data || !data.success) return;
        
        const user = data.user;
        document.getElementById('profile-details').style.display = 'block';
        
        document.getElementById('header-name').innerText = user.name.split(' ')[0] + " (User Network)";
        document.getElementById('header-wallet').innerText = user.wallet;
        
        const statusEl = document.getElementById('header-status');
        statusEl.innerText = user.status.replace('_', ' ').toUpperCase();
        statusEl.className = `badge`;
        if(user.status === 'verified') statusEl.classList.add('badge-verified');
        else if(user.status === 'pending_verification') statusEl.classList.add('badge-pending');
        else if(user.status === 'rejected') statusEl.classList.add('badge-rejected');
        else statusEl.classList.add('badge-pending');

        document.getElementById('u-name').innerText = user.name;
        document.getElementById('u-location').innerText = user.location;
        document.getElementById('u-shift').innerText = user.working_hours;
        document.getElementById('u-risk-score').innerText = user.risk_score;
        document.getElementById('u-risk-level').innerText = user.risk_level;
        
        const riskBadge = document.getElementById('u-risk-level');
        if(user.risk_level === 'High') { riskBadge.style.backgroundColor = 'rgba(239, 68, 68, 0.2)'; riskBadge.style.color = 'var(--danger)'; }
        else if(user.risk_level === 'Medium') { riskBadge.style.backgroundColor = 'rgba(245, 158, 11, 0.2)'; riskBadge.style.color = 'var(--warning)'; }
        else { riskBadge.style.backgroundColor = 'rgba(16, 185, 129, 0.2)'; riskBadge.style.color = 'var(--success)'; }
        
        document.getElementById('u-premium').innerText = user.premium;
        
        const uploadBox = document.getElementById('upload-box');
        const uploadStatus = document.getElementById('upload-status');
        const accountBox = document.getElementById('account-box');
        const buyBtn = document.getElementById('buy-policy-btn');
        
        if (user.status === 'verified') {
            uploadBox.style.display = 'none';
            
            if (!user.account_linked) {
                accountBox.style.display = 'block';
                buyBtn.style.display = 'none';
            } else {
                accountBox.style.display = 'none';
                buyBtn.style.display = 'block';
                buyBtn.disabled = data.policies.length > 0;
                if (data.policies.length > 0) buyBtn.innerText = "Covered ✅";
            }
        } else if (user.status === 'pending_verification') {
            uploadBox.style.display = 'flex';
            document.getElementById('upload-form').style.display = 'none';
            uploadStatus.style.display = 'block';
            uploadStatus.innerText = "Document under review by Admin nodes...";
            uploadStatus.style.color = 'var(--warning)';
            accountBox.style.display = 'none';
            buyBtn.style.display = 'none';
        } else if (user.status === 'rejected') {
            uploadBox.style.display = 'flex';
            document.getElementById('upload-form').style.display = 'block';
            uploadStatus.style.display = 'block';
            uploadStatus.innerText = "Document Rejected. Please ensure photo is clear and re-upload.";
            uploadStatus.style.color = 'var(--danger)';
            accountBox.style.display = 'none';
            buyBtn.style.display = 'none';
        } else {
            uploadBox.style.display = 'flex';
            document.getElementById('upload-form').style.display = 'block';
            uploadStatus.style.display = 'none';
            accountBox.style.display = 'none';
            buyBtn.style.display = 'none';
        }

        const policyContainer = document.getElementById('policy-details');
        if (data.policies.length > 0) {
            const p = data.policies[data.policies.length - 1];
            policyContainer.innerHTML = `
                <div class="policy-display" style="color: var(--secondary); border: 2px solid var(--success); background: #f0fdf4; border-radius: 20px; padding: 24px;">
                    <h3 style="color: var(--success); margin-bottom: 20px; font-weight: 800;">Active Risk Contract ✅</h3>
                    <div style="display:flex; justify-content: space-between; margin-bottom: 12px; border-bottom: 1px solid rgba(0,0,0,0.05); padding-bottom: 8px;">
                        <span style="font-weight: 600;">Lock Premium:</span> <strong style="color: var(--secondary);">₹${p.premium} / wk</strong>
                    </div>
                    <div style="display:flex; justify-content: space-between; margin-bottom: 12px; border-bottom: 1px solid rgba(0,0,0,0.05); padding-bottom: 8px;">
                        <span style="font-weight: 600;">Payout Condition:</span> <strong style="color: var(--secondary);">₹${p.coverage_amount} (Income Guard)</strong>
                    </div>
                    <div style="display:flex; justify-content: space-between; margin-bottom: 12px; border-bottom: 1px solid rgba(0,0,0,0.05); padding-bottom: 8px;">
                        <span style="font-weight: 600;">Disbursements to:</span> <strong style="color: var(--primary);">${user.upi_id || 'Self Account'}</strong>
                    </div>
                    <div style="display:flex; justify-content: space-between; padding-top: 4px;">
                        <span style="font-weight: 600;">Network Valid Till:</span> <strong style="color: var(--secondary);">${new Date(p.end_time).toLocaleDateString()}</strong>
                    </div>
                </div>
            `;
        }

        const claimsBody = document.getElementById('claims-body');
        if (data.claims.length > 0) {
            claimsBody.innerHTML = '';
            data.claims.sort((a,b) => new Date(b.timestamp) - new Date(a.timestamp)).forEach(c => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><span style="font-family: monospace; color: var(--accent);">0x...${c.id.substring(0,8)}</span></td>
                    <td>${new Date(c.timestamp).toLocaleTimeString()}</td>
                    <td><span style="background: rgba(239, 68, 68, 0.2); padding: 5px 10px; border-radius: 6px; border: 1px solid var(--danger); font-size: 0.8rem; font-weight: 600;">${c.reason}</span></td>
                    <td><strong style="color: var(--success); font-size: 1.1rem;">₹${c.amount}</strong></td>
                    <td><span class="badge ${c.status === 'Sent to Unlinked Account' ? 'badge-pending' : 'badge-verified'}">${c.status}</span></td>
                `;
                claimsBody.appendChild(tr);
            });
        }
    });
}

function uploadProof(e) {
    e.preventDefault();
    const fileInput = document.getElementById('proof-file');
    const selfieInput = document.getElementById('selfie-file');
    const gigInput = document.getElementById('gig-file');
    
    if(fileInput.files.length === 0) return alert("Select an image first!");
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    
    if (selfieInput.files.length > 0) {
        formData.append('selfie', selfieInput.files[0]);
    }
    if (gigInput.files.length > 0) {
        formData.append('gig', gigInput.files[0]);
    }
    
    const btn = e.target.querySelector('button');
    const originalText = btn.innerText;
    btn.innerText = "🔍 Running AI Verification Pipeline...";
    btn.disabled = true;
    
    fetch(`/api/upload_proof/${USER_ID}`, {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        btn.innerText = originalText;
        btn.disabled = false;
        
        // Build detailed validation message
        let msg = data.message + "\n\n";
        if (data.validation_report && data.validation_report.checks) {
            msg += "━━━ AI Verification Report ━━━\n";
            const checks = data.validation_report.checks;
            
            if (checks.duplicate_detection) {
                const dc = checks.duplicate_detection;
                msg += `🔗 Duplicate Check: ${dc.passed ? '✅ PASSED' : '❌ FAILED'}\n   ${dc.message}\n`;
            }
            if (checks.ai_detection) {
                const ai = checks.ai_detection;
                msg += `🤖 AI Detection: ${ai.passed ? '✅ PASSED' : '❌ FAILED'}\n   ${ai.summary}\n`;
                if (ai.flags && ai.flags.length > 0) {
                    ai.flags.forEach(f => { msg += `   ⚠ ${f}\n`; });
                }
                msg += `   Confidence: ${(ai.confidence * 100).toFixed(0)}% | Risk: ${ai.risk_score}/100\n`;
            }
            if (checks.face_matching) {
                const fm = checks.face_matching;
                msg += `🤳 Face Match: ${fm.passed ? '✅ PASSED' : '❌ FAILED'}\n   ${fm.message} (${(fm.confidence * 100).toFixed(0)}%)\n`;
            }
            if (checks.ocr_id_validation) {
                const ocr = checks.ocr_id_validation;
                msg += `📄 ID Verification: ${ocr.passed ? '✅ PASSED' : '⚠ WARNING'}\n   ${ocr.message}\n`;
            }
            if (checks.gig_verification) {
                const gig = checks.gig_verification;
                msg += `📱 Gig Validation: ${gig.passed ? '✅ PASSED' : '❌ FAILED'}\n   ${gig.message}\n`;
            }
            if (checks.file_type) {
                const ft = checks.file_type;
                msg += `📁 File Type: ${ft.passed ? '✅ PASSED' : '❌ FAILED'}\n   ${ft.message}\n`;
            }
            if (checks.file_size) {
                const fs = checks.file_size;
                msg += `📏 File Size: ${fs.passed ? '✅ PASSED' : '❌ FAILED'}\n   ${fs.message}\n`;
            }
        }
        
        // Update the Report UI with the full detailed message
        const statusEl = document.getElementById('upload-status');
        statusEl.style.display = 'block';
        statusEl.style.whiteSpace = 'pre-wrap';
        statusEl.innerText = msg;
        
        if (data.success) {
            statusEl.style.color = 'var(--success)';
            statusEl.style.background = '#f0fdf4';
            statusEl.style.borderColor = '#bbf7d0';
        } else {
            statusEl.style.color = 'var(--danger)';
            statusEl.style.background = '#fef2f2';
            statusEl.style.borderColor = '#fecaca';
        }
        
        console.log("AI Verification Report:", msg);
        fetchDashboard();
    })
    .catch(err => {
        btn.innerText = originalText;
        btn.disabled = false;
        console.error("Pipeline Error:", err);
        const statusEl = document.getElementById('upload-status');
        statusEl.style.display = 'block';
        statusEl.innerText = "🚨 AI Pipeline Error. Check terminal logs.";
        statusEl.style.color = 'var(--danger)';
    });
}

function linkAccount(e) {
    e.preventDefault();
    const upiId = document.getElementById('upi-id').value;
    const btn = e.target.querySelector('button');
    btn.innerText = "Authenticating Bank Router...";
    btn.disabled = true;
    
    fetch(`/api/link_account/${USER_ID}`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({upi_id: upiId})
    })
    .then(res => res.json())
    .then(data => {
        btn.innerText = "Verify & Link Account";
        btn.disabled = false;
        if(data.success) {
            fetchDashboard();
        } else {
            alert(data.message);
        }
    })
}

function buyPolicy() {
    const userId = localStorage.getItem('USER_ID');
    const premium = document.getElementById('u-premium').innerText;
    document.getElementById('modal-amount').innerText = premium;
    document.getElementById('payment-modal').style.display = 'flex';
}

function closePayment() {
    document.getElementById('payment-modal').style.display = 'none';
    const payBtn = document.getElementById('pay-now-btn');
    payBtn.innerText = 'Complete Secure Payment →';
    payBtn.disabled = false;
}

function processDemoPayment() {
    const payBtn = document.getElementById('pay-now-btn');
    payBtn.innerText = '🛡️ Processing Secure Node...';
    payBtn.disabled = true;

    // Simulate Payment Delay
    setTimeout(() => {
        payBtn.innerText = '✅ Payment Verified!';
        setTimeout(finalizePolicyActivation, 800);
    }, 2000);
}

function finalizePolicyActivation() {
    const userId = localStorage.getItem('USER_ID');
    fetch(`/api/policy/create/${userId}`, { method: 'POST' })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            closePayment();
            alert("✅ SUCCESS: Your Weekly Protection is now LIVE!");
            fetchDashboard();
        } else {
            alert("Error: " + data.message);
            closePayment();
        }
    });
}

function simulateRain() {
    fetch('/api/simulate_rain', { method: 'POST' })
    .then(res => res.json())
    .then(data => {
        const overlay = document.createElement('div');
        overlay.style.position = 'fixed'; overlay.style.top = 0; overlay.style.left = 0;
        overlay.style.width = '100vw'; overlay.style.height = '100vh';
        overlay.style.backgroundColor = 'rgba(255,255,255,0.7)';
        overlay.style.zIndex = 9999; overlay.style.pointerEvents = 'none';
        overlay.style.transition = 'opacity 0.2s';
        document.body.appendChild(overlay);
        setTimeout(() => overlay.style.opacity = '0', 200);
        setTimeout(() => overlay.remove(), 400);
    });
}

if(window.location.pathname === '/dashboard') {
    setInterval(fetchDashboard, 3000);
    fetchDashboard();
}
