from dataclasses import dataclass

WEIGHTS = {
    "skill_match": 35,
    "complexity": 25,
    "budget": 15,
    "deadline": 15,
    "portfolio_value": 10,
}


POSITIVE_KEYWORDS = {
    "python",
    "fastapi",
    "sqlalchemy",
    "postgresql",
    "postgres",
    "telegram bot",
    "ربات تلگرام",
    "aiogram",
    "backend",
    "بک اند",
    "rest api",
    "api",
    "bug fixing",
    "رفع باگ",
    "امنیت",
    "cybersecurity",
}

RISK_KEYWORDS = {
    "react",
    "vue",
    "angular",
    "frontend",
    "فرانت اند",
    "go language",
    "golang",
    "n8n",
    "reverse engineering",
    "مهندسی معکوس",
    "celery",
    "redis",
    "docker",
}

COMPLEXITY_KEYWORDS = {
    "معماری پیچیده",
    "سیستم توزیع شده",
    "مقیاس پذیری",
    "چندین پنل",
    "چند پنل",
    "هوش مصنوعی پیشرفته",
    "machine learning",
    "microservice",
    "microservices",
    "real-time",
    "پردازش همزمان",
}

PORTFOLIO_KEYWORDS = {
    "backend",
    "بک اند",
    "api",
    "fastapi",
    "telegram bot",
    "ربات تلگرام",
    "امنیت",
    "cybersecurity",
    "postgresql",
    "sqlalchemy",
}

@dataclass(frozen=True)
class ProjectScore:
    total_score: int
    skill_match: int
    complexity: int
    budget_score: int
    deadline_score: int
    portfolio_value: int
    recommendation: str
    reasons: list[str]


def normalize_text(text: str) -> str:
    return (
        text.lower()
        .replace("ي", "ی")
        .replace("ك", "ک")
        .replace("\u200c", " ")
    )


def clamp_score(score: int) -> int:
    return max(0, min(100, score))


def calculate_skill_score(text: str) -> tuple[int, list[str]]:
    positive_matches = [
        keyword
        for keyword in POSITIVE_KEYWORDS
        if keyword in text
    ]

    risk_matches = [
        keyword
        for keyword in RISK_KEYWORDS
        if keyword in text
    ]

    score = 40 + (len(positive_matches) * 10)
    score -= len(risk_matches) * 12

    score = clamp_score(score)

    reasons = []

    if positive_matches:
        reasons.append(
            f"مهارت‌های مرتبط: {', '.join(positive_matches)}"
        )

    if risk_matches:
        reasons.append(
            f"ریسک فناوری یا نیازمندی: {', '.join(risk_matches)}"
        )

    return score, reasons


def calculate_complexity_score(text: str) -> int:
    complexity_matches = sum(
        1 for keyword in COMPLEXITY_KEYWORDS
        if keyword in text
    )

    score = 90 - (complexity_matches * 18)

    return clamp_score(score)


def calculate_budget_score(budget_max: int | None) -> int:
    if budget_max is None:
        return 50

    if budget_max < 1_000_000:
        return 25
    elif budget_max < 3_000_000:
        return 45
    elif budget_max < 7_000_000:
        return 65
    elif budget_max < 15_000_000:
        return 80
    else:
        return 90


def calculate_deadline_score(days: int | None) -> int:
    if days is None:
        return 50

    if days <= 1:
        return 35
    elif days <= 3:
        return 55
    elif days <= 7:
        return 75
    elif days <= 14:
        return 90
    elif days <= 30:
        return 75
    else:
        return 60


def calculate_portfolio_score(text: str) -> int:
    matches = sum(
        1 for keyword in PORTFOLIO_KEYWORDS
        if keyword in text
    )

    return clamp_score(40 + matches * 12)


def score_project(
    title: str,
    description: str,
    budget_max: int | None,
    employer_estimated_days: int | None,
) -> ProjectScore:

    text = normalize_text(f"{title} {description}")

    skill_score, reasons = calculate_skill_score(text)

    complexity_score = calculate_complexity_score(text)

    budget_score = calculate_budget_score(budget_max)

    deadline_score = calculate_deadline_score(
        employer_estimated_days
    )

    portfolio_score = calculate_portfolio_score(text)

    total_score = round(
        skill_score * WEIGHTS["skill_match"] / 100
        + complexity_score * WEIGHTS["complexity"] / 100
        + budget_score * WEIGHTS["budget"] / 100
        + deadline_score * WEIGHTS["deadline"] / 100
        + portfolio_score * WEIGHTS["portfolio_value"] / 100
    )

    if total_score >= 75:
        recommendation = "RECOMMENDED"
    elif total_score >= 50:
        recommendation = "REVIEW"
    else:
        recommendation = "REJECTED"

    return ProjectScore(
        total_score=total_score,
        skill_match=skill_score,
        complexity=complexity_score,
        budget_score=budget_score,
        deadline_score=deadline_score,
        portfolio_value=portfolio_score,
        recommendation=recommendation,
        reasons=reasons,
    )
