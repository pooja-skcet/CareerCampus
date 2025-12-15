package com.careercompass.controller;

import com.careercompass.dto.AnalyzeRequest;
import com.careercompass.dto.AnalyzeResponse;
import com.careercompass.dto.QaRequest;
import com.careercompass.dto.QaResponse;
import com.careercompass.model.AnalysisResult;
import com.careercompass.service.AiService;
import com.careercompass.service.AnalysisService;
import com.careercompass.service.TextExtractionService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api")
public class AnalysisController {

    private final AnalysisService analysisService;
    private final TextExtractionService textExtractionService;
    private final AiService aiService;

    public AnalysisController(AnalysisService analysisService,
                              TextExtractionService textExtractionService,
                              AiService aiService) {
        this.analysisService = analysisService;
        this.textExtractionService = textExtractionService;
        this.aiService = aiService;
    }

    @PostMapping(value = "/analyze", consumes = MediaType.APPLICATION_JSON_VALUE)
    public AnalyzeResponse analyzeJson(@Valid @RequestBody AnalyzeRequest request) {
        AnalysisResult result = analysisService.analyze(request.jobDescription(), request.resumeText());
        return analysisService.toResponse(result);
    }

    @PostMapping(value = "/analyze", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public AnalyzeResponse analyzeMultipart(
            @RequestPart(value = "jobDescription", required = false) String jobDescription,
            @RequestPart(value = "resumeText", required = false) String resumeText,
            @RequestPart(value = "jobFile", required = false) MultipartFile jobFile,
            @RequestPart(value = "resumeFile", required = false) MultipartFile resumeFile
    ) {
        String jobText = (jobFile != null && !jobFile.isEmpty())
                ? textExtractionService.extract(jobFile)
                : jobDescription;
        String resumeTextFinal = (resumeFile != null && !resumeFile.isEmpty())
                ? textExtractionService.extract(resumeFile)
                : resumeText;

        AnalysisResult result = analysisService.analyze(
                jobText != null ? jobText : "",
                resumeTextFinal != null ? resumeTextFinal : ""
        );
        return analysisService.toResponse(result);
    }

    @PostMapping(value = "/qa", consumes = MediaType.APPLICATION_JSON_VALUE)
    public QaResponse qa(@Valid @RequestBody QaRequest request) {
        String answer = aiService.answerQuestion(
                request.question(),
                request.resumeSummary(),
                request.jobSummary()
        );
        return new QaResponse(answer);
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<Map<String, String>> handleValidation(MethodArgumentNotValidException ex) {
        Map<String, String> errors = new HashMap<>();
        ex.getBindingResult().getFieldErrors()
                .forEach(error -> errors.put(error.getField(), error.getDefaultMessage()));
        return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(errors);
    }
}

