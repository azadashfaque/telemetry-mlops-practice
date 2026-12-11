from src.baseline import detect_spikes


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