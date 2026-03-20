# GigSecure AI  
### AI-Powered Parametric Insurance Platform for India’s Gig Economy

---

## Overview

GigSecure AI is a parametric insurance platform designed for the high-risk and highly volatile gig economy. It provides instant financial protection to gig workers by leveraging artificial intelligence, real-time environmental data, and automated payout mechanisms.

Unlike traditional insurance systems that require manual claim filing and long processing times, GigSecure AI uses AI-driven decision systems and real-world data triggers to automatically detect income disruptions and execute payouts without human intervention.

---

## Problem Statement

Gig workers such as delivery partners and ride-sharing drivers depend on daily or weekly earnings. External disruptions like heavy rainfall, poor air quality, or government restrictions can prevent them from working, leading to immediate income loss.

Traditional insurance systems are not suitable for this segment due to:

- Complex claim processes
- Delayed settlements
- Lack of short-term coverage options
- Inflexible pricing models

---

## Solution

GigSecure AI introduces a parametric insurance model where payouts are triggered automatically based on predefined real-world conditions. The system combines AI risk assessment, automated monitoring, and fraud detection to deliver a seamless and transparent insurance experience.

---

## Core Platform Features

### 1. AI-Powered Dynamic Risk Scoring

- Evaluates worker risk during registration
- Considers:
  - Location (e.g., Mumbai, Chennai)
  - Work shift (Day / Night / Flexible)
- Generates:
  - Risk Score (0–100)
  - Risk Level (Low / Medium / High)
- Automatically determines weekly premium based on risk

---

### 2. Parametric Payout Engine (Oracle System)

- Monitors real-world conditions using external data sources
- Trigger-based payouts:
  - Heavy rainfall
  - High AQI levels
  - Government restrictions
- Fully automated process:
  - No claim filing required
  - Instant payout execution

---

### 3. Multi-Proof AI Verification Pipeline

Ensures only genuine gig workers are onboarded.

#### Document Validation (OCR)
- Extracts and validates Aadhaar or Driving License data

#### Face Matching
- Compares user selfie with ID proof

#### Platform Proof Verification
- Analyzes uploaded screenshots from:
  - Swiggy
  - Zomato
  - Uber
  - Other gig platforms

#### Fake Image Detection
- Detects synthetic or manipulated images
- Prevents fraud using image analysis

---

### 4. Admin Control Panel

Centralized system control and monitoring.

- AI-generated flags for verification issues:
  - GIG: Weak platform proof
  - DOC: Invalid document
- Configurable parameters:
  - Coverage amount (e.g., ₹1000 to ₹1500)
  - Billing cycle (Weekly / Daily)
- Real-time system monitoring and adjustments

---

## Technical Stack

### Backend

- Python 3.x  
- Flask (REST API framework)  
- APScheduler (background job scheduler for real-time monitoring)  

---

### Frontend

- Vanilla JavaScript (ES6+)  
- HTML5  
- CSS3 (Grid, Flexbox)  

Design Features:
- Glassmorphism UI
- Responsive layout
- Real-time dashboard updates
- Animated risk indicators and payout logs

---

### Data & System Design

- In-memory database for fast processing
- Smart routing system for payout handling
- Integration-ready architecture for:
  - Weather APIs
  - AQI APIs
  - Traffic data (simulated or real)

---

## Operational Workflow

1. User Registration  
   - Worker provides location and shift details  

2. AI Verification  
   - Identity and gig status validated through AI pipeline  

3. Risk Assessment  
   - AI calculates risk score and assigns premium  

4. Policy Activation  
   - Worker activates weekly insurance plan  

5. Continuous Monitoring  
   - Oracle system tracks environmental conditions  

6. Automatic Trigger  
   - Disruption detected (rain, AQI, etc.)  

7. Instant Payout  
   - Claim generated automatically  
   - Payment routed to user account  

---

## Key Highlights

- Fully automated claim system  
- Weekly pricing aligned with gig economy  
- AI-based fraud detection  
- Real-time environmental monitoring  
- Multi-persona support (delivery, ride-sharing, freelance workers)  

---

## Constraints Followed

- No coverage for health, life, accidents, or vehicle repair  
- Only income loss protection  
- Weekly pricing model implemented  
- Parametric trigger-based payouts  

---

## Future Enhancements

- Integration with real gig platforms  
- Blockchain-based transparency  
- Advanced deep learning fraud detection  
- Mobile application deployment  
- IoT-based real-time tracking  

---

## Demo

- Demo Link: [Add your deployed link here]  
- Video Demo: [Add your YouTube link here]  

---

## Team

Team Name: Trail Hunters

Members:  
- Pranav shankar D 
- Vinish Raghav K.E 
- Surya R 
- shanmugaraj R
- Srinisanth R.J 

---

## Conclusion

GigSecure AI redefines insurance for gig workers by combining artificial intelligence, real-time data, and automated decision systems. It delivers fast, transparent, and accessible financial protection tailored to the modern gig economy.