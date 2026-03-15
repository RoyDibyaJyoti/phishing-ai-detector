#!/usr/bin/env python3
"""Comprehensive email phishing test"""

import requests

API_URL = "http://127.0.0.1:8000/analyze/email"

test_cases = [
    {
        "name": "PayPal Suspension",
        "expected": "PHISHING",
        "subject": "URGENT: Your PayPal Account Has Been Suspended",
        "body": "We detected unusual activity. Click: http://paypa1-security-verify.tk/login to verify within 24 hours or your account will be suspended."
    },
    {
        "name": "Bank Alert",
        "expected": "PHISHING",
        "subject": "Security Alert: Suspicious Login",
        "body": "Login from Russia detected. Enter SSN and credit card: http://chase-bank-verify.xyz/secure within 1 hour."
    },
    {
        "name": "Amazon Scam",
        "expected": "PHISHING",
        "subject": "Your Amazon Order #4782 Shipped",
        "body": "Track: http://amaz0n-tracking.net/track. Payment issue? Update: http://amazon-verify.tk/update"
    },
    {
        "name": "IRS Refund",
        "expected": "PHISHING",
        "subject": "FINAL NOTICE: Tax Refund $2,847",
        "body": "Claim: http://irs-gov-refund.xyz/claim. Enter SSN and bank details within 48 hours."
    },
    {
        "name": "Netflix Cancelled",
        "expected": "PHISHING",
        "subject": "URGENT: Netflix Subscription Cancelled",
        "body": "Update payment: http://netfliix-billing.tk/update or account cancelled in 24 hours."
    },
    {
        "name": "Team Meeting",
        "expected": "SAFE",
        "subject": "Team Meeting Tomorrow",
        "body": "Hi team, meeting at 2 PM in Conference Room B. Bring laptops. Thanks, Sarah"
    },
    {
        "name": "Newsletter",
        "expected": "SAFE",
        "subject": "Weekly Tech News",
        "body": "Top stories this week: AI breakthrough, Apple event, tech stocks. Read more at our website."
    }
]

print("="*80)
print("🧪 COMPREHENSIVE EMAIL PHISHING TEST")
print("="*80)

passed = 0
failed = 0

for i, test in enumerate(test_cases, 1):
    try:
        response = requests.post(
            API_URL,
            json={"subject": test["subject"], "body": test["body"]},
            timeout=60
        )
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
        
        if result['indicators']:
            print(f"   Indicators: {', '.join(result['indicators'][:3])}")
        
    except Exception as e:
        print(f"\n{i}. {test['name']}: ❌ ERROR - {str(e)}")
        failed += 1

print("\n" + "="*80)
print(f"📊 RESULTS: {passed} passed, {failed} failed")
print(f"   Accuracy: {(passed/(passed+failed)*100):.1f}%")
print("="*80)
