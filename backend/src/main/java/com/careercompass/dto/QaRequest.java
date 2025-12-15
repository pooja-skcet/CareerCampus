package com.careercompass.dto;

import jakarta.validation.constraints.NotBlank;

public record QaRequest(
        @NotBlank(message = "Question is required")
        String question,
        String resumeSummary,
        String jobSummary
) {
}

