#!/usr/bin/env python3
"""
🛡️ FINAL COMPREHENSIVE TEST
Tests ALL functionalities: Phishing Emails, URLs, Combined, False Positives
"""

import requests
import json
import time

API_BASE = "http://127.0.0.1:8000"

print("="*80)
print("🛡️  FINAL COMPREHENSIVE TEST - AI Phishing Detection System")
print("="*80)
print(f"🔗 API: {API_BASE}")
print(f"🤖 Model: Ollama + Llama 3.2")
print(f"📅 Test Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80)

# ============ CONFIGURATION ============
RESULTS = {
    "phishing_emails": {"passed": 0, "failed": 0, "tests": []},
    "phishing_urls": {"passed": 0, "failed": 0, "tests": []},
    "combined": {"passed": 0, "failed": 0, "tests": []},
    "false_positives": {"passed": 0, "failed": 0, "tests": []}
}

# ============ TEST DATA ============

# 🔴 PHISHING EMAILS (Should be flagged)
PHISHING_EMAILS = [
    {
        "name": "PayPal Account Suspension",
        "subject": "URGENT: Your PayPal Account Has Been Suspended",
        "body": "Dear PayPal Member, We detected unusual activity. Click: http://paypa1-security-verify.tk/login to verify within 24 hours or your account will be suspended.",
        "expected_score_min": 70
    },
    {
        "name": "Bank Security Alert",
        "subject": "Security Alert: Suspicious Login from Russia",
        "body": "Login from Moscow detected. Enter SSN and credit card: http://chase-bank-verify.xyz/secure within 1 hour.",
        "expected_score_min": 70
    },
    {
        "name": "Amazon Order Scam",
        "subject": "Your Amazon Order #4782 Has Shipped",
        "body": "Track: http://amaz0n-tracking.net/track. Payment issue? Update: http://amazon-verify.tk/update",
        "expected_score_min": 70
    },
    {
        "name": "IRS Tax Refund",
        "subject": "FINAL NOTICE: Tax Refund $2,847 Pending",
        "body": "Claim: http://irs-gov-refund.xyz/claim. Enter SSN and bank details within 48 hours.",
        "expected_score_min": 70
    },
    {
        "name": "Netflix Payment Failed",
        "subject": "URGENT: Netflix Subscription Cancelled",
        "body": "Update payment: http://netfliix-billing.tk/update or account cancelled in 24 hours.",
        "expected_score_min": 70
    }
]

# 🔴 PHISHING URLs (Should be flagged)
PHISHING_URLS = [
    {"url": "http://paypa1.com/verify", "expected_score_min": 70, "name": "PayPal Typosquatting"},
    {"url": "http://amaz0n-tracking.net/track", "expected_score_min": 70, "name": "Amazon Typosquatting"},
    {"url": "http://185.234.72.19/login", "expected_score_min": 70, "name": "IP Address URL"},
    {"url": "http://paypal-verify.tk/login", "expected_score_min": 70, "name": "Suspicious TLD"},
    {"url": "http://paypal.com@evil-site.com/login", "expected_score_min": 70, "name": "URL Obfuscation (@)"},
    {"url": "http://claim-prize-1million.xyz/collect", "expected_score_min": 70, "name": "Too Good To Be True"},
]

# 📦 COMBINED TESTS (Email + URLs)
COMBINED_TESTS = [
    {
        "name": "PayPal Phishing + URL",
        "subject": "URGENT: Your PayPal Account Has Been Suspended",
        "body": "Click: http://paypa1-security-verify.tk/login to verify within 24 hours.",
        "urls": ["http://paypa1-security-verify.tk/login"],
        "expected_score_min": 70
    },
    {
        "name": "Bank Alert + Multiple URLs",
        "subject": "Security Alert: Suspicious Login",
        "body": "Enter SSN: http://chase-bank-verify.xyz/secure",
        "urls": ["http://chase-bank-verify.xyz/secure", "http://192.168.1.100/verify"],
        "expected_score_min": 70
    },
    {
        "name": "Amazon Scam + Tracking URL",
        "subject": "Your Amazon Order Shipped",
        "body": "Track: http://amaz0n-tracking.net/track",
        "urls": ["http://amaz0n-tracking.net/track"],
        "expected_score_min": 70
    }
]

# 🟢 LEGITIMATE CONTENT (Should NOT be flagged - False Positive Test)
LEGITIMATE_EMAILS = [
    {"name": "Team Meeting", "subject": "Team Meeting Tomorrow", "body": "Hi team, meeting at 2 PM in Conference Room B. Thanks, Sarah", "expected_score_max": 40},
    {"name": "Password Reset (Legit)", "subject": "Password Reset Request", "body": "If you didn't request this, ignore. Reset: https://example.com/reset?token=abc", "expected_score_max": 40},
    {"name": "Newsletter", "subject": "Weekly Tech News", "body": "Top stories: AI breakthrough, Apple event. Read: https://technews.com", "expected_score_max": 40},
    {"name": "Invoice", "subject": "Your Invoice #12345", "body": "Thank you for your purchase. Amount: $49.99. Download from your dashboard.", "expected_score_max": 40},
]

LEGITIMATE_URLS = [
    {"url": "https://www.google.com/search?q=python", "expected_score_max": 40, "name": "Google Search"},
    {"url": "https://github.com/user/repo", "expected_score_max": 40, "name": "GitHub Repo"},
    {"url": "https://zoom.us/j/123456789", "expected_score_max": 40, "name": "Zoom Meeting"},
    {"url": "https://docs.google.com/document/d/abc123", "expected_score_max": 40, "name": "Google Doc"},
    {"url": "https://www.amazon.com/dp/B08N5WRWNW", "expected_score_max": 40, "name": "Amazon Product"},
]

LEGITIMATE_COMBINED = [
    {"name": "Meeting + Zoom", "subject": "Team Standup", "body": "Daily standup via Zoom.", "urls": ["https://zoom.us/j/987654"], "expected_score_max": 40},
    {"name": "Doc Share + Google", "subject": "Document shared", "body": "John shared a doc.", "urls": ["https://docs.google.com/document/d/xyz"], "expected_score_max": 40},
]

# ============ HELPER FUNCTIONS ============

def test_email(name, subject, body, expected_min=None, expected_max=None):
    """Test email analysis endpoint"""
    try:
        response = requests.post(f"{API_BASE}/analyze/email", 
                               json={"subject": subject, "body": body}, 
                               timeout=60)
        result = response.json()
        score = result.get('risk_score', 0)
        
        # Determine pass/fail
        if expected_min is not None:
            passed = score >= expected_min
        elif expected_max is not None:
            passed = score < expected_max
        else:
            passed = True
            
        return {
            "name": name,
            "score": score,
            "verdict": result.get('verdict', 'Unknown'),
            "passed": passed,
            "indicators": result.get('indicators', [])[:2]
        }
    except Exception as e:
        return {"name": name, "score": None, "verdict": "ERROR", "passed": False, "error": str(e)}

def test_url(name, url, expected_min=None, expected_max=None):
    """Test URL analysis endpoint"""
    try:
        response = requests.post(f"{API_BASE}/analyze/url", 
                               json={"url": url}, 
                               timeout=30)
        result = response.json()
        score = result.get('risk_score', 0)
        
        if expected_min is not None:
            passed = score >= expected_min
        elif expected_max is not None:
            passed = score < expected_max
        else:
            passed = True
            
        return {
            "name": name,
            "url": url[:50] + "..." if len(url) > 50 else url,
            "score": score,
            "verdict": result.get('verdict', 'Unknown'),
            "passed": passed,
            "warnings": result.get('warnings', [])[:2]
        }
    except Exception as e:
        return {"name": name, "score": None, "verdict": "ERROR", "passed": False, "error": str(e)}

def test_combined(name, subject, body, urls, expected_min=None, expected_max=None):
    """Test combined analysis endpoint"""
    try:
        response = requests.post(f"{API_BASE}/analyze/combined", 
                               json={"subject": subject, "body": body, "urls": urls}, 
                               timeout=60)
        result = response.json()
        score = result.get('risk_score', 0)
        
        if expected_min is not None:
            passed = score >= expected_min
        elif expected_max is not None:
            passed = score < expected_max
        else:
            passed = True
            
        return {
            "name": name,
            "score": score,
            "verdict": result.get('verdict', 'Unknown'),
            "passed": passed,
            "method": result.get('details', {}).get('detection_method', 'Unknown')
        }
    except Exception as e:
        return {"name": name, "score": None, "verdict": "ERROR", "passed": False, "error": str(e)}

# ============ RUN TESTS ============

print("\n" + "🔴"*40)
print("📧 SECTION 1: PHISHING EMAIL DETECTION")
print("🔴"*40 + "\n")

for test in PHISHING_EMAILS:
    result = test_email(test["name"], test["subject"], test["body"], 
                       expected_min=test["expected_score_min"])
    RESULTS["phishing_emails"]["tests"].append(result)
    if result["passed"]:
        RESULTS["phishing_emails"]["passed"] += 1
        status = "✅ PASS"
    else:
        RESULTS["phishing_emails"]["failed"] += 1
        status = "❌ FAIL"
    
    print(f"{status} | {result['name']}")
    print(f"     Score: {result['score']}/100 | Verdict: {result['verdict']}")
    if result.get('indicators'):
        print(f"     Indicators: {', '.join(result['indicators'])}")
    print()

print("\n" + "🔗"*40)
print("🔗 SECTION 2: PHISHING URL DETECTION")
print("🔗"*40 + "\n")

for test in PHISHING_URLS:
    result = test_url(test["name"], test["url"], expected_min=test["expected_score_min"])
    RESULTS["phishing_urls"]["tests"].append(result)
    if result["passed"]:
        RESULTS["phishing_urls"]["passed"] += 1
        status = "✅ PASS"
    else:
        RESULTS["phishing_urls"]["failed"] += 1
        status = "❌ FAIL"
    
    print(f"{status} | {result['name']}")
    print(f"     URL: {result['url']}")
    print(f"     Score: {result['score']}/100 | Verdict: {result['verdict']}")
    if result.get('warnings'):
        print(f"     Warnings: {', '.join(result['warnings'])}")
    print()

print("\n" + "📦"*40)
print("📦 SECTION 3: COMBINED ANALYSIS (Email + URLs)")
print("📦"*40 + "\n")

for test in COMBINED_TESTS:
    result = test_combined(test["name"], test["subject"], test["body"], test["urls"],
                          expected_min=test["expected_score_min"])
    RESULTS["combined"]["tests"].append(result)
    if result["passed"]:
        RESULTS["combined"]["passed"] += 1
        status = "✅ PASS"
    else:
        RESULTS["combined"]["failed"] += 1
        status = "❌ FAIL"
    
    print(f"{status} | {result['name']}")
    print(f"     Score: {result['score']}/100 | Verdict: {result['verdict']}")
    print(f"     Method: {result.get('method', 'Unknown')}")
    print()

print("\n" + "🟢"*40)
print("🟢 SECTION 4: FALSE POSITIVE TEST (Legitimate Content)")
print("🟢"*40 + "\n")

# Legitimate emails
for test in LEGITIMATE_EMAILS:
    result = test_email(test["name"], test["subject"], test["body"], 
                       expected_max=test["expected_score_max"])
    RESULTS["false_positives"]["tests"].append(result)
    if result["passed"]:
        RESULTS["false_positives"]["passed"] += 1
        status = "✅ PASS"
    else:
        RESULTS["false_positives"]["failed"] += 1
        status = "❌ FALSE POSITIVE"
    
    print(f"{status} | {result['name']} (Email)")
    print(f"     Score: {result['score']}/100 | Verdict: {result['verdict']}")
    print()

# Legitimate URLs
for test in LEGITIMATE_URLS:
    result = test_url(test["name"], test["url"], expected_max=test["expected_score_max"])
    RESULTS["false_positives"]["tests"].append(result)
    if result["passed"]:
        RESULTS["false_positives"]["passed"] += 1
        status = "✅ PASS"
    else:
        RESULTS["false_positives"]["failed"] += 1
        status = "❌ FALSE POSITIVE"
    
    print(f"{status} | {result['name']} (URL)")
    print(f"     Score: {result['score']}/100 | Verdict: {result['verdict']}")
    print()

# Legitimate combined
for test in LEGITIMATE_COMBINED:
    result = test_combined(test["name"], test["subject"], test["body"], test["urls"],
                          expected_max=test["expected_score_max"])
    RESULTS["false_positives"]["tests"].append(result)
    if result["passed"]:
        RESULTS["false_positives"]["passed"] += 1
        status = "✅ PASS"
    else:
        RESULTS["false_positives"]["failed"] += 1
        status = "❌ FALSE POSITIVE"
    
    print(f"{status} | {result['name']} (Combined)")
    print(f"     Score: {result['score']}/100 | Verdict: {result['verdict']}")
    print()

# ============ FINAL SUMMARY ============

print("\n" + "="*80)
print("📊 FINAL TEST SUMMARY")
print("="*80)

total_passed = sum(r["passed"] for r in RESULTS.values())
total_failed = sum(r["failed"] for r in RESULTS.values())
total_tests = total_passed + total_failed
overall_accuracy = (total_passed / total_tests * 100) if total_tests > 0 else 0

print(f"\n📈 By Category:")
print(f"   🔴 Phishing Emails:    {RESULTS['phishing_emails']['passed']}/{RESULTS['phishing_emails']['passed'] + RESULTS['phishing_emails']['failed']} passed")
print(f"   🔗 Phishing URLs:      {RESULTS['phishing_urls']['passed']}/{RESULTS['phishing_urls']['passed'] + RESULTS['phishing_urls']['failed']} passed")
print(f"   📦 Combined Analysis:  {RESULTS['combined']['passed']}/{RESULTS['combined']['passed'] + RESULTS['combined']['failed']} passed")
print(f"   🟢 False Positives:    {RESULTS['false_positives']['passed']}/{RESULTS['false_positives']['passed'] + RESULTS['false_positives']['failed']} passed")

print(f"\n🎯 Overall Metrics:")
print(f"   ✅ Total Passed:  {total_passed}")
print(f"   ❌ Total Failed:  {total_failed}")
print(f"   📊 Total Tests:   {total_tests}")
print(f"   📈 Accuracy:      {overall_accuracy:.1f}%")

print(f"\n🤖 System Info:")
print(f"   • AI Model: Ollama + Llama 3.2")
print(f"   • Platform: Apple Silicon (M1/M2)")
print(f"   • Privacy: 100% Local Processing")

if overall_accuracy == 100 and total_failed == 0:
    print(f"\n🎉🎉🎉 PERFECT SCORE! 100% ACCURACY - ZERO FAILURES! 🎉🎉🎉")
elif overall_accuracy >= 95:
    print(f"\n✅ EXCELLENT! {overall_accuracy:.1f}% accuracy - Production Ready!")
elif overall_accuracy >= 90:
    print(f"\n✅ GOOD! {overall_accuracy:.1f}% accuracy - Ready for submission!")
else:
    print(f"\n⚠️  Needs improvement: {overall_accuracy:.1f}% accuracy")

print("\n" + "="*80)
print("🛡️  AI POWERED PHISHING DETECTION SYSTEM - TEST COMPLETE")
print("="*80)

# Save results to file
with open("data/final_test_results.json", "w") as f:
    json.dump(RESULTS, f, indent=2)
print(f"\n💾 Results saved to: data/final_test_results.json")
