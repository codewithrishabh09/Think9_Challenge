"""
THINK9 FEEDBACK INTELLIGENCE AGENT - PROOF OF CONCEPT
Autonomous system for ingesting, classifying, and triaging customer feedback across 30+ brands.

Author: Rishabh Dwivedi
Date: August 12, 2026
"""

import os
import json
from datetime import datetime
from typing import Optional, Dict, List, Any
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import numpy as np
from collections import defaultdict
import asyncio

# For production, uncomment and install:
# from langchain.llms import GoogleGenerativeAI
# from langchain.chains import LLMChain
# from langchain.prompts import PromptTemplate
# from faiss import IndexFlatL2
# import weaviate

# ============================================================================
# MOCK IMPLEMENTATIONS (For PoC without external dependencies)
# In production, replace with real LangChain + Gemini API + FAISS
# ============================================================================

class MockGeminiLLM:
    """Mock Gemini API for PoC - simulates LLM classification"""
    
    def __init__(self):
        # Pre-defined responses for demo (in production, use real Gemini API)
        self.classifications = {
            "toothpaste leaves a weird aftertaste": {
                "issue_type": "Defect",
                "sentiment": "Negative",
                "categories": ["Taste/Flavor", "Product Quality"],
                "urgency_score": 7,
                "confidence": 0.94
            },
            "hard to squeeze": {
                "issue_type": "Defect",
                "sentiment": "Negative",
                "categories": ["Packaging", "Design"],
                "urgency_score": 5,
                "confidence": 0.87
            },
            "amazing product": {
                "issue_type": "Positive Feedback",
                "sentiment": "Positive",
                "categories": ["Product Quality", "Customer Satisfaction"],
                "urgency_score": 1,
                "confidence": 0.98
            },
            "where do you source your ingredients": {
                "issue_type": "Feature Request",
                "sentiment": "Neutral",
                "categories": ["Transparency", "Supply Chain"],
                "urgency_score": 4,
                "confidence": 0.82
            },
            "price is too high": {
                "issue_type": "Price Complaint",
                "sentiment": "Negative",
                "categories": ["Pricing", "Value Perception"],
                "urgency_score": 3,
                "confidence": 0.91
            },
            "shipment delayed by 2 weeks": {
                "issue_type": "Supply Issue",
                "sentiment": "Negative",
                "categories": ["Logistics", "Delivery"],
                "urgency_score": 8,
                "confidence": 0.95
            }
        }
    
    def classify_feedback(self, feedback_text: str, brand: str) -> Dict[str, Any]:
        """Simulate LLM classification"""
        feedback_lower = feedback_text.lower()
        
        # Simple matching for demo
        for key, classification in self.classifications.items():
            if key in feedback_lower:
                return {
                    **classification,
                    "extracted_keywords": key.split(),
                    "model_used": "gemini-1.5-flash-mock"
                }
        
        # Default classification if no match
        return {
            "issue_type": "General Feedback",
            "sentiment": "Neutral",
            "categories": ["Other"],
            "urgency_score": 2,
            "confidence": 0.65,
            "extracted_keywords": feedback_text.split()[:3],
            "model_used": "gemini-1.5-flash-mock"
        }


class MockVectorDB:
    """Mock Vector DB for duplicate detection - simulates FAISS/Weaviate"""
    
    def __init__(self):
        self.embeddings: Dict[str, List[float]] = {}
        self.feedback_map: Dict[str, Dict] = {}
    
    def simple_embedding(self, text: str) -> List[float]:
        """Mock embedding function (in production, use real embeddings)"""
        # Create a simple hash-based embedding for demo
        words = text.lower().split()
        embedding = [0.0] * 50
        for i, word in enumerate(words[:50]):
            embedding[i] = hash(word) % 100 / 100.0
        return embedding
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        return dot_product / (magnitude1 * magnitude2)
    
    def add_feedback(self, feedback_id: str, text: str, feedback_obj: Dict):
        """Store feedback and its embedding"""
        embedding = self.simple_embedding(text)
        self.embeddings[feedback_id] = embedding
        self.feedback_map[feedback_id] = feedback_obj
    
    def find_duplicates(self, text: str, threshold: float = 0.80) -> Optional[str]:
        """Find similar feedback (potential duplicate)"""
        current_embedding = self.simple_embedding(text)
        
        for existing_id, existing_embedding in self.embeddings.items():
            similarity = self.cosine_similarity(current_embedding, existing_embedding)
            if similarity >= threshold:
                return existing_id
        
        return None


# ============================================================================
# DATA MODELS
# ============================================================================

class FeedbackInput(BaseModel):
    brand: str
    feedback: str
    source: str  # e.g., "trustpilot", "amazon", "support_ticket"
    rating: Optional[int] = None  # 1-5 stars
    product_name: Optional[str] = None
    customer_email: Optional[str] = None


class ClassifiedFeedback(BaseModel):
    feedback_id: str
    brand: str
    feedback_text: str
    source: str
    issue_type: str
    sentiment: str
    urgency_score: int
    categories: List[str]
    confidence: float
    duplicate_of: Optional[str] = None
    alert_status: str  # "IMMEDIATE", "DAILY_DIGEST", "ARCHIVE"
    created_at: str
    model_used: str


class Alert(BaseModel):
    alert_id: str
    feedback_id: str
    brand: str
    issue_type: str
    urgency_score: int
    message: str
    created_at: str


# ============================================================================
# FEEDBACK INTELLIGENCE AGENT
# ============================================================================

class FeedbackIntelligenceAgent:
    """Core autonomous agent for feedback processing"""
    
    def __init__(self):
        self.llm = MockGeminiLLM()
        self.vector_db = MockVectorDB()
        self.feedback_store: Dict[str, ClassifiedFeedback] = {}
        self.alerts: List[Alert] = []
        self.cross_brand_issues: Dict[str, List[str]] = defaultdict(list)
        self.feedback_counter = 0
    
    def _generate_feedback_id(self) -> str:
        """Generate unique feedback ID"""
        self.feedback_counter += 1
        return f"fb_{datetime.now().strftime('%Y%m%d%H%M%S')}_{self.feedback_counter}"
    
    def _generate_alert_id(self) -> str:
        """Generate unique alert ID"""
        return f"alert_{datetime.now().strftime('%Y%m%d%H%M%S')}_{np.random.randint(1000)}"
    
    def process_feedback(self, feedback_input: FeedbackInput) -> ClassifiedFeedback:
        """
        Main agent workflow:
        1. Classify feedback using LLM
        2. Check for duplicates using vector similarity
        3. Detect cross-brand patterns
        4. Generate alerts if urgency is high
        """
        
        feedback_id = self._generate_feedback_id()
        
        # Step 1: Classify using LLM
        classification = self.llm.classify_feedback(
            feedback_input.feedback,
            feedback_input.brand
        )
        
        # Step 2: Check for duplicates
        duplicate_of = self.vector_db.find_duplicates(
            feedback_input.feedback,
            threshold=0.85
        )
        
        # Step 3: Determine alert status based on urgency
        urgency = classification["urgency_score"]
        if urgency >= 7:
            alert_status = "IMMEDIATE"
        elif urgency >= 4:
            alert_status = "DAILY_DIGEST"
        else:
            alert_status = "ARCHIVE"
        
        # Step 4: Create classified feedback object
        classified = ClassifiedFeedback(
            feedback_id=feedback_id,
            brand=feedback_input.brand,
            feedback_text=feedback_input.feedback,
            source=feedback_input.source,
            issue_type=classification["issue_type"],
            sentiment=classification["sentiment"],
            urgency_score=urgency,
            categories=classification["categories"],
            confidence=classification["confidence"],
            duplicate_of=duplicate_of,
            alert_status=alert_status,
            created_at=datetime.now().isoformat(),
            model_used=classification.get("model_used", "unknown")
        )
        
        # Step 5: Store and track
        self.feedback_store[feedback_id] = classified
        self.vector_db.add_feedback(feedback_id, feedback_input.feedback, classified.dict())
        
        # Step 6: Cross-brand pattern detection
        issue_key = f"{classified.issue_type}:{','.join(classified.categories)}"
        self.cross_brand_issues[issue_key].append(feedback_input.brand)
        
        # Step 7: Create alert if needed
        if alert_status == "IMMEDIATE":
            alert = self._create_alert(classified)
            self.alerts.append(alert)
        
        return classified
    
    def _create_alert(self, classified: ClassifiedFeedback) -> Alert:
        """Create alert for high-urgency feedback"""
        return Alert(
            alert_id=self._generate_alert_id(),
            feedback_id=classified.feedback_id,
            brand=classified.brand,
            issue_type=classified.issue_type,
            urgency_score=classified.urgency_score,
            message=f"URGENT: {classified.issue_type} ({classified.urgency_score}/10) - "
                   f"{classified.feedback_text[:100]}... [Brand: {classified.brand}]",
            created_at=datetime.now().isoformat()
        )
    
    def get_cross_brand_patterns(self) -> Dict[str, Dict]:
        """Identify issues affecting multiple brands"""
        patterns = {}
        for issue_key, brands in self.cross_brand_issues.items():
            if len(set(brands)) > 1:  # Affects more than 1 brand
                patterns[issue_key] = {
                    "affected_brands": list(set(brands)),
                    "occurrence_count": len(brands),
                    "impact": "HIGH" if len(set(brands)) >= 3 else "MEDIUM"
                }
        return patterns
    
    def get_brand_insights(self, brand: str) -> Dict[str, Any]:
        """Generate insights for a specific brand"""
        brand_feedback = [f for f in self.feedback_store.values() if f.brand == brand]
        
        if not brand_feedback:
            return {"brand": brand, "message": "No feedback yet"}
        
        sentiment_counts = defaultdict(int)
        issue_type_counts = defaultdict(int)
        category_counts = defaultdict(int)
        
        for fb in brand_feedback:
            sentiment_counts[fb.sentiment] += 1
            issue_type_counts[fb.issue_type] += 1
            for cat in fb.categories:
                category_counts[cat] += 1
        
        return {
            "brand": brand,
            "total_feedback": len(brand_feedback),
            "sentiment_distribution": dict(sentiment_counts),
            "top_issues": sorted(issue_type_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            "top_categories": sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            "average_urgency": np.mean([fb.urgency_score for fb in brand_feedback]),
            "pending_alerts": len([a for a in self.alerts if a.brand == brand])
        }


# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(
    title="Think9 Feedback Intelligence Hub",
    description="Autonomous system for customer feedback processing and triage",
    version="0.1.0"
)

# Initialize agent
agent = FeedbackIntelligenceAgent()

# Sample mock data for demo
MOCK_FEEDBACK = [
    FeedbackInput(
        brand="ThinkBrand Toothpaste",
        feedback="The toothpaste leaves a weird aftertaste. Also, the tube is hard to squeeze.",
        source="trustpilot",
        rating=2,
        product_name="MintyFresh Pro"
    ),
    FeedbackInput(
        brand="ThinkBrand Shampoo",
        feedback="The tube is really hard to squeeze with one hand.",
        source="amazon",
        rating=3,
        product_name="SilkShine Shampoo"
    ),
    FeedbackInput(
        brand="ThinkBrand Skincare",
        feedback="Amazing product! Best moisturizer I've ever used.",
        source="google_reviews",
        rating=5
    ),
    FeedbackInput(
        brand="ThinkBrand Toothpaste",
        feedback="Where do you source your ingredients? Would love to know more about sustainability.",
        source="support_ticket",
        rating=4
    ),
    FeedbackInput(
        brand="ThinkBrand Soap",
        feedback="Price is too high compared to competitors.",
        source="trustpilot",
        rating=2
    ),
    FeedbackInput(
        brand="ThinkBrand Deodorant",
        feedback="Shipment was delayed by 2 weeks. This is unacceptable!",
        source="support_chat",
        rating=1
    ),
]


@app.get("/")
async def root():
    return {
        "message": "Think9 Feedback Intelligence Hub v0.1.0",
        "status": "running",
        "endpoints": [
            "/ingest-feedback (POST)",
            "/run-agent (POST)",
            "/alerts (GET)",
            "/insights (GET)",
            "/cross-brand-patterns (GET)",
            "/health (GET)"
        ]
    }


@app.post("/ingest-feedback")
async def ingest_feedback(feedback: FeedbackInput):
    """
    Ingest customer feedback and trigger classification agent.
    
    Example request:
    {
        "brand": "ThinkBrand A",
        "feedback": "The toothpaste leaves a weird aftertaste.",
        "source": "trustpilot",
        "rating": 2
    }
    """
    try:
        classified = agent.process_feedback(feedback)
        return {
            "status": "success",
            "feedback_id": classified.feedback_id,
            "issue_type": classified.issue_type,
            "urgency_score": classified.urgency_score,
            "alert_status": classified.alert_status,
            "duplicate_of": classified.duplicate_of
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/run-agent")
async def run_agent():
    """
    Trigger the feedback processing agent on mock data (for demo).
    In production, this runs continuously via scheduler.
    """
    try:
        results = []
        for feedback in MOCK_FEEDBACK:
            classified = agent.process_feedback(feedback)
            results.append({
                "feedback_id": classified.feedback_id,
                "brand": classified.brand,
                "issue_type": classified.issue_type,
                "urgency_score": classified.urgency_score,
                "alert_status": classified.alert_status
            })
        
        return {
            "status": "success",
            "processed_count": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/alerts")
async def get_alerts(brand: Optional[str] = None):
    """
    Retrieve high-urgency alerts.
    
    Query params:
    - brand: Filter by brand (optional)
    """
    alerts = agent.alerts
    if brand:
        alerts = [a for a in alerts if a.brand == brand]
    
    return {
        "total_alerts": len(alerts),
        "alerts": alerts
    }


@app.get("/insights")
async def get_insights(brand: Optional[str] = None):
    """
    Get analytics and insights by brand.
    
    Query params:
    - brand: Specific brand (optional, returns all if not specified)
    """
    if brand:
        insights = agent.get_brand_insights(brand)
        return insights
    
    # Return all brands
    brands = set(f.brand for f in agent.feedback_store.values())
    return {
        "total_brands": len(brands),
        "brands": {b: agent.get_brand_insights(b) for b in brands}
    }


@app.get("/cross-brand-patterns")
async def get_cross_brand_patterns():
    """
    Identify issues affecting multiple brands (portfolio-level insights).
    """
    patterns = agent.get_cross_brand_patterns()
    return {
        "total_patterns": len(patterns),
        "patterns": patterns
    }


@app.get("/feedback/{feedback_id}")
async def get_feedback(feedback_id: str):
    """Retrieve detailed feedback record"""
    if feedback_id not in agent.feedback_store:
        raise HTTPException(status_code=404, detail="Feedback not found")
    
    return agent.feedback_store[feedback_id]


@app.get("/stats")
async def get_stats():
    """Get system-wide statistics"""
    all_feedback = list(agent.feedback_store.values())
    
    return {
        "total_feedback_processed": len(all_feedback),
        "total_alerts_generated": len(agent.alerts),
        "brands_tracked": len(set(f.brand for f in all_feedback)),
        "average_confidence": np.mean([f.confidence for f in all_feedback]) if all_feedback else 0,
        "sentiment_distribution": {
            "positive": len([f for f in all_feedback if f.sentiment == "Positive"]),
            "negative": len([f for f in all_feedback if f.sentiment == "Negative"]),
            "neutral": len([f for f in all_feedback if f.sentiment == "Neutral"])
        },
        "alert_distribution": {
            "immediate": len([a for a in agent.alerts if a.urgency_score >= 7]),
            "daily_digest": len([a for a in agent.alerts if 4 <= a.urgency_score < 7]),
            "archived": len([a for a in agent.alerts if a.urgency_score < 4])
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "processed_feedback": len(agent.feedback_store),
        "active_alerts": len(agent.alerts)
    }


# ============================================================================
# CLI DEMO (Run without FastAPI)
# ============================================================================

def demo():
    """Standalone demo of the agent (no server needed)"""
    print("\n" + "="*80)
    print("THINK9 FEEDBACK INTELLIGENCE AGENT - DEMO")
    print("="*80 + "\n")
    
    agent_instance = FeedbackIntelligenceAgent()
    
    print("📊 Processing mock feedback from 6 brands...\n")
    
    for i, feedback in enumerate(MOCK_FEEDBACK, 1):
        print(f"[{i}] Processing: {feedback.brand}")
        print(f"    Feedback: {feedback.feedback[:60]}...")
        
        classified = agent_instance.process_feedback(feedback)
        
        print(f"    ✓ Issue Type: {classified.issue_type}")
        print(f"    ✓ Sentiment: {classified.sentiment}")
        print(f"    ✓ Urgency: {classified.urgency_score}/10")
        print(f"    ✓ Alert Status: {classified.alert_status}")
        if classified.duplicate_of:
            print(f"    ⚠️  Duplicate of: {classified.duplicate_of}")
        print()
    
    print("\n" + "-"*80)
    print("🚨 HIGH-URGENCY ALERTS")
    print("-"*80 + "\n")
    
    for alert in agent_instance.alerts:
        print(f"[{alert.alert_id}]")
        print(f"  Brand: {alert.brand}")
        print(f"  Urgency: {alert.urgency_score}/10")
        print(f"  Message: {alert.message}\n")
    
    print("\n" + "-"*80)
    print("🔍 CROSS-BRAND PATTERNS")
    print("-"*80 + "\n")
    
    patterns = agent_instance.get_cross_brand_patterns()
    if patterns:
        for issue, data in patterns.items():
            print(f"Issue: {issue}")
            print(f"  Affected Brands: {', '.join(data['affected_brands'])}")
            print(f"  Occurrences: {data['occurrence_count']}")
            print(f"  Impact Level: {data['impact']}\n")
    else:
        print("No cross-brand patterns detected yet.\n")
    
    print("-"*80)
    print("📈 BRAND INSIGHTS")
    print("-"*80 + "\n")
    
    brands = set(f.brand for f in agent_instance.feedback_store.values())
    for brand in sorted(brands):
        insights = agent_instance.get_brand_insights(brand)
        print(f"{brand}:")
        print(f"  Total Feedback: {insights['total_feedback']}")
        print(f"  Sentiment: {insights['sentiment_distribution']}")
        print(f"  Avg Urgency: {insights['average_urgency']:.1f}/10")
        print(f"  Pending Alerts: {insights['pending_alerts']}\n")
    
    print("\n" + "="*80)
    print("✅ DEMO COMPLETE")
    print("="*80)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        # Run CLI demo
        demo()
    else:
        # Run FastAPI server
        import uvicorn
        print("\n🚀 Starting Feedback Intelligence Hub Server...")
        print("📍 API Docs: http://localhost:8000/docs")
        print("📍 Health Check: http://localhost:8000/health\n")
        uvicorn.run(app, host="0.0.0.0", port=8000)