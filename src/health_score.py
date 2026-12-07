
"""Network health score calculation."""


PACKET_LOSS_POOR_GRADE_THRESHOLD = 10.0
POOR_GRADE_SCORE_CAP = 49


def calculate_health_score(
    latency_ms,
    jitter_ms,
    packet_loss_pct,
):
    """Calculate an explainable network health score from 0 to 100.

    A packet-loss rate at or above the project's 10% warning threshold caps
    the overall score at 49 (Poor). This prevents good latency/jitter values
    from hiding a significant packet-loss problem.
    """

    metrics = {
        "latency": latency_ms,
        "jitter": jitter_ms,
        "packet_loss": packet_loss_pct,
    }

    if any(value is None or value < 0 for value in metrics.values()):
        return {
            "ready": False,
            "score": None,
            "grade": "Unavailable",
            "breakdown": {},
            "message": "Valid network metrics are required.",
        }

    latency_score = max(0, 100 - (latency_ms / 2))
    jitter_score = max(0, 100 - (jitter_ms * 2))
    loss_score = max(0, 100 - (packet_loss_pct * 10))

    weighted_score = round(
        latency_score * 0.4
        + jitter_score * 0.3
        + loss_score * 0.3
    )

    significant_loss = (
        packet_loss_pct >= PACKET_LOSS_POOR_GRADE_THRESHOLD
    )

    score = (
        min(weighted_score, POOR_GRADE_SCORE_CAP)
        if significant_loss
        else weighted_score
    )

    if score >= 90:
        grade = "Excellent"
    elif score >= 75:
        grade = "Good"
    elif score >= 50:
        grade = "Fair"
    else:
        grade = "Poor"

    if significant_loss:
        message = (
            f"Network health is poor ({score}/100). Packet loss is "
            f"{packet_loss_pct:g}%, at or above the "
            f"{PACKET_LOSS_POOR_GRADE_THRESHOLD:g}% warning threshold."
        )
    else:
        message = f"Network health is {grade.lower()} ({score}/100)."

    return {
        "ready": True,
        "score": score,
        "grade": grade,
        "breakdown": {
            "latency": round(latency_score),
            "jitter": round(jitter_score),
            "packet_loss": round(loss_score),
        },
        "message": message,
    }
