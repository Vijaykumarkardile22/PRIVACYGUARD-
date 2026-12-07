# Rule-based privacy risk engine for Privacy Guard.

RISK_FACTORS = {
    "email_public": (20, "Email address is publicly visible", "Avoid displaying your email publicly."),
    "phone_public": (20, "Phone number is publicly visible", "Remove your phone number from public profiles."),
    "username_public": (10, "Username is publicly visible", "Review where you share your username."),
    "profile_public": (15, "Social media profile is public", "Make your profile private where appropriate."),
    "location_public": (15, "Location information is publicly visible", "Avoid sharing live location publicly."),
    "username_reused": (10, "Same username is reused across platforms", "Consider using different usernames."),
    "birthdate_public": (10, "Date of birth is publicly visible", "Hide your date of birth from public profiles."),
}


def assess_risk(answers, breach_count=0):
    """Calculate a demonstrative score from self-assessment and breach matches.

    Breach component is a transparent project heuristic, not a validated
    industry standard: 1 match=35, 2-3=55, 4+=75. The final score is the
    maximum of the two components to avoid simply adding overlapping signals.
    """
    self_score = 0
    findings = []
    recommendations = []

    for key, details in RISK_FACTORS.items():
        points, finding, recommendation = details
        if answers.get(key, False):
            self_score += points
            findings.append(finding)
            recommendations.append(recommendation)

    try:
        count = max(0, int(breach_count))
    except (TypeError, ValueError):
        count = 0

    if count == 0:
        breach_score = 0
    elif count == 1:
        breach_score = 35
    elif count <= 3:
        breach_score = 55
    else:
        breach_score = 75

    score = max(self_score, breach_score)

    if score >= 60:
        level = "HIGH"
    elif score >= 30:
        level = "MEDIUM"
    else:
        level = "LOW"

    if count > 0:
        recommendations.append(
            "Review the affected services, change passwords there and anywhere they were reused, and enable multi-factor authentication."
        )

    if not findings and count == 0:
        recommendations.append(
            "No selected exposure indicators or matching breach records were returned. Continue reviewing your privacy settings; this is not proof of zero risk."
        )

    return {
        "score": score,
        "level": level,
        "self_assessment_score": self_score,
        "breach_score": breach_score,
        "breach_count": count,
        "findings": findings,
        "recommendations": recommendations,
    }


def mask_identifier(email, username):
    """Mask the identifier before it is written to local scan history."""
    clean_email = (email or "").strip()
    clean_username = (username or "").strip()

    if clean_email and "@" in clean_email:
        local, domain = clean_email.split("@", 1)
        return (local[:1] or "*") + "***@" + domain

    if clean_username:
        return clean_username[:1] + "***"

    return "Anonymous scan"
