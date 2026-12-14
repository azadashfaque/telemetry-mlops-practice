from src.baseline import detect_rolling_spikes, detect_spikes


def test_detect_spikes_flags_high_latency():
    sample_rows = [
        ("2026-12-11T10:00:00Z", 100.0),
        ("2026-12-11T10:01:00Z", 100.0),
        ("2026-12-11T10:02:00Z", 500.0),
    ]
    avg, threshold, flagged = detect_spikes(sample_rows, multiplier=2.0)

    assert round(avg, 2) == 233.33
    assert len(flagged) == 1
    assert flagged[0][1] == 500.0


def test_detect_rolling_spikes_ignores_normal_trend():
    sample_rows = [
        ("2026-12-11T10:00:00Z", 100.0),
        ("2026-12-11T10:01:00Z", 110.0),
        ("2026-12-11T10:02:00Z", 105.0),
        ("2026-12-11T10:03:00Z", 108.0),
        ("2026-12-11T10:04:00Z", 400.0),
    ]
    flagged = detect_rolling_spikes(sample_rows, window=3, multiplier=1.5)

    assert len(flagged) == 1
    assert flagged[0][0] == "2026-12-11T10:04:00Z"
    assert flagged[0][1] == 400.0