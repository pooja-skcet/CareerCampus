package com.careercompass.service;

import com.fasterxml.jackson.annotation.JsonProperty;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.client.RestClientException;

import java.util.*;

@Service
public class AiService {

    private final RestTemplate restTemplate;
    private final String aiServiceUrl;

    // Request/Response DTOs for AI service
    private static class TipRequest {
        @JsonProperty("resume_summary")
        public String resumeSummary;
        @JsonProperty("job_summary")
        public String jobSummary;
        @JsonProperty("missing_skills")
        public List<String> missingSkills;
    }

    private static class TipResponse {
        public String tip;
        public String error;
    }

    private static class QaRequest {
        public String question;
        @JsonProperty("resume_summary")
        public String resumeSummary;
        @JsonProperty("job_summary")
        public String jobSummary;
    }

    private static class QaResponse {
        public String answer;
        public String error;
    }

    public AiService(RestTemplate restTemplate, @Value("${ai.service.url:http://localhost:8000}") String aiServiceUrl) {
        this.restTemplate = restTemplate;
        this.aiServiceUrl = aiServiceUrl;
    }

    /**
     * Generates AI-powered tip using FLAN-T5 model
     * Falls back to rule-based tip if AI service is unavailable
     */
    public String buildTip(String resumeSummary, String jobSummary, Set<String> missingSkills) {
        try {
            TipRequest request = new TipRequest();
            request.resumeSummary = resumeSummary != null ? resumeSummary : "";
            request.jobSummary = jobSummary != null ? jobSummary : "";
            request.missingSkills = new ArrayList<>(missingSkills);

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            HttpEntity<TipRequest> entity = new HttpEntity<>(request, headers);
            ResponseEntity<TipResponse> response = restTemplate.postForEntity(
                    aiServiceUrl + "/generate-tip",
                    entity,
                    TipResponse.class
            );

            if (response.getBody() != null && response.getBody().tip != null 
                    && !response.getBody().tip.isBlank()) {
                return response.getBody().tip;
            }
        } catch (RestClientException e) {
            System.err.println("AI service unavailable for tip generation, using fallback: " + e.getMessage());
        } catch (Exception e) {
            System.err.println("Error calling AI service for tip: " + e.getMessage());
        }

        // Fallback to rule-based tip if AI service fails
        if (missingSkills != null && !missingSkills.isEmpty()) {
            String focusSkill = missingSkills.stream().findFirst().orElse("key skills");
            return "Add " + focusSkill + " to your skills section and include a project or work experience that demonstrates your proficiency. Quantify your achievements with specific metrics.";
        } else {
            return "Emphasize measurable impact in your resume. Use specific numbers, percentages, or timeframes to quantify your achievements. Highlight outcomes and results rather than just listing responsibilities.";
        }
    }

    /**
     * Answers user questions using FLAN-T5 model
     * Falls back to rule-based answer if AI service is unavailable
     */
    public String answerQuestion(String question, String resumeSummary, String jobSummary) {
        if (question == null || question.isBlank()) {
            return "Please ask a specific question about your resume or the job requirements for personalized advice.";
        }

        String questionLower = question.toLowerCase().trim();
        
        try {
            QaRequest request = new QaRequest();
            request.question = question.trim();
            request.resumeSummary = resumeSummary != null ? resumeSummary : "";
            request.jobSummary = jobSummary != null ? jobSummary : "";

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            HttpEntity<QaRequest> entity = new HttpEntity<>(request, headers);
            ResponseEntity<QaResponse> response = restTemplate.postForEntity(
                    aiServiceUrl + "/answer-question",
                    entity,
                    QaResponse.class
            );

            if (response.getBody() != null && response.getBody().answer != null 
                    && !response.getBody().answer.isBlank()) {
                String answer = response.getBody().answer.trim();
                // Only return if answer is meaningful (not just error message)
                if (answer.length() > 20 && !answer.toLowerCase().startsWith("error")) {
                    return answer;
                }
            }
        } catch (RestClientException e) {
            System.err.println("AI service unavailable, using fallback: " + e.getMessage());
        } catch (Exception e) {
            System.err.println("Error calling AI service: " + e.getMessage());
        }

        // Improved fallback based on question type
        return generateFallbackAnswer(questionLower, resumeSummary, jobSummary);
    }
    
    /**
     * Generates context-aware fallback answer when AI service is unavailable
     */
    private String generateFallbackAnswer(String questionLower, String resumeSummary, String jobSummary) {
        String jobLower = jobSummary != null ? jobSummary.toLowerCase() : "";
        
        // Extract common skills from job description
        List<String> commonSkills = Arrays.asList(
            "java", "python", "javascript", "react", "spring", "sql", "aws", "docker",
            "kubernetes", "git", "node", "angular", "vue", "typescript", "html", "css",
            "machine learning", "data science", "frontend", "backend", "api", "rest",
            "spring boot", "rtgs", "flask", "django"
        );
        
        List<String> jobSkills = new ArrayList<>();
        for (String skill : commonSkills) {
            if (jobLower.contains(skill)) {
                jobSkills.add(skill);
            }
        }
        
        String skillsMention = "";
        if (!jobSkills.isEmpty()) {
            skillsMention = " such as " + String.join(", ", jobSkills.subList(0, Math.min(5, jobSkills.size())));
        }
        
        // Pattern-based fallback responses
        if (questionLower.contains("what should") || questionLower.contains("what to") 
                || questionLower.contains("update") || questionLower.contains("add") 
                || questionLower.contains("things should") || questionLower.contains("change")) {
            if (jobSummary != null && !jobSummary.isBlank()) {
                return "Based on the job description, focus on adding relevant skills" + skillsMention 
                        + " and experience that match the requirements. Highlight any projects or work that demonstrates these key qualifications. Quantify your achievements with specific numbers or metrics where possible.";
            } else {
                return "Review the job description carefully and identify the key skills and qualifications. Add those to your resume, especially in your skills section and work experience descriptions. Use specific examples from your past projects or roles.";
            }
        }
        
        if (questionLower.contains("ready") || questionLower.contains("qualified") 
                || questionLower.contains("fit") || questionLower.contains("am i ready")) {
            return "Review the job requirements against your current resume. Identify any gaps in skills or experience. If you're missing key qualifications, consider taking online courses, working on relevant projects, or gaining experience through internships or volunteer work before applying.";
        }
        
        if (questionLower.contains("learn") || questionLower.contains("skills")) {
            if (questionLower.contains("data science") || questionLower.contains("data scientist")) {
                return "For data science roles, focus on: Python or R programming, SQL, statistics and mathematics, machine learning, data visualization (Tableau, Power BI), and big data tools (Hadoop, Spark). Also develop domain knowledge in the industry you're targeting.";
            } else if (questionLower.contains("frontend") || questionLower.contains("front-end")) {
                return "For frontend development, learn: HTML, CSS, JavaScript (ES6+), React or Vue.js, responsive design, version control (Git), and build tools. Practice by building projects and creating a portfolio to showcase your work.";
            } else if (questionLower.contains("backend") || questionLower.contains("back-end")) {
                return "For backend development, learn: a programming language (Java, Python, Node.js), databases (SQL and NoSQL), REST APIs, server frameworks, cloud platforms (AWS, Azure), and system design principles.";
            } else if (!jobSkills.isEmpty()) {
                return "For this role, focus on learning: " + String.join(", ", jobSkills.subList(0, Math.min(8, jobSkills.size()))) 
                        + ". Review the job description to identify the most important skills and prioritize learning those. Consider online courses, hands-on projects, and certifications to build your skills.";
            } else {
                return "Review the job description to identify the specific skills required. Focus on learning the technologies and tools mentioned most frequently. Consider online courses, hands-on projects, and certifications to build your skills.";
            }
        }
        
        if (questionLower.contains("email") || questionLower.contains("e-mail") || questionLower.contains("contact")) {
            return "Yes, you should include a professional email address on your resume. Use a professional format (e.g., firstname.lastname@email.com) rather than casual addresses. Make sure your email is active and you check it regularly, as employers will use it to contact you.";
        }
        
        // Generic fallback
        if (!jobSkills.isEmpty()) {
            return "Based on the job description, tailor your resume to highlight relevant skills" + skillsMention 
                    + " and experience. Use specific examples and quantify your achievements. Focus on the qualifications mentioned in the job posting and ensure your resume clearly demonstrates how you meet those requirements.";
        } else {
            return "Based on the job description, tailor your resume to highlight relevant skills and experience. Use specific examples and quantify your achievements. Focus on the qualifications mentioned in the job posting and ensure your resume clearly demonstrates how you meet those requirements.";
        }
    }
}
