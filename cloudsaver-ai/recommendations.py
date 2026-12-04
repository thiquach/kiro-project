"""Rule engine: turn resource telemetry into cost optimization recommendations."""
import pandas as pd

# Pricing/rate assumptions used to estimate savings (documented, demo-grade).
EC2_ONDEMAND_HOURLY = 0.0416          # t3.medium us-east-1 Linux
RDS_DOWN_SIZE_SAVINGS_PCT = 0.45      # one size down typically saves ~45%
EBS_GB_MONTH = 0.08                   # gp2/gp3 $/GB-month
S3_IA_SAVINGS_PCT = 0.40             # infrequent-access tier savings
S3_LIFECYCLE_MIN_GB = 50             # only flag buckets/objects worth tiering


def build_recommendations(df: pd.DataFrame) -> pd.DataFrame:
    """Return DataFrame of findings with reason and monthly savings."""
    rows = []
    for _, r in df.iterrows():
        svc, rid = r.service, r.resource_id

        if svc == "EC2" and r.cpu_util < 5 and r.connection_count == 0:
            rows.append({
                "resource_id": rid, "service": svc, "type": "Idle EC2",
                "priority": None, "reason": f"CPU avg {r.cpu_util:.1f}% with zero active connections over 14 days.",
                "savings_monthly": round(r.monthly_cost * 0.9, 2),  # stop = pay ~10% (EBS remains)
                "action": "Stop or terminate the instance; snapshot first.",
            })

        elif svc == "RDS" and r.cpu_util < 20 and r.connection_count < 5:
            rows.append({
                "resource_id": rid, "service": svc, "type": "Oversized RDS",
                "priority": None, "reason": f"CPU avg {r.cpu_util:.1f}% and only {int(r.connection_count)} connections — instance is oversized.",
                "savings_monthly": round(r.monthly_cost * RDS_DOWN_SIZE_SAVINGS_PCT, 2),
                "action": "Right-size one instance class down (e.g. db.m5.large -> db.t3.medium).",
            })

        elif svc == "EBS" and r.iops < 100 and r.last_access_days > 14:
            rows.append({
                "resource_id": rid, "service": svc, "type": "Unused EBS",
                "priority": None, "reason": f"{int(r.last_access_days)} days since last I/O, avg {int(r.iops)} IOPS.",
                "savings_monthly": round(r.size_gb * EBS_GB_MONTH, 2),
                "action": "Snapshot and delete the volume; move to colder storage if kept.",
            })

        elif svc == "S3" and r.last_access_days > 60 and r.size_gb >= S3_LIFECYCLE_MIN_GB:
            rows.append({
                "resource_id": rid, "service": svc, "type": "S3 Lifecycle Opportunity",
                "priority": None, "reason": f"No access in {int(r.last_access_days)} days across {int(r.size_gb)} GB.",
                "savings_monthly": round(r.monthly_cost * S3_IA_SAVINGS_PCT, 2),
                "action": "Apply lifecycle rule to transition to S3 Infrequent-Access or Glacier.",
            })
    return pd.DataFrame(rows)


def compute_kpis(df: pd.DataFrame) -> dict:
    recs = build_recommendations(df)
    return {
        "monthly_spend": round(df.monthly_cost.sum(), 2),
        "potential_savings": round(recs.savings_monthly.sum(), 2) if not recs.empty else 0.0,
        "finding_count": len(recs),
    }


def recommendation_details(row: pd.Series) -> dict:
    return {
        "resource_id": row.resource_id,
        "service": row.service,
        "type": row.type,
        "reason": row.reason,
        "action": row.action,
        "savings_monthly": float(row.savings_monthly),
    }
