"""OpenTelemetry logging setup for Grafana Cloud Loki via OTLP/HTTP."""

from __future__ import annotations

import logging

from opentelemetry import _logs as otel_logs
from opentelemetry.exporter.otlp.proto.http._log_exporter import OTLPLogExporter
from opentelemetry.sdk._logs import LoggerProvider, LoggingHandler
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.sdk.resources import Resource

from config import LOG_ENDPOINT, OTLP_HEADERS, SERVICE_NAME

_provider: LoggerProvider | None = None


def init_logging() -> LoggerProvider:
    global _provider

    if _provider is not None:
        return _provider

    resource = Resource.create(
        {
            "service.name": SERVICE_NAME
        }
    )

    provider = LoggerProvider(resource=resource)

    exporter = OTLPLogExporter(
        endpoint=LOG_ENDPOINT,
        headers=OTLP_HEADERS,
    )

    provider.add_log_record_processor(
        BatchLogRecordProcessor(exporter)
    )

    otel_logs.set_logger_provider(provider)

    handler = LoggingHandler(
        level=logging.INFO,
        logger_provider=provider,
    )

    # Attach to ROOT logger
    root_logger = logging.getLogger()

    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    _provider = provider

    return provider


def get_logger(name: str = "livekit"):
    init_logging()
    return logging.getLogger(name)


def shutdown_logging():
    if _provider is not None:
        _provider.force_flush(timeout_millis=5000)
        _provider.shutdown()