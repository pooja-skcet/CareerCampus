# FLAN-T5 AI Integration Guide

## Overview

This project now uses **Google's FLAN-T5-small** model for AI-powered resume analysis and Q&A. The AI service runs as a separate Python FastAPI service that Spring Boot calls via REST API.

## Architecture

```
┌─────────────────┐
│   Frontend      │  React (Port 5173)
│   (User UI)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Backend       │  Spring Boot (Port 8080)
│   (Java)        │
│                 │
│  AiService      │───HTTP REST───┐
│  (calls AI)     │                │
└─────────────────┘                │
                                   ▼
                          ┌─────────────────┐
                          │  AI Service     │  FastAPI (Port 8000)
                          │  (Python)       │
                          │                 │
                          │  FLAN-T5 Model  │
                          └─────────────────┘
```

## How It Works

### 1. Resume Analysis Flow

```
User submits resume + job description
    ↓
Backend extracts skills, calculates score
    ↓
Backend calls AiService.buildTip()
    ↓
AiService sends HTTP POST to Python service
    ↓
Python service uses FLAN-T5 to generate tip
    ↓
Tip returned to backend → frontend → user
```

### 2. Q&A Flow

```
User asks question
    ↓
Backend calls AiService.answerQuestion()
    ↓
AiService sends HTTP POST to Python service
    ↓
Python service uses FLAN-T5 to generate answer
    ↓
Answer returned to backend → frontend → user
```

## Files Changed/Added

### New Files

1. **`ai_service/ai_service.py`** - Python FastAPI service with FLAN-T5
2. **`ai_service/requirements.txt`** - Python dependencies
3. **`ai_service/README.md`** - AI service documentation
4. **`ai_service/test_ai_service.py`** - Test script
5. **`backend/src/main/java/com/careercompass/config/RestTemplateConfig.java`** - HTTP client config

### Modified Files

1. **`backend/src/main/java/com/careercompass/service/AiService.java`**
   - Now calls Python API instead of rule-based logic
   - Includes fallback to rule-based if AI service unavailable

2. **`backend/src/main/resources/application.properties`**
   - Added `ai.service.url` configuration

3. **`README.md`** - Updated with AI integration instructions

## AI Service Endpoints

### POST `/generate-tip`

**Request:**
```json
{
  "resume_summary": "Experienced Java developer...",
  "job_summary": "Looking for Spring Boot developer...",
  "missing_skills": ["docker", "kubernetes"]
}
```

**Response:**
```json
{
  "tip": "AI-generated personalized tip..."
}
```

### POST `/answer-question`

**Request:**
```json
{
  "question": "What should I add for this role?",
  "resume_summary": "Experienced Java developer...",
  "job_summary": "Looking for Spring Boot developer..."
}
```

**Response:**
```json
{
  "answer": "AI-generated answer..."
}
```

## Fallback Behavior

If the AI service is unavailable (not running, network error, etc.), the system automatically falls back to rule-based responses:

- **Tips**: Generic template-based suggestions
- **Q&A**: Basic rule-based answers

This ensures the application continues to work even if the AI service is down.

## Configuration

### AI Service URL

Configure in `backend/src/main/resources/application.properties`:

```properties
ai.service.url=http://localhost:8000
```

### Model Selection

Change model in `ai_service/ai_service.py`:

```python
# Current: flan-t5-small (fast, ~300MB)
model = pipeline("text2text-generation", model="google/flan-t5-small")

# Options:
# "google/flan-t5-small"  - Fastest, good for development
# "google/flan-t5-base"    - Better quality, slower
# "google/flan-t5-large"   - Best quality, slowest
```

## Testing

### Test AI Service Directly

```bash
cd ai_service
python test_ai_service.py
```

### Test from Backend

1. Start AI service: `python ai_service.py`
2. Start backend: `mvn spring-boot:run`
3. Use the frontend to analyze a resume
4. Check backend logs for AI service calls

### Verify AI is Working

**Signs AI is working:**
- Tips are personalized and context-aware
- Q&A answers are different for different questions
- Responses mention specific skills from the job/resume

**Signs fallback is active:**
- Generic template responses
- Same answer for different questions
- Backend logs show connection errors

## Performance Considerations

### Model Size

- **flan-t5-small**: ~300MB, fast inference (~1-2 seconds)
- **flan-t5-base**: ~900MB, slower inference (~3-5 seconds)
- **flan-t5-large**: ~3GB, slowest inference (~5-10 seconds)

### Optimization Tips

1. **Use small model for development** - Faster iteration
2. **Upgrade to base/large for production** - Better quality
3. **Add caching** - Cache common responses
4. **Use GPU** - Change `device=-1` to `device=0` if GPU available

## Troubleshooting

### AI Service Won't Start

**Problem**: Model download fails  
**Solution**: 
```bash
pip install --upgrade transformers torch
python -c "from transformers import pipeline; pipeline('text2text-generation', model='google/flan-t5-small')"
```

### Backend Can't Connect to AI Service

**Problem**: Connection refused  
**Solution**:
1. Verify AI service is running: `curl http://localhost:8000/`
2. Check `ai.service.url` in `application.properties`
3. Check firewall/network settings

### Slow Responses

**Problem**: AI responses take too long  
**Solution**:
1. Use smaller model (flan-t5-small)
2. Reduce `max_length` in prompts
3. Use GPU if available
4. Add request timeout handling

### Memory Issues

**Problem**: Out of memory errors  
**Solution**:
1. Use smaller model
2. Reduce batch size
3. Close other applications
4. Use CPU instead of GPU

## Future Enhancements

1. **Caching**: Cache common AI responses
2. **Batch Processing**: Process multiple requests together
3. **Model Fine-tuning**: Fine-tune on resume/job data
4. **Better Prompts**: Optimize prompts for better results
5. **Streaming**: Stream responses for better UX
6. **Multiple Models**: Use different models for different tasks

## Resources

- [FLAN-T5 Model Card](https://huggingface.co/google/flan-t5-small)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Transformers Library](https://huggingface.co/docs/transformers/)

---

**Integration Complete! 🎉**

The AI service is now fully integrated and ready to provide intelligent, personalized resume analysis and Q&A responses.



