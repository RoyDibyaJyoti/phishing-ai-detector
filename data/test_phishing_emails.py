#!/usr/bin/env python3
"""Batch test phishing emails"""

import requests

API_URL = "http://127.0.0.1:8000/analyze/email"

test_emails = [
    {
        "name": "PayPal Phishing",
        "subject": "URGENT: Your PayPal Account Has Been Limited",
        "body": "Dear PayPal Member, We have detected unusual activity on your account. Please click: http://paypa1-security-verify.tk/login to verify within 24 hours."
    },
    {
        "name": "Bank Alert",
        "subject": "Security Alert: Suspicious Login Detected",
        "body": "We noticed a login from Russia. Click here: http://chase-bank-verify.xyz/secure-login to enter your SSN and credit card."
    },
    {
        "name": "Legitimate",
        "subject": "Team Meeting Tomorrow",
        "body": "Hi team, meeting tomorrow at 2 PM in Conference Room B. Thanks, Sarah"
    }
]

print("🧪 Testing Phishing Detection System\n")
print("="*60)

for email in test_emails:
    response = requests.post(API_URL, json={
        "subject": email["subject"],
        "body": email["body"]
    })
    
    result = response.json()
    
    print(f"\n📧 Test: {email['name']}")
    print(f"   Score: {result['risk_score']}/100")
    print(f"   Verdict: {result['verdict']}")
    print(f"   Indicators: {', '.join(result['indicators'][:3])}")
    print("-"*60)

print("\n✅ Testing complete!")
