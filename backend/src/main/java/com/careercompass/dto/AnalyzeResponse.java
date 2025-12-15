package com.careercompass.dto;

import java.util.List;

public record AnalyzeResponse(
        double score,
        List<String> matchedSkills,
        List<String> missingSkills,
        List<String> suggestions,
        String aiTip,
        String resumeSummary,
        String jobSummary
) {
}

