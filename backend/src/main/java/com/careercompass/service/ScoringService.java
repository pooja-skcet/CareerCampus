package com.careercompass.service;

import org.springframework.stereotype.Service;

import java.util.Map;
import java.util.Set;

@Service
public class ScoringService {

    private final Map<String, Double> weightMap = Map.of(
            "java", 1.2,
            "python", 1.2,
            "spring", 1.2,
            "react", 1.2,
            "docker", 1.1,
            "kubernetes", 1.1
    );

    public double score(Set<String> required, Set<String> candidate) {
        if (required.isEmpty()) {
            return 0.0;
        }
        double totalWeight = required.stream()
                .mapToDouble(skill -> weightMap.getOrDefault(skill, 1.0))
                .sum();
        double matchedWeight = required.stream()
                .filter(candidate::contains)
                .mapToDouble(skill -> weightMap.getOrDefault(skill, 1.0))
                .sum();
        double rawScore = matchedWeight / totalWeight * 10.0;
        return Math.min(10.0, Math.round(rawScore * 10.0) / 10.0);
    }
}

