# Career Compass - Quick Start Guide

## 🚀 Starting All Services

Follow these steps to run the complete application:

### Step 1: Start AI Service (Python)

Open a terminal and run:

```bash
cd ai_service
pip install -r requirements.txt
python ai_service.py
```

**Wait for**: "Model loaded successfully!" message  
**Running on**: http://localhost:8000

> **Note**: First time setup downloads FLAN-T5 model (~300MB). This takes 2-5 minutes.

### Step 2: Start Backend (Spring Boot)

Open a **new terminal** and run:

```bash
cd backend
mvn spring-boot:run
```

**Wait for**: "Started CareerCompassApplication" message  
**Running on**: http://localhost:8080

### Step 3: Start Frontend (React)

Open a **new terminal** and run:

```bash
cd frontend
npm install
npm run dev -- --host
```

**Running on**: http://localhost:5173

### Step 4: Open Application

Open your browser and go to: **http://localhost:5173**

## ✅ Verify Everything Works

1. **AI Service**: Visit http://localhost:8000 - Should see `{"status": "AI Service is running"}`
2. **Backend**: Visit http://localhost:8080/api - Should see error (expected, no GET endpoint)
3. **Frontend**: Visit http://localhost:5173 - Should see Career Compass UI

## 🔧 Troubleshooting

### AI Service Issues

**Problem**: Model download fails  
**Solution**: 
```bash
cd ai_service
pip install --upgrade transformers torch
python ai_service.py
```

**Problem**: Port 8000 already in use  
**Solution**: Change port in `ai_service.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8001)
```
Then update `backend/src/main/resources/application.properties`:
```properties
ai.service.url=http://localhost:8001
```

### Backend Issues

**Problem**: Cannot connect to AI service  
**Solution**: 
- Ensure AI service is running first
- Check `ai.service.url` in `application.properties`
- Backend will use fallback responses if AI service unavailable

**Problem**: Port 8080 already in use  
**Solution**: Change port in `application.properties`:
```properties
server.port=8081
```

### Frontend Issues

**Problem**: Cannot connect to backend  
**Solution**: 
- Ensure backend is running
- Check browser console for CORS errors
- Verify backend URL in frontend console

## 📋 Service Order

**Important**: Start services in this order:
1. AI Service (Python) - Must be first
2. Backend (Spring Boot) - Depends on AI Service
3. Frontend (React) - Depends on Backend

## 🎯 Testing AI Integration

1. Enter a job description and resume
2. Click "Analyze fit"
3. Check the "AI tip" section - Should show AI-generated text (not static)
4. Ask a question in Q&A section - Should get AI-generated answer

If you see static/rule-based responses, the AI service might not be running or connected.

## 💡 Tips

- Keep all three terminals open while developing
- AI service logs show each request it receives
- Backend logs show if AI service calls succeed or fail
- Frontend shows errors in browser console (F12)

---

**Happy Coding! 🚀**



