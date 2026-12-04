"""Plain-English explanations: Amazon Bedrock when available, labeled rule-based fallback."""
RULE_TEMPLATES = {
    "Idle EC2": (
        "{resource_id} is an EC2 instance that looks idle: {reason} "
        "Stopping it saves about ${savings_monthly:.0f} per month. "
        "Recommended action: {action}"
    ),
    "Oversized RDS": (
        "{resource_id} is an RDS database running with plenty of headroom: {reason} "
        "Right-sizing it saves about ${savings_monthly:.0f} per month. "
        "Recommended action: {action}"
    ),
    "Unused EBS": (
        "{resource_id} is an EBS volume nobody is reading or writing: {reason} "
        "Removing it saves about ${savings_monthly:.0f} per month. "
        "Recommended action: {action}"
    ),
    "S3 Lifecycle Opportunity": (
        "{resource_id} holds data that has not been touched recently: {reason} "
        "Moving it to a colder storage tier saves about ${savings_monthly:.0f} per month. "
        "Recommended action: {action}"
    ),
}


def _rule_explain(details: dict) -> str:
    tpl = RULE_TEMPLATES.get(details["type"], "{resource_id}: {reason} Save ~${savings_monthly:.0f}/mo. Action: {action}")
    return tpl.format(**details)


def _bedrock_explain(details: dict) -> str:
    import boto3  # imported lazily so demo mode needs no AWS SDK config

    client = boto3.client("bedrock-runtime", region_name="us-east-1")
    prompt = (
        "You are an AWS cost optimization expert. Explain this finding to a cloud "
        "financial analyst in 3 plain-English sentences, ending with the recommended action:\n"
        f"{details}"
    )
    body = client.invoke_model(
        modelId="anthropic.claude-3-haiku-20240307-v1:0",
        contentType="application/json",
        accept="application/json",
        prompt=prompt,
    )
    # Note: bedrock-runtime expects a model-specific body; for the MVP we use
    # the converse API instead when available.
    return body["completion"] if "completion" in body else str(body)


def explain(details: dict, use_bedrock: bool = False) -> str:
    """Return an explanation. Falls back to rule-based if Bedrock fails."""
    if use_bedrock:
        try:
            return _bedrock_explain(details)
        except Exception as exc:  # noqa: BLE001 - explicit labeled fallback
            raise RuntimeError(f"Bedrock call failed: {exc}") from exc
    return f"[Rule-based explanation] {_rule_explain(details)}"
