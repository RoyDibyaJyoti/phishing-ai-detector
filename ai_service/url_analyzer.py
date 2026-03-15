"""
AI-Powered URL Phishing Analyzer using Ollama + Llama 3.2
With trusted domain whitelist to reduce false positives
"""
import re
from urllib.parse import urlparse
import json

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

# Trusted domains that should NEVER be flagged as phishing
TRUSTED_DOMAINS = [
    'zoom.us', 'zoom.com',
    'google.com', 'googleusercontent.com', 'gstatic.com',
    'github.com', 'githubusercontent.com',
    'linkedin.com', 'linkedin.cn',
    'twitter.com', 'x.com', 'twimg.com',
    'youtube.com', 'youtu.be', 'googlevideo.com',
    'microsoft.com', 'office.com', 'office365.com',
    'apple.com', 'icloud.com',
    'amazon.com', 'amazonaws.com',
    'paypal.com', 'paypalobjects.com',
    'ups.com', 'fedex.com', 'usps.com',
    'docs.google.com', 'drive.google.com',
    'mail.google.com', 'gmail.com'
]

class URLAnalyzer:
    def __init__(self):
        self.model = "llama3.2"
        self.use_ai = False
        
        if OLLAMA_AVAILABLE:
            try:
                print("🤖 URL Analyzer: Connecting to Ollama...")
                client = ollama.Client()
                client.chat(model=self.model, messages=[{"role": "user", "content": "Hi"}])
                print("✅ URL Analyzer: Ollama connected!")
                self.use_ai = True
                self.client = client
            except Exception as e:
                print(f"⚠️ URL Analyzer: Ollama not available ({e})")
                print("📋 URL Analyzer: Using enhanced rule-based detection")
    
    def _is_trusted_domain(self, url: str) -> bool:
        """Check if URL belongs to a trusted domain"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            # Remove port if present
            domain = domain.split(':')[0]
            
            # Check exact match or subdomain
            for trusted in TRUSTED_DOMAINS:
                if domain == trusted or domain.endswith('.' + trusted):
                    return True
            return False
        except:
            return False
    
    def analyze_with_ai(self, url: str) -> dict:
        """Use Llama 3.2 to analyze URL"""
        
        # First check trusted domains
        if self._is_trusted_domain(url):
            return {
                "url": url,
                "risk_score": 5,  # Very low risk for trusted domains
                "verdict": "🟢 SAFE",
                "warnings": [],
                "method": "Trusted Domain Whitelist"
            }
        
        prompt = f"""Analyze this URL for phishing: {url}

Respond in JSON format ONLY:
{{
    "risk_score": 0-100,
    "verdict": "MALICIOUS" or "SUSPICIOUS" or "SAFE",
    "indicators": ["list of threats found"]
}}

Check for: typosquatting (paypa1, amaz0n), IP addresses, suspicious TLDs (.tk, .ml, .xyz), brand impersonation, @ symbols, HTTP vs HTTPS, login/verify paths.

Note: Legitimate services like zoom.us/j/, docs.google.com/d/, etc. should be marked SAFE."""

        try:
            response = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                options={"temperature": 0.1}
            )
            
            content = response['message']['content']
            content = content.replace('```json', '').replace('```', '').strip()
            
            start = content.find('{')
            end = content.rfind('}') + 1
            if start >= 0 and end > start:
                result = json.loads(content[start:end])
                
                score = result.get('risk_score', 50)
                verdict = result.get('verdict', 'SUSPICIOUS').upper()
                indicators = result.get('indicators', [])
                
                # Reduce score for trusted-looking patterns
                if any(t in url.lower() for t in ['zoom.us', 'docs.google', 'github.com']):
                    score = min(score, 25)  # Cap at 25 for known services
                
                if verdict == 'MALICIOUS':
                    verdict_emoji = "🔴 MALICIOUS"
                elif verdict == 'SUSPICIOUS':
                    verdict_emoji = "🟡 SUSPICIOUS"
                else:
                    verdict_emoji = "🟢 SAFE"
                
                return {
                    "url": url,
                    "risk_score": score,
                    "verdict": verdict_emoji,
                    "warnings": indicators,
                    "method": "Ollama Llama 3.2 AI"
                }
        except Exception as e:
            print(f"⚠️ URL AI failed: {e}")
        
        return None
    
    def analyze(self, url: str) -> dict:
        """Main analysis method"""
        
        # Trusted domains bypass AI
        if self._is_trusted_domain(url):
            return {
                "url": url,
                "risk_score": 5,
                "verdict": "🟢 SAFE",
                "warnings": [],
                "method": "Trusted Domain"
            }
        
        # Try AI first
        if self.use_ai:
            ai_result = self.analyze_with_ai(url)
            if ai_result:
                return ai_result
        
        # Enhanced rule-based fallback
        return self._enhanced_rules(url)
    
    def _enhanced_rules(self, url: str) -> dict:
        """Enhanced rule-based detection with trusted domain check"""
        
        # Trusted domains always safe
        if self._is_trusted_domain(url):
            return {
                "url": url,
                "risk_score": 5,
                "verdict": "🟢 SAFE",
                "warnings": [],
                "method": "Trusted Domain"
            }
        
        score = 0
        warnings = []
        
        # 1. IP Address (HIGH RISK)
        if re.match(r'https?://\d+\.\d+\.\d+\.\d+', url):
            score += 40
            warnings.append("⚠️ URL uses IP address instead of domain")
        
        # 2. Typosquatting
        domain_match = re.search(r'://([^/]+)', url)
        if domain_match:
            domain = domain_match.group(1).split(':')[0]
            if re.search(r'[a-z]\d+[a-z]', domain.lower()):
                score += 35
                warnings.append("⚠️ Numbers in domain (typosquatting)")
            
            brands = ['paypal', 'amazon', 'microsoft', 'apple', 'netflix', 'google', 'facebook']
            for brand in brands:
                if brand in domain.lower():
                    score += 25
                    warnings.append(f"⚠️ Brand impersonation: {brand.title()}")
                    break
        
        # 3. @ symbol
        if '@' in url:
            score += 30
            warnings.append("⚠️ URL contains @ symbol (obfuscation)")
        
        # 4. Suspicious TLDs
        suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.xyz', '.top', '.zip', '.mov']
        for tld in suspicious_tlds:
            if tld in url.lower():
                score += 30
                warnings.append(f"⚠️ Suspicious TLD: {tld}")
                break
        
        # 5. HTTP instead of HTTPS
        if url.startswith('http://') and not url.startswith('http://localhost'):
            score += 15
            warnings.append("⚠️ Not using HTTPS encryption")
        
        # 6. Suspicious paths (but not for trusted domains)
        if not any(t in url for t in TRUSTED_DOMAINS):
            suspicious_paths = ['verify', 'login', 'secure', 'account', 'signin', 'update']
            for path in suspicious_paths:
                if path in url.lower():
                    score += 10
                    break
        
        score = min(score, 100)
        
        if score >= 60:
            verdict = "🔴 MALICIOUS"
        elif score >= 35:
            verdict = "🟡 SUSPICIOUS"
        else:
            verdict = "🟢 SAFE"
        
        return {
            "url": url,
            "risk_score": score,
            "verdict": verdict,
            "warnings": warnings,
            "method": "Enhanced Rule-Based"
        }
