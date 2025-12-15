package com.careercompass.dto;

import jakarta.validation.constraints.NotBlank;

public record AnalyzeRequest(
        @NotBlank(message = "Job description is required")
        String jobDescription,
        @NotBlank(message = "Resume text is required")
        String resumeText
) {
}

