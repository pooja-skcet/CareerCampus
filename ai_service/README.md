# AI Service - FLAN-T5 Integration

This Python FastAPI service provides AI-powered text generation using Google's FLAN-T5 model.

## Setup

### 1. Install Python Dependencies

```bash
cd ai_service
pip install -r requirements.txt
```

**Note**: The first run will download the FLAN-T5 model (~300MB), which may take a few minutes.

### 2. Run the Service

```bash
python ai_service.py
```

Or using uvicorn directly:

```bash
uvicorn ai_service:app --reload --port 8000
```

The service will be available at `http://localhost:8000`

## API Endpoints

### Health Check
```
GET http://localhost:8000/
```

### Generate Tip
```
POST http://localhost:8000/generate-tip
Content-Type: application/json

{
  "resume_summary": "Experienced Java developer...",
  "job_summary": "Looking for Spring Boot developer...",
  "missing_skills": ["docker", "kubernetes"]
}
```

### Answer Question
```
POST http://localhost:8000/answer-question
Content-Type: application/json

{
  "question": "What should I add for this role?",
  "resume_summary": "Experienced Java developer...",
  "job_summary": "Looking for Spring Boot developer..."
}
```

## Model Options

The service uses `google/flan-t5-small` by default. You can change it in `ai_service.py`:

- **flan-t5-small**: Fastest, ~300MB (current)
- **flan-t5-base**: Better quality, ~900MB
- **flan-t5-large**: Best quality, ~3GB

## Troubleshooting

### Model Download Issues
If the model download fails, you can manually download it:
```python
from transformers import pipeline
model = pipeline("text2text-generation", model="google/flan-t5-small")
```

### Memory Issues
If you run out of memory, use the smaller model or reduce batch size.

### Port Already in Use
Change the port in `ai_service.py` or use:
```bash
uvicorn ai_service:app --port 8001
```



