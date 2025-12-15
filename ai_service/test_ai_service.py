"""
Test script for AI Service
Run this to verify the AI service is working correctly
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")
    return response.status_code == 200

def test_generate_tip():
    """Test tip generation"""
    print("Testing tip generation...")
    payload = {
        "resume_summary": "Experienced Java developer with 5 years of experience in Spring Boot and SQL databases.",
        "job_summary": "Looking for a Java developer with Spring Boot, Docker, and Kubernetes experience.",
        "missing_skills": ["docker", "kubernetes"]
    }
    response = requests.post(f"{BASE_URL}/generate-tip", json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Generated Tip: {result.get('tip', 'N/A')}\n")
    return response.status_code == 200 and 'tip' in result

def test_answer_question():
    """Test Q&A endpoint"""
    print("Testing Q&A...")
    payload = {
        "question": "What should I add to my resume for this role?",
        "resume_summary": "Experienced Java developer with Spring Boot experience.",
        "job_summary": "Looking for Java developer with Docker and Kubernetes."
    }
    response = requests.post(f"{BASE_URL}/answer-question", json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Generated Answer: {result.get('answer', 'N/A')}\n")
    return response.status_code == 200 and 'answer' in result

if __name__ == "__main__":
    print("=" * 50)
    print("AI Service Test Suite")
    print("=" * 50)
    print()
    
    try:
        health_ok = test_health()
        tip_ok = test_generate_tip()
        qa_ok = test_answer_question()
        
        print("=" * 50)
        if health_ok and tip_ok and qa_ok:
            print("✅ All tests passed!")
        else:
            print("❌ Some tests failed")
        print("=" * 50)
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to AI service")
        print("Make sure the AI service is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Error: {e}")



