def analyze_resume(resume_text, target_role):
    """Return a realistic mock resume analysis for the selected role."""
    # Check that the app received usable resume text.
    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text is empty. Please upload a readable PDF.")

    # Check that a target role was selected.
    if not target_role:
        raise ValueError("Please select a target role before analyzing the resume.")

    # Normalize the resume text so simple keyword checks are easier.
    lower_resume_text = resume_text.lower()

    # These role-specific keywords help create a realistic mock ATS score.
    role_keywords = {
        "Software Engineer": ["python", "java", "javascript", "api", "database", "git"],
        "Data Analyst": ["sql", "excel", "power bi", "tableau", "dashboard", "analytics"],
        "Data Scientist": ["python", "machine learning", "statistics", "pandas", "model", "data"],
        "AI Engineer": ["python", "machine learning", "deep learning", "llm", "pytorch", "tensorflow"],
        "Product Manager": ["roadmap", "stakeholder", "user research", "metrics", "agile", "strategy"],
    }

    expected_keywords = role_keywords.get(target_role, [])

    # Count how many target-role keywords appear in the resume.
    matched_keywords = [
        keyword for keyword in expected_keywords if keyword in lower_resume_text
    ]
    missing_keywords = [
        keyword for keyword in expected_keywords if keyword not in lower_resume_text
    ]

    # Create a simple mock ATS score from keyword match rate and resume length.
    keyword_score = int((len(matched_keywords) / len(expected_keywords)) * 50)
    length_score = 25 if len(resume_text.split()) >= 250 else 15
    formatting_score = 20 if any(char.isdigit() for char in resume_text) else 10
    ats_score = min(keyword_score + length_score + formatting_score, 100)

    strengths = [
        "The resume text was extracted successfully and is readable.",
        "The candidate appears to have experience that can be shaped toward the selected role.",
        "The resume includes enough information to begin improving it for ATS screening.",
    ]
    weaknesses = [
        "Some achievements may need stronger numbers, outcomes, or business impact.",
        "Skills and tools may need to be grouped more clearly.",
        "Bullet points should focus more on results instead of only responsibilities.",
    ]
    suggestions = [
        "Add role-specific keywords naturally throughout the skills, experience, and project sections.",
        "Rewrite bullet points using action verbs and measurable results.",
        f"Include tools, technologies, certifications, or project outcomes relevant to {target_role}.",
        "Keep formatting simple so ATS systems can read the resume easily.",
        "Add a short professional summary tailored to the selected role.",
    ]
    interview_questions = [
        "Tell me about yourself and your background.",
        f"Why are you interested in the {target_role} role?",
        "Which project on your resume are you most proud of?",
        "What technical skills from your resume are strongest?",
        "Describe a difficult problem you solved.",
        "How do you handle feedback or changing requirements?",
        "What tools or technologies have you used recently?",
        "How do you measure the success of your work?",
        "What is one skill you are currently improving?",
        "Why should we select you for this role?",
    ]

    return {
        "ats_score": ats_score,
        "score_note": (
            "This mock score is based on role keyword matches, resume length, "
            "and whether the resume includes measurable details."
        ),
        "summary": (
            f"The resume appears to be a good starting point for a {target_role} role. "
            "It shows relevant experience, but it can be improved by adding stronger "
            "role-specific keywords, measurable achievements, and clearer project impact."
        ),
        "matching_skills": _format_skills(matched_keywords),
        "matching_skill_count": len(matched_keywords),
        "missing_skill_count": len(missing_keywords),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "missing_skills": _format_missing_skills(missing_keywords),
        "suggestions": suggestions,
        "interview_questions": interview_questions,
    }


def _format_missing_skills(missing_keywords):
    """Format missing keywords as a list of display-ready skills."""
    # If all expected keywords were found, show a positive message.
    if not missing_keywords:
        return ["No major role keywords appear to be missing in this mock review."]

    return [keyword.title() for keyword in missing_keywords]


def _format_skills(skills):
    """Format matched keywords as display-ready skills."""
    if not skills:
        return ["No target-role skills were strongly matched yet."]

    return [skill.title() for skill in skills]
