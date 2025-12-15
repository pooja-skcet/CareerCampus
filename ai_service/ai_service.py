"""
AI Service - FLAN-T5 Model Integration
========================================

This FastAPI service provides AI-powered text generation using Google's FLAN-T5 model.
It handles:
1. Resume improvement tips generation
2. Q&A responses for career advice

The service runs on port 8000 and can be called from Spring Boot backend.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import pipeline
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Career Compass AI Service", version="1.0.0")

# Enable CORS to allow Spring Boot to call this service
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load FLAN-T5 model
# Using 'google/flan-t5-small' for faster inference
# For better quality, use 'google/flan-t5-base' or 'google/flan-t5-large'
print("Loading FLAN-T5 model...")
try:
    model = pipeline(
        "text2text-generation",
        model="google/flan-t5-small",
        device=-1  # -1 for CPU, 0+ for GPU if available
    )
    print("Model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None


class GenerateRequest(BaseModel):
    """Request model for text generation"""
    prompt: str
    max_length: int = 150  # Maximum length of generated text


class TipRequest(BaseModel):
    """Request model for resume tip generation"""
    resume_summary: str
    job_summary: str
    missing_skills: list[str]


class QaRequest(BaseModel):
    """Request model for Q&A"""
    question: str
    resume_summary: str
    job_summary: str


@app.get("/")
def root():
    """Health check endpoint"""
    return {"status": "AI Service is running", "model": "google/flan-t5-small"}


@app.post("/generate-tip")
def generate_tip(request: TipRequest):
    """
    Generate personalized resume improvement tip
    
    Args:
        request: Contains resume summary, job summary, and missing skills
        
    Returns:
        AI-generated tip string
    """
    try:
        if model is None:
            raise ValueError("Model not loaded")
            
        # Clean and prepare context
        resume_clean = clean_text(request.resume_summary[:200]) if request.resume_summary else ""
        job_clean = clean_text(request.job_summary[:200]) if request.job_summary else ""
        
        # Build prompt for tip generation
        if request.missing_skills and len(request.missing_skills) > 0:
            missing_skills_str = ", ".join(request.missing_skills[:3])  # Limit to 3 skills
            skills_context = f"The candidate is missing these skills: {missing_skills_str}. Focus on how to add or highlight these."
        else:
            skills_context = "The candidate has good alignment with the job requirements. Focus on emphasizing impact and achievements."
        
        prompt = f"""Resume summary: {resume_clean}
Job requirements: {job_clean}
{skills_context}
Provide one specific, actionable tip to improve the resume. Be concise and practical:"""

        output = model(
            prompt,
            max_length=150,
            do_sample=True,
            temperature=0.7,
            num_return_sequences=1
        )
        
        tip = output[0]["generated_text"].strip()
        
        # Clean up the tip
        cleanup_phrases = ["Resume summary:", "Job requirements:", "Provide one specific", "actionable tip", "Be concise"]
        for phrase in cleanup_phrases:
            if phrase.lower() in tip.lower():
                idx = tip.lower().rfind(phrase.lower())
                if idx != -1:
                    tip = tip[idx + len(phrase):].strip()
                    tip = tip.lstrip(': -').strip()
        
        # Validate tip quality
        if len(tip) < 20:
            raise ValueError("Tip too short")
        
        logger.info(f"Generated tip: {tip[:100]}")
        return {"tip": tip}
    except Exception as e:
        logger.warning(f"AI tip generation failed: {str(e)}, using fallback")
        # Fallback tip if AI fails
        if request.missing_skills and len(request.missing_skills) > 0:
            fallback_skill = request.missing_skills[0]
            return {
                "tip": f"Add {fallback_skill} to your skills section and include a project or work experience that demonstrates your proficiency with it. Quantify your achievements with specific metrics.",
            }
        else:
            return {
                "tip": "Emphasize measurable impact in your resume. Use specific numbers, percentages, or timeframes to quantify your achievements. Highlight outcomes and results rather than just listing responsibilities.",
            }


@app.post("/answer-question")
def answer_question(request: QaRequest):
    """
    Answer user's question about resume improvement
    
    Args:
        request: Contains question, resume summary, and job summary
        
    Returns:
        AI-generated answer string
    """
    # Clean and extract key information from context
    resume_context = clean_text(request.resume_summary[:300]) if request.resume_summary else ""
    job_context = clean_text(request.job_summary[:300]) if request.job_summary else ""
    question_text = request.question.strip()
    question_lower = question_text.lower()
    
    logger.info(f"Processing question: {question_text[:100]}")
    
    try:
        if model is None:
            raise ValueError("Model not loaded")
            
        # FLAN-T5 works better with explicit instruction-based prompts
        # Use a format that explicitly asks for advice, not resume content
        if resume_context and job_context:
            prompt = f"""You are a career advisor. Answer this question about resume improvement.

Question: {question_text}

Job requirements: {job_context[:200]}
Current resume summary: {resume_context[:200]}

Instructions: Give specific, actionable advice on what to ADD or IMPROVE in the resume. Do NOT repeat or describe what's already in the resume. Focus on recommendations and suggestions. Write a complete answer with multiple sentences."""
        elif job_context:
            prompt = f"""You are a career advisor. Answer this question about resume improvement.

Question: {question_text}

Job requirements: {job_context[:200]}

Instructions: Give specific, actionable advice on what to ADD or IMPROVE in the resume. Focus on recommendations and suggestions. Write a complete answer with multiple sentences."""
        else:
            prompt = f"""You are a career advisor. Answer this question about resume improvement.

Question: {question_text}

Instructions: Give specific, actionable advice on what to ADD or IMPROVE in the resume. Focus on recommendations and suggestions. Write a complete answer with multiple sentences."""

        # Use better parameters for FLAN-T5 - increase max_length for complete answers
        output = model(
            prompt,
            max_length=400,  # Increased for more complete answers
            do_sample=True,
            temperature=0.8,  # Slightly higher for more natural responses
            num_return_sequences=1,
            top_p=0.95,
            repetition_penalty=1.3  # Stronger penalty for repetition
        )
        
        answer = output[0]["generated_text"].strip()
        logger.info(f"Generated answer (length: {len(answer)}): {answer[:150]}")
        
        # Clean up the answer - remove any prompt artifacts
        cleanup_phrases = [
            "Question:", "Context:", "Task:", "Answer:", "Resume Summary:", 
            "Job Description:", "User Question:", "Provide a complete answer",
            "actionable advice:", "Job description:", "Resume summary:",
            "Answer this resume question:", "The job requires", "The resume shows",
            "You are a career advisor", "Instructions:", "Current resume summary:",
            "Job requirements:", "Give specific", "Do NOT repeat"
        ]
        for phrase in cleanup_phrases:
            if phrase.lower() in answer.lower():
                idx = answer.lower().rfind(phrase.lower())
                if idx != -1:
                    answer = answer[idx + len(phrase):].strip()
                    answer = answer.lstrip(': -').strip()
        
        # Check if answer is just resume content (too similar to resume context)
        if resume_context:
            resume_words = set(resume_context.lower().split())
            answer_words = set(answer.lower().split())
            # Remove common words
            common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'}
            resume_words = resume_words - common_words
            answer_words = answer_words - common_words
            # Check overlap
            if len(resume_words) > 0:
                overlap = len(resume_words.intersection(answer_words))
                overlap_ratio = overlap / len(resume_words) if len(resume_words) > 0 else 0
                # If more than 40% of resume words appear in answer, it's likely just resume content
                if overlap_ratio > 0.4 and len(answer_words) < 20:
                    logger.warning(f"Answer appears to be resume content (overlap: {overlap_ratio:.2f}): {answer[:100]}")
                    raise ValueError("Answer appears to be resume content, not advice")
        
        # Remove incomplete sentences (ending with just colons or dots)
        answer = answer.rstrip('.:')
        # Remove trailing colons that indicate incomplete answers
        if answer.endswith(':'):
            answer = answer[:-1].strip()
        # Remove trailing dots that might indicate truncation
        if answer.endswith('...') or answer.endswith('..'):
            answer = answer.rstrip('.')
        
        # Basic validation - check for incomplete answers
        words = answer.split()
        
        # Reject if answer is too short
        if len(answer) < 30:
            logger.warning(f"Answer too short: {answer}")
            raise ValueError("Answer too short")
        
        # Check for incomplete answers - common patterns
        # Pattern 1: Ends with colon (incomplete list or statement)
        if answer.endswith(':'):
            logger.warning(f"Answer ends with colon (incomplete): {answer[:100]}")
            raise ValueError("Answer appears incomplete")
        
        # Pattern 2: No sentence-ending punctuation and too short
        has_sentence_end = '.' in answer or '!' in answer or '?' in answer
        if not has_sentence_end and len(words) < 15:
            logger.warning(f"Answer lacks sentence structure: {answer[:100]}")
            raise ValueError("Answer lacks sentence structure")
        
        # Pattern 3: Looks like just a topic header (e.g., "Projects to digitize student data:")
        # If it's very short and has a colon or ends abruptly
        if len(words) <= 8 and (':' in answer or len(answer) < 50):
            logger.warning(f"Answer looks like incomplete header: {answer[:100]}")
            raise ValueError("Answer appears incomplete")
        
        # Pattern 4: Multiple trailing dots (truncation indicator)
        if answer.endswith('...') or answer.count('...') > 1:
            logger.warning(f"Answer appears truncated: {answer[:100]}")
            raise ValueError("Answer appears truncated")
        
        # Pattern 5: Check if answer contains advice words first (needed for Pattern 6)
        advice_words = ['should', 'add', 'include', 'focus', 'improve', 'enhance', 'consider', 
                       'recommend', 'suggest', 'highlight', 'emphasize', 'ensure', 'make sure',
                       'try', 'aim', 'target', 'prioritize', 'develop', 'learn', 'gain',
                       'based on', 'consider adding', 'you should', 'focus on', 'make sure to',
                       'it would', 'be helpful', 'recommendation', 'suggestion']
        has_advice = any(word in answer.lower() for word in advice_words)
        
        # Pattern 6: Answer looks like resume content (starts with action verbs that describe work)
        # Common resume action verbs that shouldn't start advice
        resume_action_verbs = ['built', 'developed', 'created', 'designed', 'implemented', 'managed', 
                              'led', 'worked', 'used', 'utilized', 'applied', 'performed', 'achieved',
                              'using', 'digitize', 'digitized', 'working', 'developing', 'leetcode',
                              'project', 'projects', 'built a', 'developed a', 'created a']
        first_words = [w.lower().strip('.,!?;:') for w in answer.split()[:5]]  # Check first 5 words
        first_words_str = ' '.join(first_words)
        # Check if answer starts with resume-style content
        if any(verb in first_words_str for verb in resume_action_verbs):
            # If it's short or doesn't have advice words, it's likely resume content
            if len(words) < 20 or not has_advice:
                logger.warning(f"Answer starts with resume-style content: {answer[:100]}")
                raise ValueError("Answer appears to be resume content, not advice")
        
        # Pattern 7: Answer doesn't contain advice words
        if not has_advice and len(words) < 30:
            logger.warning(f"Answer lacks advice keywords: {answer[:100]}")
            raise ValueError("Answer lacks advice keywords")
        
        # Check for obvious repetition (same word 5+ times in short answer)
        if len(words) > 0:
            word_counts = {}
            for word in words:
                word_lower = word.lower().strip('.,!?;:')
                if len(word_lower) > 3:  # Only check meaningful words
                    word_counts[word_lower] = word_counts.get(word_lower, 0) + 1
            max_repeats = max(word_counts.values()) if word_counts else 0
            if max_repeats > 5 and len(words) < 30:
                logger.warning(f"Answer appears repetitive: {answer[:100]}")
                raise ValueError("Answer appears repetitive")
        
        # Ensure answer has at least one complete sentence
        if '.' not in answer and '!' not in answer and '?' not in answer:
            # Try to add a period if it's a reasonable length
            if len(words) > 15:
                answer = answer.rstrip('.,:;') + '.'
            else:
                logger.warning(f"Answer lacks sentence structure: {answer[:100]}")
                raise ValueError("Answer lacks sentence structure")
        
        # If answer looks reasonable, return it
        logger.info(f"Returning valid answer: {answer[:100]}...")
        return {"answer": answer}
        
    except Exception as e:
        logger.warning(f"AI generation failed: {str(e)}, using fallback")
        # Smart fallback based on question type - improved context awareness
        job_lower = job_context.lower() if job_context else ""
        resume_lower = resume_context.lower() if resume_context else ""
        
        # Extract key skills/technologies from job description for more specific answers
        common_skills = [
            "java", "python", "javascript", "react", "spring", "sql", "aws", "docker", 
            "kubernetes", "git", "node", "angular", "vue", "typescript", "html", "css",
            "machine learning", "data science", "frontend", "backend", "api", "rest",
            "spring boot", "node.js", "express", "mongodb", "postgres", "mysql",
            "rtgs", "flask", "django", "tensorflow", "pytorch",
            "pandas", "numpy", "scikit-learn", "tableau", "power bi", "excel"
        ]
        job_skills = []
        for skill in common_skills:
            if skill in job_lower:
                job_skills.append(skill)
        
        skills_mention = ""
        if job_skills:
            skills_mention = f" such as {', '.join(job_skills[:5])}"
        
        # Generate intelligent fallback based on question patterns
        # Always provide complete, actionable answers
        if "what should" in question_lower or "what to" in question_lower or "update" in question_lower or "add" in question_lower or "things should" in question_lower or "change" in question_lower:
            if job_context:
                answer_text = f"Based on the job description, focus on adding relevant skills{skills_mention} and experience that match the requirements. "
                if resume_context:
                    answer_text += "Review your current resume and identify gaps between what's required and what you have. "
                answer_text += "Highlight any projects or work experience that demonstrates these key qualifications. Quantify your achievements with specific numbers, percentages, or timeframes where possible. Ensure your resume clearly shows how your background aligns with the role and addresses the job requirements."
                return {"answer": answer_text}
            else:
                return {
                    "answer": "Review the job description carefully and identify the key skills and qualifications mentioned. Add those to your resume, especially in your skills section and work experience descriptions. Use specific examples from your past projects or roles that demonstrate these qualifications. Make sure each skill is backed by concrete experience or projects."
                }
        
        elif "ready" in question_lower or "qualified" in question_lower or "fit" in question_lower or "am i ready" in question_lower:
            if job_skills:
                answer_text = f"To assess your readiness, compare your resume against the job requirements. The role requires skills{skills_mention}. "
            else:
                answer_text = "To assess your readiness, compare your resume against the job requirements. "
            answer_text += "Review each requirement and check if you have matching experience or skills. If you're missing key qualifications, consider taking online courses, working on relevant projects, or gaining experience through internships before applying."
            return {"answer": answer_text}
        
        elif "learn" in question_lower or "skills" in question_lower:
            if "data science" in question_lower or "data scientist" in question_lower or "data analyst" in question_lower:
                return {
                    "answer": "For data science roles, focus on learning: Python or R programming, SQL, statistics and mathematics, machine learning, data visualization (Tableau, Power BI), and big data tools (Hadoop, Spark). Also develop domain knowledge in the industry you're targeting. Practice with real datasets and build a portfolio of projects."
                }
            elif "frontend" in question_lower or "front-end" in question_lower or "front end" in question_lower:
                return {
                    "answer": "For frontend development, learn: HTML, CSS, JavaScript (ES6+), React or Vue.js, responsive design, version control (Git), and build tools. Practice by building projects and creating a portfolio to showcase your work. Understand modern frameworks and state management."
                }
            elif "backend" in question_lower or "back-end" in question_lower or "back end" in question_lower:
                return {
                    "answer": "For backend development, learn: a programming language (Java, Python, Node.js), databases (SQL and NoSQL), REST APIs, server frameworks, cloud platforms (AWS, Azure), and system design principles. Understand authentication, security, and scalability."
                }
            else:
                # Extract skills from job description
                if job_skills:
                    return {
                        "answer": f"For this role, focus on learning: {', '.join(job_skills[:8])}. Review the job description to identify the most important skills and prioritize learning those. Consider online courses, hands-on projects, and certifications to build your skills."
                    }
                else:
                    return {
                        "answer": "Review the job description to identify the specific skills required. Focus on learning the technologies and tools mentioned most frequently. Consider online courses, hands-on projects, and certifications to build your skills."
                    }
        
        elif "can i" in question_lower or "should i" in question_lower or "include" in question_lower:
            if "machine learning" in question_lower or "ml" in question_lower:
                if "data" in job_lower or "analyst" in job_lower or "scientist" in job_lower:
                    return {
                        "answer": "Yes, machine learning is highly relevant for data science roles. Include it in your skills section and provide specific examples of ML projects, algorithms you've used, or tools like TensorFlow, scikit-learn, or PyTorch."
                    }
                else:
                    return {
                        "answer": "Machine learning can be included if you have relevant experience or projects. However, make sure it's relevant to the job description. If the role doesn't require ML, focus on the skills that are specifically mentioned in the job posting."
                    }
            else:
                return {
                    "answer": "Yes, you can include it if it's relevant to the role and you have genuine experience with it. Make sure to provide context - mention specific projects, tools, or achievements related to that skill."
                }
        
        elif "email" in question_lower or "e-mail" in question_lower or "contact" in question_lower:
            return {
                "answer": "Yes, you should include a professional email address on your resume. Use a professional format (e.g., firstname.lastname@email.com) rather than casual addresses. Make sure your email is active and you check it regularly, as employers will use it to contact you."
            }
        
        else:
            # Generic helpful fallback with context
            if job_skills:
                return {
                    "answer": f"Based on the job description, tailor your resume to highlight relevant skills{skills_mention} and experience. Use specific examples and quantify your achievements. Focus on the qualifications mentioned in the job posting and ensure your resume clearly demonstrates how you meet those requirements."
                }
            else:
                return {
                    "answer": "Based on the job description, tailor your resume to highlight relevant skills and experience. Use specific examples and quantify your achievements. Focus on the qualifications mentioned in the job posting and ensure your resume clearly demonstrates how you meet those requirements."
                }


def clean_text(text):
    """Remove common resume header/footer artifacts and clean text"""
    if not text:
        return ""
    # Remove common separators and artifacts
    text = text.replace("|", " ").replace("  ", " ")
    # Remove email patterns that might be in headers
    import re
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', text)
    # Remove phone patterns
    text = re.sub(r'\+\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}', '', text)
    # Remove repeated words (like "GitHub | GitHub")
    words = text.split()
    cleaned_words = []
    prev_word = None
    for word in words:
        if word.lower() != prev_word:
            cleaned_words.append(word)
            prev_word = word.lower()
    return " ".join(cleaned_words).strip()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
