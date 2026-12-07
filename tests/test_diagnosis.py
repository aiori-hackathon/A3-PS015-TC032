from src.diagnosis import diagnose, Thresholds
from src.models import EvidenceBundle, ProbeStats, DnsResult, DnsLookup


def make_bundle(router_jitter, external_jitter):
    router = ProbeStats(
        target="192.168.1.1",
        role="router",
        sent=10,
        received=10,
        loss_pct=0.0,
        median_ms=10.0,
        jitter_ms=router_jitter,
        available=True,
    )

    external = ProbeStats(
        target="1.1.1.1",
        role="external",
        sent=20,
        received=19,
        loss_pct=5.0,
        median_ms=132.0,
        jitter_ms=external_jitter,
        available=True,
    )

    dns = DnsResult(
        lookups=[
            DnsLookup(
                domain=f"site{i}.com",
                success=True,
                time_ms=20.0,
            )
            for i in range(5)
        ]
    )

    return EvidenceBundle(
        router=router,
        external_baseline=external,
        dns=dns,
    )


def test_high_external_jitter_is_reported_as_specific_fault():
    result = diagnose(
        make_bundle(
            router_jitter=5.0,
            external_jitter=134.6,
        )
    )

    assert result.rule_id == "R8"
    assert result.status == "fault"
    assert result.label == "High jitter beyond the router"
    assert "does not by itself prove an ISP fault" in result.explanation


def test_high_router_and_external_jitter_points_to_local_segment():
    result = diagnose(
        make_bundle(
            router_jitter=45.0,
            external_jitter=134.6,
        )
    )

    assert result.rule_id == "R8"
    assert "local network" in result.label


def test_high_jitter_without_router_jitter_is_not_overlocalized():
    bundle = make_bundle(
        router_jitter=None,
        external_jitter=134.6,
    )

    bundle.router.available = False

    result = diagnose(bundle)

    assert result.rule_id == "R8"
    assert result.label == "High jitter (location not isolated)"


def test_jitter_below_threshold_does_not_trigger_r8():
    result = diagnose(
        make_bundle(
            router_jitter=5.0,
            external_jitter=20.0,
        )
    )

    assert result.rule_id != "R8"


def test_default_jitter_threshold_is_30_ms():
    assert Thresholds().jitter_high_ms == 30.0