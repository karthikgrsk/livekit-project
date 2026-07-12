"""OpenTelemetry tracing setup for Grafana Cloud Tempo via OTLP/HTTP."""

from __future__ import annotations

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from config import OTLP_HEADERS, SERVICE_NAME, TRACE_ENDPOINT

_provider: TracerProvider | None = None


def init_tracing() -> TracerProvider:
    """Initialize the global tracer provider once and return it."""
    global _provider
    if _provider is not None:
        return _provider

    resource = Resource.create({"service.name": SERVICE_NAME})
    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(endpoint=TRACE_ENDPOINT, headers=OTLP_HEADERS)
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    _provider = provider
    return provider


def get_tracer(name: str | None = None):
    """Return a tracer that can be used to create spans."""
    init_tracing()
    return trace.get_tracer(name or __name__)


def shutdown_tracing() -> None:
    """Flush and shut down the tracer provider."""
    if _provider is not None:
        _provider.force_flush(timeout_millis=5000)
        _provider.shutdown()
