from backend.models.schemas import Progress, ReadinessScore, ScoreBreakdown

def calculate_readiness(progress: Progress) -> ReadinessScore:
    score = 0
    missing = []
    recommendations = []
    breakdown = []

    if progress.idea:
        score += 10
        breakdown.append(ScoreBreakdown(item="Idea Complete", points=10))
    else:
        missing.append("Idea Finalization")
        recommendations.append("Finalize your project idea before building.")
        breakdown.append(ScoreBreakdown(item="Idea Missing", points=0))

    if progress.mvp:
        score += 30
        breakdown.append(ScoreBreakdown(item="MVP Complete", points=30))
    else:
        missing.append("MVP Functional")
        recommendations.append("Focus on building a core, functional MVP.")
        breakdown.append(ScoreBreakdown(item="MVP Missing", points=0))

    if progress.deployment:
        score += 25
        breakdown.append(ScoreBreakdown(item="App Deployed", points=25))
    else:
        missing.append("Deployment")
        recommendations.append("Deploy your app so judges can test it.")
        breakdown.append(ScoreBreakdown(item="Deployment Missing", points=0))

    if progress.readme:
        score += 15
        breakdown.append(ScoreBreakdown(item="README Complete", points=15))
    else:
        missing.append("README")
        recommendations.append("Write a clear README explaining your project.")
        breakdown.append(ScoreBreakdown(item="README Missing", points=0))

    if progress.demo_video:
        score += 20
        breakdown.append(ScoreBreakdown(item="Demo Video Complete", points=20))
    else:
        missing.append("Demo Video")
        recommendations.append("Record and upload a compelling demo video.")
        breakdown.append(ScoreBreakdown(item="Demo Video Missing", points=0))

    return ReadinessScore(
        score=score,
        missing_items=missing,
        recommendations=recommendations,
        breakdown=breakdown
    )

