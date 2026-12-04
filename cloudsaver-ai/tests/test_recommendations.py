"""Unit tests for the recommendation engine."""
import sys
from pathlib import Path
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from recommendations import build_recommendations, compute_kpis
from data_loader import load_resources

SAMPLE_CSV = Path(__file__).parent.parent / "sample_data.csv"


def test_sample_data_loads():
    df = load_resources(SAMPLE_CSV)
    assert len(df) > 0
    assert "resource_id" in df.columns


def test_idle_ec2_detected():
    df = pd.DataFrame([{
        "resource_id": "i-test", "service": "EC2", "region": "us-east-1",
        "type": "t3.medium", "monthly_cost": 52.0,
        "cpu_util": 1.2, "connection_count": 0, "iops": 0, "last_access_days": 20, "size_gb": 8,
    }])
    recs = build_recommendations(df)
    assert len(recs) == 1
    assert recs.iloc[0].type == "Idle EC2"
    assert recs.iloc[0].savings_monthly == pytest.approx(52.0 * 0.9, 0.01)


def test_active_ec2_not_flagged():
    df = pd.DataFrame([{
        "resource_id": "i-active", "service": "EC2", "region": "us-east-1",
        "type": "c5.2xlarge", "monthly_cost": 278.0,
        "cpu_util": 88.9, "connection_count": 120, "iops": 0, "last_access_days": 1, "size_gb": 30,
    }])
    recs = build_recommendations(df)
    assert recs.empty


def test_oversized_rds_detected():
    df = pd.DataFrame([{
        "resource_id": "db-stage", "service": "RDS", "region": "us-east-1",
        "type": "db.m5.large", "monthly_cost": 160.0,
        "cpu_util": 8.5, "connection_count": 2, "iops": 0, "last_access_days": 1, "size_gb": 20,
    }])
    recs = build_recommendations(df)
    assert len(recs) == 1
    assert recs.iloc[0].type == "Oversized RDS"


def test_unused_ebs_detected():
    df = pd.DataFrame([{
        "resource_id": "vol-test", "service": "EBS", "region": "us-east-1",
        "type": "gp3", "monthly_cost": 24.0,
        "cpu_util": 0, "connection_count": 0, "iops": 30, "last_access_days": 45, "size_gb": 300,
    }])
    recs = build_recommendations(df)
    assert len(recs) == 1
    assert recs.iloc[0].type == "Unused EBS"


def test_s3_lifecycle_detected():
    df = pd.DataFrame([{
        "resource_id": "s3-archive", "service": "S3", "region": "us-east-1",
        "type": "Standard", "monthly_cost": 110.0,
        "cpu_util": 0, "connection_count": 0, "iops": 0, "last_access_days": 180, "size_gb": 1000,
    }])
    recs = build_recommendations(df)
    assert len(recs) == 1
    assert recs.iloc[0].type == "S3 Lifecycle Opportunity"


def test_kpis_on_sample_data():
    df = load_resources(SAMPLE_CSV)
    kpis = compute_kpis(df)
    assert kpis["monthly_spend"] > 0
    assert kpis["potential_savings"] > 0
    assert kpis["potential_savings"] < kpis["monthly_spend"]
    assert kpis["finding_count"] > 0


def test_active_ebs_not_flagged():
    """High-IOPS EBS volume should not be flagged."""
    df = pd.DataFrame([{
        "resource_id": "vol-busy", "service": "EBS", "region": "us-east-1",
        "type": "io1", "monthly_cost": 80.0,
        "cpu_util": 0, "connection_count": 0, "iops": 1200, "last_access_days": 1, "size_gb": 500,
    }])
    recs = build_recommendations(df)
    assert recs.empty


def test_bedrock_fallback_uses_rule_engine():
    from bedrock_explainer import explain
    details = {
        "resource_id": "i-test",
        "service": "EC2",
        "type": "Idle EC2",
        "reason": "0.9% CPU for 60 days.",
        "action": "Stop the instance.",
        "savings_monthly": 46.8,
    }
    text = explain(details, use_bedrock=False)
    assert "Rule-based" in text
    assert "i-test" in text
