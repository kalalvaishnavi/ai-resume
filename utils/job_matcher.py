import re


# Common words that should not count as useful job keywords.
STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "our",
    "that",
    "the",
    "this",
    "to",
    "with",
    "you",
    "your",
    "we",
    "will",
}


def compare_resume_to_job(resume_text, job_description):
    """Compare resume text with a job description using keyword matching."""
    # Make sure both text inputs are available before comparing.
    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text is empty. Please upload a readable PDF.")

    if not job_description or not job_description.strip():
        raise ValueError("Please paste a job description before matching.")

    # Extract clean keyword lists from both resume and job description.
    resume_keywords = _extract_keywords(resume_text)
    job_keywords = _extract_keywords(job_description)

    if not job_keywords:
        raise ValueError("The job description does not contain enough keywords to compare.")

    # Find which job keywords are present or missing in the resume.
    matching_keywords = sorted(job_keywords.intersection(resume_keywords))
    missing_keywords = sorted(job_keywords.difference(resume_keywords))

    # Calculate a simple percentage based on matched job-description keywords.
    match_score = round((len(matching_keywords) / len(job_keywords)) * 100)

    # Keep the displayed lists readable for the user.
    top_matching_keywords = matching_keywords[:20]
    top_missing_keywords = missing_keywords[:20]

    return {
        "match_score": match_score,
        "matching_keywords": top_matching_keywords,
        "missing_keywords": top_missing_keywords,
        "suggestions": _build_suggestions(match_score, top_missing_keywords),
    }


def _extract_keywords(text):
    """Extract useful lowercase keywords from a block of text."""
    # Find words with letters, numbers, plus signs, periods, or hash symbols.
    words = re.findall(r"[a-zA-Z0-9+#.]+", text.lower())

    # Remove very short words and common stopwords.
    return {
        word
        for word in words
        if len(word) > 2 and word not in STOPWORDS
    }


def _build_suggestions(match_score, missing_keywords):
    """Create practical suggestions based on the match score and missing keywords."""
    suggestions = []

    if match_score >= 75:
        suggestions.append("Your resume has a strong keyword match for this job description.")
    elif match_score >= 45:
        suggestions.append("Your resume has a moderate match. Add more relevant job keywords naturally.")
    else:
        suggestions.append("Your resume needs stronger alignment with this job description.")

    if missing_keywords:
        suggestions.append(
            "Add missing keywords where they honestly match your experience, especially in skills, projects, and work experience."
        )
        suggestions.append(
            f"Consider including important missing terms such as: {', '.join(missing_keywords[:8])}."
        )

    suggestions.append("Use measurable achievements to show impact, not just responsibilities.")
    suggestions.append("Keep wording close to the job description while staying truthful.")

    return suggestions
