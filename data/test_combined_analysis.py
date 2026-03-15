#!/usr/bin/env python3
"""Test Combined Email + URL Analysis"""

import requests
import json

API_URL = "http://127.0.0.1:8000/analyze/combined"

test_cases = [
    {
        "name": "PayPal Phishing",
        "expected": "PHISHING",
        "subject": "URGENT: Your PayPal Account Has Been Suspended",
        "body": "Dear PayPal Member, We detected unusual activity. Click: http://paypa1-security-verify.tk/login to verify within 24 hours.",
        "urls": ["http://paypa1-security-verify.tk/login"]
    },
    {
        "name": "Bank Alert",
        "expected": "PHISHING",
        "subject": "Security Alert: Suspicious Login",
        "body": "Login from Russia detected. Enter SSN and credit card: http://chase-bank-verify.xyz/secure within 1 hour.",
        "urls": ["http://chase-bank-verify.xyz/secure-login", "http://192.168.1.100/verify"]
    },
    {
        "name": "Amazon Scam",
        "expected": "PHISHING",
        "subject": "Your Amazon Order #4782 Shipped",
        "body": "Track: http://amaz0n-tracking.net/track. Payment issue? Update: http://amazon-verify.tk/update",
        "urls": ["http://amaz0n-tracking.net/track", "http://amazon-verify.tk/update"]
    },
    {
        "name": "Legitimate Meeting",
        "expected": "SAFE",
        "subject": "Team Meeting Tomorrow",
        "body": "Hi team, meeting at 2 PM. Join Zoom: https://zoom.us/j/123456",
        "urls": ["https://zoom.us/j/123456"]
    },
    {
        "name": "IRS Refund Scam",
        "expected": "PHISHING",
        "subject": "FINAL NOTICE: Tax Refund $2,847",
        "body": "Claim: http://irs-gov-refund.xyz/claim. Enter SSN and bank details within 48 hours.",
        "urls": ["http://irs-gov-refund.xyz/claim"]
    }
]

print("="*80)
print("🧪 COMBINED ANALYSIS TEST (Email + URLs)")
print("="*80)

passed = 0
failed = 0

for i, test in enumerate(test_cases, 1):
    try:
        payload = {
            "subject": test["subject"],
            "body": test["body"],
            "urls": test["urls"]
        }
        
        response = requests.post(API_URL, json=payload, timeout=60)
        result = response.json()
        
        score = result['risk_score']
        verdict = result['verdict']
        
        # Determine if correct
        expected = test['expected']
        if expected == "PHISHING":
            correct = score >= 50
        else:
            correct = score < 50
        
        status = "✅ PASS" if correct else "❌ FAIL"
        if correct:
            passed += 1
        else:
            failed += 1
        
        print(f"\n{i}. {test['name']}")
        print(f"   Expected: {expected}")
        print(f"   Score: {score}/100")
        print(f"   Verdict: {verdict}")
        print(f"   Result: {status}")
        
        # Show component scores
        if 'details' in result and 'component_scores' in result['details']:
            print(f"   Component Analysis:")
            for comp in result['details']['component_scores']:
                print(f"     • {comp['type'].title()}: {comp['score']}/100 (weight: {comp['weight']*100}%)")
        
        # Show AI method
        if 'details' in result and 'detection_method' in result['details']:
            print(f"   AI Model: {result['details']['detection_method']}")
        
        if result['indicators']:
            print(f"   Indicators: {', '.join(result['indicators'][:3])}")
        
    except Exception as e:
        print(f"\n{i}. {test['name']}: ❌ ERROR - {str(e)}")
        failed += 1

print("\n" + "="*80)
print(f"📊 RESULTS: {passed} passed, {failed} failed")
print(f"   Accuracy: {(passed/(passed+failed)*100):.1f}%")
print("="*80)
