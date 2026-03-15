"""
AI Phishing Detector using Ollama + Llama 3.2
Real LLM-based detection with reasoning
"""
import ollama
import json
import re

class EmailClassifier:
    def __init__(self):
        self.model = "llama3.2"
        self.client = ollama.Client()
        
        # Test if Ollama is running
        try:
            print("🤖 Connecting to Ollama...")
            self.client.chat(model=self.model, messages=[
                {"role": "user", "content": "Hi"}
            ])
            print(f"✅ Ollama connected! Using model: {self.model}")
            self.ollama_available = True
        except Exception as e:
            print(f"⚠️ Ollama not available: {e}")
            print("📋 Falling back to rule-based detection")
            self.ollama_available = False
    
    def analyze_with_llm(self, subject: str, body: str) -> dict:
        """Use Llama 3.2 to analyze email for phishing"""
        
        prompt = f"""You are a cybersecurity expert analyzing emails for phishing attempts.

Analyze this email and provide a JSON response with NO additional text:

SUBJECT: {subject}

BODY:
{body}

Respond in this exact JSON format:
{{
    "is_phishing": true or false,
    "risk_score": number between 0-100,
    "verdict": "PHISHING" or "SUSPICIOUS" or "SAFE",
    "indicators": ["list", "of", "detected", "threats"],
    "reasoning": "Brief explanation of why this is or isn't phishing"
}}

Look for these phishing indicators:
- Urgency or threats (act now, account suspended, etc.)
- Requests for sensitive info (passwords, credit cards, SSN)
- Suspicious URLs (IP addresses, strange domains, typosquatting)
- Impersonation of brands (PayPal, Amazon, banks, etc.)
- Poor grammar or suspicious sender
- Unusual requests or too-good-to-be-true offers

IMPORTANT: If the email appears to be a legitimate password reset, transaction receipt, 
or official notification with safety disclaimers, mark it as SAFE with low risk score."""

        try:
            response = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                options={"temperature": 0.1}
            )
            
            # Extract and clean JSON
            content = response['message']['content']
            content = content.replace('```json', '').replace('```', '').strip()
            
            # Find JSON object
            start = content.find('{')
            end = content.rfind('}') + 1
            if start < 0 or end <= start:
                raise ValueError("No JSON found in response")
            
            result = json.loads(content[start:end])
            
            # Validate required fields
            required = ['risk_score', 'verdict', 'indicators']
            for field in required:
                if field not in result:
                    raise KeyError(f"Missing required field: {field}")
            
            # Ensure risk_score is a number
            risk_score = result.get('risk_score', 50)
            if not isinstance(risk_score, (int, float)):
                risk_score = 50
            
            return {
                "risk_score": round(min(max(risk_score, 0), 100), 2),
                "verdict": self._format_verdict(result.get('verdict', 'SUSPICIOUS')),
                "confidence": round(risk_score, 2),
                "indicators": result.get('indicators', []),
                "reasoning": result.get('reasoning', 'No reasoning provided'),
                "is_phishing": result.get('is_phishing', False),
                "method": "Ollama Llama 3.2 LLM"
            }
            
        except Exception as e:
            print(f"⚠️ LLM analysis failed: {e}")
            return None  # Will trigger fallback
    
    def _format_verdict(self, verdict: str) -> str:
        """Add emoji to verdict"""
        verdict = verdict.upper()
        if verdict == "PHISHING":
            return "🔴 PHISHING"
        elif verdict == "SUSPICIOUS":
            return "🟡 SUSPICIOUS"
        else:
            return "🟢 SAFE"
    
    def predict(self, subject: str, body: str) -> dict:
        """Main prediction method with smart overrides"""
        text = f"{subject} {body}".lower()
        
        # === SMART OVERRIDE: Legitimate Password Reset Detection ===
        if self._is_legitimate_password_email(subject, body):
            return {
                "risk_score": 25,  # Low risk for legitimate password emails
                "verdict": "🟢 SAFE",
                "confidence": 25,
                "indicators": ["Legitimate password reset pattern detected"],
                "reasoning": "Email contains safety disclaimers and secure patterns typical of legitimate password reset emails",
                "method": "Smart Override: Legitimate Password Email"
            }
        
        if self._is_legitimate_transaction_email(subject, body):
            return {
                "risk_score": 15,
                "verdict": "🟢 SAFE",
                "indicators": ["Legitimate transaction email pattern"],
                "method": "Smart Override: Transaction Email"
            }
        
        # === Normal AI Analysis ===
        if self.ollama_available:
            llm_result = self.analyze_with_llm(subject, body)
            if llm_result:
                return llm_result
        
        # Fallback to rule-based
        return self._rule_based_fallback(subject, body)
    
    def _is_legitimate_password_email(self, subject: str, body: str) -> bool:
        """
        Detect legitimate password reset emails vs phishing attempts.
        Returns True if email appears to be a legitimate password reset.
        """
        text = f"{subject} {body}".lower()
        
        # Must contain password-related keywords
        if not any(kw in text for kw in ['password', 'reset', 'recover']):
            return False
        
        # Legitimate password emails typically have THESE safety patterns:
        legitimate_patterns = [
            "if you didn't request",      # Safety disclaimer
            "you can safely ignore",       # Opt-out language
            "this link expires",           # Time-limited (security feature)
            "no-reply@",                   # Automated system sender
            "support@",                    # Official support sender
            "token=",                      # Secure token parameter in URL
            "https://",                    # Secure link (not http)
            "did not make this request",   # Another safety phrase
            "contact our support",         # Official contact option
        ]
        
        # Count how many legitimate patterns are present
        legit_count = sum(1 for pattern in legitimate_patterns if pattern in text)
        
        # Also check for phishing red flags that would override legitimacy
        phishing_flags = [
            "urgent", "immediate", "24 hours", "act now",  # Urgency tactics
            "suspended", "locked", "compromised",          # Threat language
            ".tk", ".ml", ".ga", ".cf", ".xyz",            # Suspicious TLDs
            "enter your credit card", "enter your ssn",    # Asking for sensitive info beyond password
        ]
        
        phishing_count = sum(1 for flag in phishing_flags if flag in text)
        
        # Decision logic:
        # - 3+ legitimate patterns AND 0 phishing flags = definitely legitimate
        # - 2+ legitimate patterns AND <=1 phishing flag = likely legitimate
        if legit_count >= 3 and phishing_count == 0:
            return True
        if legit_count >= 2 and phishing_count <= 1:
            return True
            
        return False
    
    def _rule_based_fallback(self, subject: str, body: str) -> dict:
        """Simple rule-based fallback"""
        text = f"{subject} {body}".lower()
        
        keywords = {
            'urgent': 25, 'verify': 20, 'suspended': 30,
            'compromised': 30, 'expired': 25, 'click here': 25,
            'password': 25, '24 hours': 25, 'immediate': 25
        }
        
        score = 0
        indicators = []
        
        for keyword, points in keywords.items():
            if keyword in text:
                score += points
                indicators.append(keyword.title())
        
        score = min(score, 100)
        
        if score >= 60:
            verdict = "🔴 PHISHING"
        elif score >= 40:
            verdict = "🟡 SUSPICIOUS"
        else:
            verdict = "🟢 SAFE"
        
        return {
            "risk_score": score,
            "verdict": verdict,
            "confidence": score,
            "indicators": indicators,
            "reasoning": "Rule-based analysis (LLM unavailable)",
            "method": "Rule-Based Fallback"
        }

    def _is_legitimate_password_email(self, subject: str, body: str) -> bool:
        """Detect legitimate password reset emails vs phishing"""
        text = f"{subject} {body}".lower()
        
        # Legitimate password emails often have these patterns:
        legitimate_indicators = [
            "if you didn't request",  # Safety disclaimer
            "you can safely ignore",   # Safety disclaimer  
            "this link expires",       # Time-limited legitimate links
            "support team",            # Official sender
            "no-reply@",               # Automated system email
            "token=",                  # Secure token parameter
            "https://",                # Secure link
        ]
        
        # Count legitimate indicators
        legit_count = sum(1 for ind in legitimate_indicators if ind in text)
        
        # If 2+ legitimate indicators, likely safe
        return legit_count >= 2
    
    # Add to email_classifier.py in _is_legitimate_password_email() or create new method:

    def _is_legitimate_transaction_email(self, subject: str, body: str) -> bool:
        """Detect legitimate transaction/invoice emails"""
        text = f"{subject} {body}".lower()
        
        # Must have transaction keywords
        if not any(kw in text for kw in ['invoice', 'receipt', 'purchase', 'order', 'payment']):
            return False
        
        # Legitimate transaction emails have these patterns:
        legitimate_patterns = [
            "thank you for your purchase",
            "order #", "invoice #", "receipt #",
            "download from your account",
            "your dashboard",
            "no-reply@",
            "billing@",
            "https://",  # Secure link
            "amount:", "$",  # Proper formatting
        ]
        
        legit_count = sum(1 for p in legitimate_patterns if p in text)
        
        # Phishing red flags that would override legitimacy
        phishing_flags = [
            "urgent", "immediate", "act now", "24 hours",
            ".tk", ".ml", ".xyz", ".top",
            "verify your account", "confirm your identity",
            "enter your password", "enter your credit card"
        ]
        
        phishing_count = sum(1 for f in phishing_flags if f in text)
        
        return legit_count >= 2 and phishing_count == 0
