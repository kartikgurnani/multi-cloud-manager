from app.services.cost_recommendations import recommend


def test_compute_underutilization_suggests_review_not_action():
    result = recommend({"resource_type": "vm", "name": "worker",
                        "metrics": {"observed_hours": 240, "cpu_avg_percent": 5,
                                    "memory_avg_percent": 20}})
    assert result[0]["action"] == "rightsizing_review"
    assert "automatically" in result[0]["safety"]


def test_short_window_requests_more_data():
    result = recommend({"resource_type": "vm", "metrics": {"observed_hours": 24,
                                                            "cpu_avg_percent": 2}})
    assert result[0]["action"] == "collect_more_data"


def test_hot_storage_never_recommends_downsize():
    result = recommend({"resource_type": "storage", "metrics": {"observed_hours": 500,
                                                                 "storage_used_percent": 92}})
    assert result[0]["action"] == "capacity_alert"


def test_high_cpu_does_not_recommend_rightsizing_down():
    result = recommend({"resource_type": "instance", "metrics": {"observed_hours": 200,
                                                                  "cpu_avg_percent": 90}})
    assert result[0]["action"] == "capacity_review"
