package com.careercompass.service;

import org.springframework.stereotype.Service;

import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

@Service
public class SkillExtractor {

    private static final Pattern SPLITTER = Pattern.compile("[^a-zA-Z0-9+#]+");

    private static final Set<String> DEFAULT_SKILLS = Set.of(
            "java", "python", "javascript", "typescript", "spring", "spring boot",
            "react", "node", "sql", "mysql", "postgres", "mongodb", "aws", "azure",
            "gcp", "docker", "kubernetes", "git", "html", "css", "tailwind",
            "data analysis", "machine learning", "pandas", "numpy", "spark",
            "hadoop", "excel", "communication", "leadership", "problem solving"
    );

    public Set<String> extractSkills(String text) {
        if (text == null || text.isBlank()) {
            return Set.of();
        }
        String normalized = text.toLowerCase(Locale.ROOT);

        Set<String> tokens = Arrays.stream(SPLITTER.split(normalized))
                .filter(token -> token.length() > 1)
                .collect(Collectors.toSet());

        Set<String> matched = new HashSet<>();
        for (String skill : DEFAULT_SKILLS) {
            if (skill.contains(" ")) {
                if (normalized.contains(skill)) {
                    matched.add(skill);
                }
            } else if (tokens.contains(skill)) {
                matched.add(skill);
            }
        }
        return matched;
    }

    public List<String> toList(Set<String> skills) {
        return skills.stream().sorted().toList();
    }
}

