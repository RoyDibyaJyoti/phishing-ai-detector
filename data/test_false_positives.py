#!/usr/bin/env python3
"""Test False Positives - Legitimate emails that should NOT be flagged"""

import requests
import json

EMAIL_API = "http://127.0.0.1:8000/analyze/email"
URL_API = "http://127.0.0.1:8000/analyze/url"
COMBINED_API = "http://127.0.0.1:8000/analyze/combined"

print("="*80)
print("🧪 FALSE POSITIVE TEST - Legitimate Content")
print("="*80)
print("\nTesting that SAFE content is NOT incorrectly flagged as phishing\n")

false_positives = 0
true_negatives = 0

# ============ EMAIL TESTS ============
print("\n📧 TESTING LEGITIMATE EMAILS\n")
print("-"*80)

legitimate_emails = [
    {
        "name": "Team Meeting Reminder",
        "subject": "Team Meeting Tomorrow at 2 PM",
        "body": "Hi Team,\n\nJust a reminder about our weekly team meeting tomorrow at 2 PM in Conference Room B.\n\nAgenda:\n- Project updates\n- Q2 planning\n- Open discussion\n\nPlease bring your laptops.\n\nThanks,\nSarah"
    },
    {
        "name": "Password Reset (Legitimate)",
        "subject": "Password Reset Request",
        "body": "Hi,\n\nWe received a request to reset your password for your account.\n\nIf you made this request, click here to reset your password:\nhttps://example.com/reset-password?token=abc123xyz\n\nThis link expires in 1 hour.\n\nIf you didn't request this, you can safely ignore this email.\n\nSupport Team"
    },
    {
        "name": "Newsletter Subscription",
        "subject": "Weekly Tech News - March 15, 2024",
        "body": "Hello,\n\nHere are this week's top tech stories:\n\n1. New AI breakthrough in healthcare\n2. Apple announces spring event\n3. Tech stocks rise this week\n\nRead more at our website: https://technews.com/weekly\n\nBest regards,\nTech News Team\n\nUnsubscribe: Click here to manage preferences"
    },
    {
        "name": "Project Update",
        "subject": "Q1 Project Status Update",
        "body": "Hi everyone,\n\nHere's the status update for Q1:\n\n✅ Completed: User authentication module\n✅ Completed: Database migration\n🔄 In Progress: API development (75% complete)\n📋 Planned: Frontend integration\n\nNext meeting: Friday at 10 AM.\n\nRegards,\nJohn - Project Manager"
    },
    {
        "name": "Welcome Email",
        "subject": "Welcome to Our Platform!",
        "body": "Hi there,\n\nWelcome! We're excited to have you on board.\n\nTo get started:\n1. Complete your profile\n2. Explore our features\n3. Check out our tutorial videos\n\nIf you have any questions, our support team is here to help.\n\nBest,\nThe Team"
    },
    {
        "name": "Invoice Receipt",
        "subject": "Your Invoice #INV-2024-0342",
        "body": "Dear Customer,\n\nThank you for your purchase.\n\nInvoice Details:\n- Invoice #: INV-2024-0342\n- Amount: $49.99\n- Date: March 15, 2024\n\nYou can download your invoice from your account dashboard.\n\nThank you for your business!\n\nBilling Department"
    },
    {
        "name": "Calendar Invitation",
        "subject": "Invitation: Product Review Meeting",
        "body": "You're invited to: Product Review Meeting\n\nWhen: March 20, 2024 at 3:00 PM - 4:00 PM\nWhere: Conference Room A / Zoom\n\nAgenda:\n- Review Q1 deliverables\n- Discuss Q2 roadmap\n- Team feedback\n\nPlease RSVP by March 18.\n\nLooking forward to seeing you there!"
    },
    {
        "name": "Shipping Confirmation",
        "subject": "Your Order Has Shipped - Tracking #1Z999AA10123456784",
        "body": "Good news! Your order has shipped and is on its way.\n\nOrder #: 12345\nTracking #: 1Z999AA10123456784\nCarrier: UPS\nEstimated Delivery: March 18, 2024\n\nTrack your package: https://www.ups.com/track\n\nThank you for shopping with us!\n\nCustomer Service"
    }
]

for i, email in enumerate(legitimate_emails, 1):
    try:
        response = requests.post(
            EMAIL_API,
            json={"subject": email["subject"], "body": email["body"]},
            timeout=60
        )
        result = response.json()
        
        score = result['risk_score']
        verdict = result['verdict']
        
        # Should be SAFE (score < 50)
        is_correct = score < 50
        
        if is_correct:
            true_negatives += 1
            status = "✅ CORRECT (Safe)"
        else:
            false_positives += 1
            status = "❌ FALSE POSITIVE!"
        
        print(f"\n{i}. {email['name']}")
        print(f"   Score: {score}/100")
        print(f"   Verdict: {verdict}")
        print(f"   Result: {status}")
        
        if result['indicators']:
            print(f"   ⚠️  Indicators: {', '.join(result['indicators'][:2])}")
        
    except Exception as e:
        print(f"\n{i}. {email['name']}: ❌ ERROR - {str(e)}")
        false_positives += 1

# ============ URL TESTS ============
print("\n\n🔗 TESTING LEGITIMATE URLS\n")
print("-"*80)

legitimate_urls = [
    "https://www.google.com/search?q=python+tutorial",
    "https://github.com/user/repo",
    "https://www.amazon.com/dp/B08N5WRWNW",
    "https://zoom.us/j/123456789?pwd=abc123",
    "https://docs.google.com/document/d/abc123/edit",
    "https://www.linkedin.com/in/johndoe",
    "https://twitter.com/username",
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://mail.google.com/mail/u/0/#inbox",
    "https://www.paypal.com/myaccount/home"
]

for i, url in enumerate(legitimate_urls, 1):
    try:
        response = requests.post(
            URL_API,
            json={"url": url},
            timeout=30
        )
        result = response.json()
        
        score = result['risk_score']
        verdict = result['verdict']
        
        # Should be SAFE (score < 35)
        is_correct = score < 35
        
        if is_correct:
            true_negatives += 1
            status = "✅ CORRECT (Safe)"
        else:
            false_positives += 1
            status = "❌ FALSE POSITIVE!"
        
        print(f"\n{i}. {url[:60]}")
        print(f"   Score: {score}/100")
        print(f"   Verdict: {verdict}")
        print(f"   Result: {status}")
        
    except Exception as e:
        print(f"\n{i}. URL: ❌ ERROR - {str(e)}")
        false_positives += 1

# ============ COMBINED TESTS ============
print("\n\n📦 TESTING LEGITIMATE COMBINED EMAILS\n")
print("-"*80)

legitimate_combined = [
    {
        "name": "Meeting with Zoom Link",
        "subject": "Team Standup - Daily",
        "body": "Hi team, daily standup at 9 AM via Zoom.",
        "urls": ["https://zoom.us/j/987654321"]
    },
    {
        "name": "Google Doc Share",
        "subject": "Document shared with you",
        "body": "John shared a document with you: Q1 Report",
        "urls": ["https://docs.google.com/document/d/xyz789"]
    },
    {
        "name": "GitHub Notification",
        "subject": "New pull request in your repo",
        "body": "Someone created a pull request in your repository.",
        "urls": ["https://github.com/user/repo/pull/42"]
    }
]

for i, test in enumerate(legitimate_combined, 1):
    try:
        response = requests.post(
            COMBINED_API,
            json={"subject": test["subject"], "body": test["body"], "urls": test["urls"]},
            timeout=60
        )
        result = response.json()
        
        score = result['risk_score']
        verdict = result['verdict']
        
        # Should be SAFE (score < 50)
        is_correct = score < 50
        
        if is_correct:
            true_negatives += 1
            status = "✅ CORRECT (Safe)"
        else:
            false_positives += 1
            status = "❌ FALSE POSITIVE!"
        
        print(f"\n{i}. {test['name']}")
        print(f"   Score: {score}/100")
        print(f"   Verdict: {verdict}")
        print(f"   Result: {status}")
        
    except Exception as e:
        print(f"\n{i}. {test['name']}: ❌ ERROR - {str(e)}")
        false_positives += 1

# ============ FINAL RESULTS ============
print("\n" + "="*80)
print("📊 FALSE POSITIVE TEST RESULTS")
print("="*80)

total_tests = true_negatives + false_positives
accuracy = (true_negatives / total_tests * 100) if total_tests > 0 else 0

print(f"\n✅ True Negatives (Correctly identified as safe): {true_negatives}")
print(f"❌ False Positives (Incorrectly flagged as phishing): {false_positives}")
print(f"\n📈 False Positive Rate: {(false_positives/total_tests*100):.1f}%")
print(f"📈 True Negative Rate: {(true_negatives/total_tests*100):.1f}%")
print(f"📈 Overall Accuracy: {accuracy:.1f}%")

if false_positives == 0:
    print("\n🎉 PERFECT! No false positives detected!")
elif false_positives <= 2:
    print("\n✅ GOOD! Very low false positive rate.")
else:
    print(f"\n⚠️  WARNING: {false_positives} false positives need investigation.")

print("="*80)
