# THINK9 FEEDBACK INTELLIGENCE HUB

## Quick Start Guide - Prototype Demo

**Version:** 0.1.0  
**Author:** Rishabh Dwivedi  
**Date:** August 12, 2026

---

## 🚀 QUICK START (5 Minutes)

### Option 1: Run CLI Demo (No Dependencies)

```bash
# No setup needed - just Python
python feedback_agent_poc.py demo
```

**Output:**

================================================================================

THINK9 FEEDBACK INTELLIGENCE AGENT - DEMO

================================================================================

📊 Processing mock feedback from 6 brands...

[1] Processing: ThinkBrand Toothpaste
    Feedback: The toothpaste leaves a weird aftertaste...
    ✓ Issue Type: Defect
    ✓ Sentiment: Negative
    ✓ Urgency: 7/10
    ✓ Alert Status: IMMEDIATE

[2] Processing: ThinkBrand Shampoo
    Feedback: The tube is really hard to squeeze...
    ✓ Issue Type: Defect
    ✓ Sentiment: Negative
    ✓ Urgency: 5/10
    ✓ Alert Status: DAILY_DIGEST

...

🚨 HIGH-URGENCY ALERTS
────────────────────────────────────────────────────────────────────────────

[alert_202608121405_1234]
  Brand: ThinkBrand Toothpaste
  Urgency: 7/10
  Message: URGENT: Defect (7/10) - The toothpaste leaves a weird aftertaste... [Brand: ThinkBrand Toothpaste]

[alert_202608121410_5678]
  Brand: ThinkBrand Deodorant
  Urgency: 8/10
  Message: URGENT: Supply Issue (8/10) - Shipment was delayed by 2 weeks... [Brand: ThinkBrand Deodorant]

...

🔍 CROSS-BRAND PATTERNS
────────────────────────────────────────────────────────────────────────────

Issue: Defect:Packaging,Design
  Affected Brands: ThinkBrand Shampoo, ThinkBrand Toothpaste
  Occurrences: 2
  Impact Level: MEDIUM

...

✅ DEMO COMPLETE

================================================================================

### Option 2: Run FastAPI Server

#### Installation

```bash
# Install dependencies
pip install fastapi uvicorn pydantic python-dotenv numpy

# Optional (for production features):
# pip install pymongo google-generativeai langchain faiss-cpu
```

#### Start Server

```bash
# Run the server
python feedback_agent_poc.py

# Or explicitly:
uvicorn feedback_agent_poc:app --reload --host 0.0.0.0 --port 8000
```

**Output:**

🚀 Starting Feedback Intelligence Hub Server...
📍 API Docs: <http://localhost:8000/docs>
📍 Health Check: <http://localhost:8000/health>

INFO:     Uvicorn running on <http://0.0.0.0:8000>
INFO:     Application startup complete


## Access API

```bash
# 1. Health Check
curl http://localhost:8000/health

# 2. Ingest Sample Feedback
curl -X POST http://localhost:8000/ingest-feedback \
  -H "Content-Type: application/json" \
  -d '{
    "brand": "ThinkBrand Toothpaste",
    "feedback": "The toothpaste leaves a weird aftertaste.",
    "source": "trustpilot",
    "rating": 2
  }'

# Expected Response:
# {
#   "status": "success",
#   "feedback_id": "fb_20260812140530_001",
#   "issue_type": "Defect",
#   "urgency_score": 7,
#   "alert_status": "IMMEDIATE"
# }

# 3. Run Agent on Mock Data
curl -X POST http://localhost:8000/run-agent

# 4. Get High-Urgency Alerts
curl http://localhost:8000/alerts

# 5. Get Brand Insights
curl "http://localhost:8000/insights?brand=ThinkBrand%20Toothpaste"

# 6. Get Cross-Brand Patterns
curl http://localhost:8000/cross-brand-patterns

# 7. Get System Stats
curl http://localhost:8000/stats
```

#### Interactive API Docs

Open in your browser:
```
http://localhost:8000/docs
```

(Swagger UI - try requests interactively)

---

## 📋 API ENDPOINTS REFERENCE

### 1. **Ingest Feedback**
```
POST /ingest-feedback
```

**Request:**
```json
{
  "brand": "ThinkBrand A",
  "feedback": "The product quality is amazing!",
  "source": "amazon",
  "rating": 5,
  "product_name": "MintyFresh Pro",
  "customer_email": "user@example.com"
}
```

**Response:**
```json
{
  "status": "success",
  "feedback_id": "fb_20260812140530_001",
  "issue_type": "Positive Feedback",
  "urgency_score": 1,
  "alert_status": "ARCHIVE",
  "duplicate_of": null
}
```

---

### 2. **Run Agent**
```
POST /run-agent
```

Processes all mock feedback data (for demo/testing).

**Response:**
```json
{
  "status": "success",
  "processed_count": 6,
  "results": [
    {
      "feedback_id": "fb_20260812140530_001",
      "brand": "ThinkBrand Toothpaste",
      "issue_type": "Defect",
      "urgency_score": 7,
      "alert_status": "IMMEDIATE"
    }
    // ... more results
  ]
}
```

---

### 3. **Get Alerts**
```
GET /alerts
GET /alerts?brand=ThinkBrand%20Toothpaste
```

**Response:**
```json
{
  "total_alerts": 2,
  "alerts": [
    {
      "alert_id": "alert_20260812140530_001",
      "feedback_id": "fb_20260812140530_001",
      "brand": "ThinkBrand Toothpaste",
      "issue_type": "Defect",
      "urgency_score": 7,
      "message": "URGENT: Defect (7/10) - The toothpaste leaves...",
      "created_at": "2026-08-12T14:05:30"
    }
  ]
}
```

---

### 4. **Get Insights**
```
GET /insights
GET /insights?brand=ThinkBrand%20Toothpaste
```

**Response (Single Brand):**
```json
{
  "brand": "ThinkBrand Toothpaste",
  "total_feedback": 3,
  "sentiment_distribution": {
    "Positive": 1,
    "Negative": 2,
    "Neutral": 0
  },
  "top_issues": [
    ["Defect", 2],
    ["Feature Request", 1]
  ],
  "top_categories": [
    ["Taste/Flavor", 1],
    ["Packaging", 1],
    ["Product Quality", 1]
  ],
  "average_urgency": 5.3,
  "pending_alerts": 1
}
```

---

### 5. **Get Cross-Brand Patterns**
```
GET /cross-brand-patterns
```

**Response:**
```json
{
  "total_patterns": 1,
  "patterns": {
    "Defect:Packaging,Design": {
      "affected_brands": ["ThinkBrand Toothpaste", "ThinkBrand Shampoo"],
      "occurrence_count": 2,
      "impact": "MEDIUM"
    }
  }
}
```

---

### 6. **Get System Stats**
```
GET /stats
```

**Response:**
```json
{
  "total_feedback_processed": 6,
  "total_alerts_generated": 2,
  "brands_tracked": 4,
  "average_confidence": 0.901,
  "sentiment_distribution": {
    "positive": 1,
    "negative": 3,
    "neutral": 2
  },
  "alert_distribution": {
    "immediate": 2,
    "daily_digest": 1,
    "archived": 3
  }
}
```

---

### 7. **Get Single Feedback**
```
GET /feedback/{feedback_id}
```

**Example:**
```
GET /feedback/fb_20260812140530_001
```

**Response:**
```json
{
  "feedback_id": "fb_20260812140530_001",
  "brand": "ThinkBrand Toothpaste",
  "feedback_text": "The toothpaste leaves a weird aftertaste.",
  "source": "trustpilot",
  "issue_type": "Defect",
  "sentiment": "Negative",
  "urgency_score": 7,
  "categories": ["Taste/Flavor", "Product Quality"],
  "confidence": 0.94,
  "duplicate_of": null,
  "alert_status": "IMMEDIATE",
  "created_at": "2026-08-12T14:05:30.123456",
  "model_used": "gemini-1.5-flash-mock"
}
```

---

### 8. **Health Check**
```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-08-12T14:05:30.123456",
  "processed_feedback": 6,
  "active_alerts": 2
}
```

---

## 🧪 TESTING THE AGENT

### Test 1: Ingest & Process Single Feedback

```bash
# Send negative feedback
curl -X POST http://localhost:8000/ingest-feedback \
  -H "Content-Type: application/json" \
  -d '{
    "brand": "ThinkBrand X",
    "feedback": "The product broke after one use!",
    "source": "amazon",
    "rating": 1
  }'

# Should return IMMEDIATE alert
# Expected urgency_score: 8-9
```

### Test 2: Duplicate Detection

```bash
# Send first feedback
curl -X POST http://localhost:8000/ingest-feedback \
  -H "Content-Type: application/json" \
  -d '{
    "brand": "ThinkBrand Y",
    "feedback": "Hard to squeeze tube design",
    "source": "trustpilot",
    "rating": 3
  }'

# Send very similar feedback
curl -X POST http://localhost:8000/ingest-feedback \
  -H "Content-Type: application/json" \
  -d '{
    "brand": "ThinkBrand Y",
    "feedback": "The tube is hard to squeeze",
    "source": "google_reviews",
    "rating": 3
  }'

# Second request should have duplicate_of set
```

### Test 3: Cross-Brand Pattern

```bash
# Send same issue from multiple brands
curl -X POST http://localhost:8000/ingest-feedback \
  -H "Content-Type: application/json" \
  -d '{
    "brand": "Brand A",
    "feedback": "Shipment was delayed",
    "source": "support"
  }'

curl -X POST http://localhost:8000/ingest-feedback \
  -H "Content-Type: application/json" \
  -d '{
    "brand": "Brand B",
    "feedback": "Shipment was delayed",
    "source": "support"
  }'

curl -X POST http://localhost:8000/ingest-feedback \
  -H "Content-Type: application/json" \
  -d '{
    "brand": "Brand C",
    "feedback": "Shipment was delayed",
    "source": "support"
  }'

# Check cross-brand patterns
curl http://localhost:8000/cross-brand-patterns
```

---

## 🔧 CONFIGURATION

### Environment Variables (Create `.env` file)

```bash
# MongoDB (for production)
MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/think9?retryWrites=true&w=majority

# Gemini API (for production)
GEMINI_API_KEY=your_gemini_api_key_here

# Vector DB (for production)
VECTOR_DB_URL=http://localhost:6333  # Weaviate

# Slack (for production)
SLACK_BOT_TOKEN=xoxb-your-token
SLACK_CHANNEL_URGENT=#urgent-alerts
SLACK_CHANNEL_DIGEST=#daily-digest

# Email (for production)
SENDGRID_API_KEY=SG.your_key_here
ALERT_EMAIL_FROM=alerts@think9.com

# Environment
ENV=development  # or production
LOG_LEVEL=INFO
```

---

## 📦 PRODUCTION DEPLOYMENT

### Docker Build

```bash
# Build image
docker build -t think9-feedback-hub:0.1.0 .

# Test locally
docker run -p 8000:8000 think9-feedback-hub:0.1.0

# Push to registry
docker push your-registry.azurecr.io/think9-feedback-hub:0.1.0
```

### Kubernetes Deployment

```bash
# Create namespace
kubectl create namespace think9

# Deploy
kubectl apply -f k8s/deployment.yaml -n think9

# Check status
kubectl get pods -n think9
kubectl logs -f deployment/feedback-hub -n think9

# Port forward (for testing)
kubectl port-forward svc/feedback-hub 8000:8000 -n think9
```

---

## 🐛 TROUBLESHOOTING

### Issue: "Module not found" errors

```bash
# Install all dependencies
pip install -r requirements.txt
```

### Issue: Port 8000 already in use

```bash
# Use different port
python feedback_agent_poc.py
# Then access at http://localhost:8001 (or your chosen port)

# Or kill existing process on port 8000
lsof -i :8000
kill -9 <PID>
```

### Issue: Classification taking too long

This is normal for the mock implementation. In production with real Gemini API, expect ~1-2 seconds per feedback.

### Issue: Want to test with real Gemini API

1. Get API key: https://makersuite.google.com/app/apikey
2. Install real dependencies:
   ```bash
   pip install google-generativeai langchain
   ```
3. Uncomment the real implementations in `feedback_agent_poc.py`
4. Set `GEMINI_API_KEY` environment variable
5. Run server

---

## 📊 EXPECTED OUTPUT

After running the demo or calling `/run-agent`, you should see:

✅ 6 feedback items processed  
✅ 2-3 high-urgency alerts generated  
✅ 1-2 cross-brand patterns detected  
✅ Insights aggregated by brand  
✅ Average classification confidence > 85%

---

## 🎯 NEXT STEPS

1. **Review the proposal document** - Understand architecture & strategy
2. **Run the demo** - `python feedback_agent_poc.py demo`
3. **Start the server** - `python feedback_agent_poc.py`
4. **Explore the API** - Try the endpoints above
5. **Read the 30-day roadmap** - Plan for production deployment
6. **Contact me** - rd1538350@gmail.com for questions

---

## 📞 SUPPORT

**Questions?** Reach out to:  
📧 Email: rd1538350@gmail.com  
📱 Phone: +91-9118358910

---

**Happy testing! 🚀**