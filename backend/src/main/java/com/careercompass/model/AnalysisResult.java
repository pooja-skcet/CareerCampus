package com.careercompass.model;

import java.util.List;

public record AnalysisResult(
        double score,
        List<String> matchedSkills,
        List<String> missingSkills,
        List<String> suggestions,
        String aiTip,
        String resumeSummary,
        String jobSummary
) {
}

