"""Load resource inventory (demo data) and derive spend summaries."""
import pandas as pd


def load_resources(csv_path) -> pd.DataFrame:
    """Load the sample AWS resource inventory CSV."""
    df = pd.read_csv(csv_path)
    required = {"resource_id", "service", "type", "region", "monthly_cost", "cpu_util", "connection_count", "iops", "last_access_days", "size_gb", "environment"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"sample data missing columns: {missing}")
    return df


def monthly_spend_by_service(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("service", as_index=False).monthly_cost.sum()
              .sort_values("monthly_cost", ascending=False))
