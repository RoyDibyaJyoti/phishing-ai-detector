"""
AI Phishing Detection API with Ollama Llama 3.2
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

from .email_classifier import EmailClassifier
from .url_analyzer import URLAnalyzer
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="urllib3")

app = FastAPI(
    title="🛡️ AI Phishing Detection API",
    description="LLM-powered analysis using Ollama + Llama 3.2",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

email_clf = EmailClassifier()
url_analyzer = URLAnalyzer()

class EmailRequest(BaseModel):
    subject: str
    body: str

class URLRequest(BaseModel):
    url: str

class CombinedRequest(BaseModel):
    subject: Optional[str] = ""
    body: Optional[str] = ""
    urls: Optional[List[str]] = []

class AnalysisResponse(BaseModel):
    risk_score: float
    verdict: str
    indicators: List[str]
    details: dict

@app.get("/")
async def root():
    return {
        "message": "🛡️ AI Phishing Detection API (Ollama + Llama 3.2)",
        "docs": "/docs",
        "ai_model": "llama3.2 via Ollama",
        "endpoints": ["/analyze/email", "/analyze/url", "/analyze/combined"]
    }

@app.post("/analyze/email", response_model=AnalysisResponse)
async def analyze_email(request: EmailRequest):
    try:
        result = email_clf.predict(request.subject, request.body)
        return AnalysisResponse(
            risk_score=result['risk_score'],
            verdict=result['verdict'],
            indicators=result['indicators'],
            details=result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/url", response_model=AnalysisResponse)
async def analyze_url(request: URLRequest):
    try:
        result = url_analyzer.analyze(request.url)
        return AnalysisResponse(
            risk_score=result['risk_score'],
            verdict=result['verdict'],
            indicators=result['warnings'],
            details=result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/combined", response_model=AnalysisResponse)
async def analyze_combined(request: CombinedRequest):
    try:
        scores = []
        all_indicators = []
        reasoning = []
        
        if request.subject or request.body:
            email_result = email_clf.predict(request.subject, request.body)
            scores.append(("email", email_result['risk_score'], 0.6))
            all_indicators.extend(email_result['indicators'])
            if 'reasoning' in email_result:
                reasoning.append(f"Email: {email_result['reasoning']}")
        
        if request.urls:
            url_scores = []
            for url in request.urls:
                url_result = url_analyzer.analyze(url)
                url_scores.append(url_result['risk_score'])
                all_indicators.extend(url_result['warnings'])
            
            if url_scores:
                avg_url_score = sum(url_scores) / len(url_scores)
                scores.append(("urls", avg_url_score, 0.4))
        
        if not scores:
            return AnalysisResponse(
                risk_score=0,
                verdict="🟢 NO CONTENT TO ANALYZE",
                indicators=[],
                details={}
            )
        
        final_score = sum(score * weight for _, score, weight in scores)
        final_score = round(min(max(final_score, 0), 100), 2)
        
        if final_score >= 65:
            verdict = "🔴 HIGH RISK - PHISHING LIKELY"
        elif final_score >= 40:
            verdict = "🟡 MEDIUM RISK - REVIEW RECOMMENDED"
        else:
            verdict = "🟢 LOW RISK - APPEARS SAFE"
        
        return AnalysisResponse(
            risk_score=final_score,
            verdict=verdict,
            indicators=list(set(all_indicators)),
            details={
                "component_scores": [{"type": t, "score": s, "weight": w} for t, s, w in scores],
                "ai_reasoning": reasoning,
                "detection_method": email_clf.model if email_clf.ollama_available else "Rule-Based"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "ai_model": email_clf.model if email_clf.ollama_available else "None",
        "ollama_available": email_clf.ollama_available
    }
