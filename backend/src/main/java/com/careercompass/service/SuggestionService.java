package com.careercompass.service;

import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;

@Service
public class SuggestionService {

    public List<String> buildSuggestions(Set<String> missingSkills, Set<String> requiredSkills, double score) {
        List<String> tips = new ArrayList<>();
        
        // If no skills were extracted from job description, provide general advice
        if (requiredSkills.isEmpty()) {
            tips.add("Ensure your resume includes relevant technical skills and experience mentioned in the job description.");
            tips.add("Review the job posting carefully and add any missing qualifications to your resume.");
            return tips;
        }
        
        // If score is 0, provide specific guidance (limit to top 3-4 skills)
        if (score == 0.0 && !missingSkills.isEmpty()) {
            tips.add("Your resume needs significant updates to match the job requirements. Focus on adding the most critical missing skills.");
            int count = 0;
            for (String skill : missingSkills) {
                if (count >= 3) break; // Limit to top 3 most important
                tips.add("Add " + skill + " to your skills section and include relevant projects or experience.");
                count++;
            }
            return tips;
        }
        
        // Normal case: provide suggestions for missing skills (limit to avoid repetition)
        int count = 0;
        int maxSuggestions = Math.min(missingSkills.size(), 4); // Max 4 suggestions
        for (String skill : missingSkills) {
            if (count >= maxSuggestions) break;
            tips.add("Highlight " + skill + " in your skills section and include a project or experience that demonstrates proficiency.");
            count++;
        }
        
        // If no missing skills and score is good, provide enhancement tips
        if (tips.isEmpty() && score > 0) {
            tips.add("Great alignment! Emphasize measurable impact and outcomes in your resume.");
            tips.add("Quantify your achievements with specific numbers, percentages, or timeframes.");
        }
        
        return tips;
    }
}

