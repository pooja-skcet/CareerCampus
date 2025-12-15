package com.careercompass.service;

import com.careercompass.dto.AnalyzeResponse;
import com.careercompass.model.AnalysisResult;
import org.springframework.stereotype.Service;

import java.util.Set;

@Service
public class AnalysisService {

    private final SkillExtractor skillExtractor;
    private final ScoringService scoringService;
    private final SuggestionService suggestionService;
    private final AiService aiService;

    public AnalysisService(SkillExtractor skillExtractor,
                           ScoringService scoringService,
                           SuggestionService suggestionService,
                           AiService aiService) {
        this.skillExtractor = skillExtractor;
        this.scoringService = scoringService;
        this.suggestionService = suggestionService;
        this.aiService = aiService;
    }

    public AnalysisResult analyze(String jobText, String resumeText) {
        Set<String> requiredSkills = skillExtractor.extractSkills(jobText);
        Set<String> resumeSkills = skillExtractor.extractSkills(resumeText);
        double score = scoringService.score(requiredSkills, resumeSkills);
        Set<String> matched = resumeSkills.stream()
                .filter(requiredSkills::contains)
                .collect(java.util.stream.Collectors.toSet());
        Set<String> missing = requiredSkills.stream()
                .filter(skill -> !matched.contains(skill))
                .collect(java.util.stream.Collectors.toSet());

        String resumeSummary = summarize(resumeText);
        String jobSummary = summarize(jobText);

        var tips = suggestionService.buildSuggestions(missing, requiredSkills, score);
        String aiTip = aiService.buildTip(resumeSummary, jobSummary, missing);

        return new AnalysisResult(
                score,
                skillExtractor.toList(matched),
                skillExtractor.toList(missing),
                tips,
                aiTip,
                resumeSummary,
                jobSummary
        );
    }

    public AnalyzeResponse toResponse(AnalysisResult result) {
        return new AnalyzeResponse(
                result.score(),
                result.matchedSkills(),
                result.missingSkills(),
                result.suggestions(),
                result.aiTip(),
                result.resumeSummary(),
                result.jobSummary()
        );
    }

    private String summarize(String text) {
        if (text == null || text.isBlank()) {
            return "";
        }
        // Clean the text - remove common resume header/footer artifacts
        String cleaned = cleanResumeText(text);
        String trimmed = cleaned.trim();
        // Take a meaningful chunk, not just first 320 chars
        // Try to get a complete sentence
        if (trimmed.length() > 320) {
            int lastPeriod = trimmed.lastIndexOf('.', 320);
            int lastSpace = trimmed.lastIndexOf(' ', 320);
            int cutPoint = Math.max(lastPeriod, lastSpace);
            if (cutPoint > 100) { // Only if we found a reasonable break point
                return trimmed.substring(0, cutPoint + 1) + "...";
            }
            return trimmed.substring(0, 320) + "...";
        }
        return trimmed;
    }
    
    private String cleanResumeText(String text) {
        if (text == null || text.isBlank()) {
            return "";
        }
        // Remove common separators that create artifacts
        String cleaned = text.replace("|", " ").replace("  ", " ");
        // Remove repeated words (like "GitHub | GitHub")
        String[] words = cleaned.split("\\s+");
        StringBuilder result = new StringBuilder();
        String prevWord = null;
        for (String word : words) {
            if (!word.equalsIgnoreCase(prevWord)) {
                result.append(word).append(" ");
                prevWord = word;
            }
        }
        return result.toString().trim();
    }
}

