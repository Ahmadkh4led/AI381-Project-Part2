
import os
from functools import lru_cache

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    ConsoleSpanExporter,
    SimpleSpanProcessor,
)


@lru_cache(maxsize=1)
def setup_tracing():
    endpoint = os.getenv(
        "OTEL_EXPORTER_OTLP_ENDPOINT", ""
    ).strip()

    resource = Resource.create({
        "service.name": "student-performance-agent",
        "service.version": "1.0.0",
    })

    provider = TracerProvider(resource=resource)

    if endpoint:
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
            OTLPSpanExporter,
        )

        exporter = OTLPSpanExporter(endpoint=endpoint)

        provider.add_span_processor(
            BatchSpanProcessor(exporter)
        )
    else:
        exporter = ConsoleSpanExporter()

        provider.add_span_processor(
            SimpleSpanProcessor(exporter)
        )

    trace.set_tracer_provider(provider)

    return trace.get_tracer("student-performance-agent")


def get_tracer():
    return setup_tracing()
