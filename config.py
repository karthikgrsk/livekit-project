"""Hardcoded configuration values for the Grafana Cloud observability demo."""

AUTHORIZATION_HEADER = "Basic MTcxNzEyMzpnbGNfZXlKdklqb2lNVGd6T0RRMk5pSXNJbTRpT2lKMFpYTjBMVEF3TVNJc0ltc2lPaUowTjJ4b05IZHVSemcxTUhKeFIwd3ljbGMxTW5wV016RWlMQ0p0SWpwN0luSWlPaUp3Y205a0xXRndMWE52ZFhSb0xURWlmWDA9"

OTLP_BASE = "https://otlp-gateway-prod-ap-south-1.grafana.net/otlp"

TRACE_ENDPOINT = f"{OTLP_BASE}/v1/traces"
LOG_ENDPOINT = f"{OTLP_BASE}/v1/logs"
METRIC_ENDPOINT = f"{OTLP_BASE}/v1/metrics"

SERVICE_NAME = "livekit-analysis"
OTLP_HEADERS = {"Authorization": AUTHORIZATION_HEADER}
