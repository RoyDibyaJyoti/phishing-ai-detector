#!/usr/bin/env python3
"""Simple test to verify AI models load"""

print("🚀 Starting test...")

try:
    from ai_service.email_classifier import EmailClassifier
    print("✅ Email classifier imported!")
    
    clf = EmailClassifier()
    print("✅ Email classifier loaded!")
    
    # Test phishing email
    result = clf.predict("Urgent: Verify Account", "Click here now to verify your account immediately!")
    print(f"✅ Phishing test: {result['risk_score']}/100 - {result['verdict']}")
    
    # Test safe email
    result = clf.predict("Team Lunch", "Hi team, lunch tomorrow at 12:30 PM")
    print(f"✅ Safe email test: {result['risk_score']}/100 - {result['verdict']}")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n🧪 Testing URL Analyzer...")

try:
    from ai_service.url_analyzer import URLAnalyzer
    print("✅ URL analyzer imported!")
    
    analyzer = URLAnalyzer()
    
    # Test suspicious URL
    result = analyzer.analyze("http://185.23.45.67/paypal-verify.tk")
    print(f"✅ Suspicious URL: {result['risk_score']}/100 - {result['verdict']}")
    
    # Test safe URL
    result = analyzer.analyze("https://www.google.com")
    print(f"✅ Safe URL: {result['risk_score']}/100 - {result['verdict']}")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n✅ All tests complete!")
