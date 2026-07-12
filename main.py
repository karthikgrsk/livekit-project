from __future__ import annotations

import json
from pathlib import Path

from logs import get_logger, shutdown_logging
from metrics import get_metrics, shutdown_metrics
from traces import get_tracer, shutdown_tracing

import metrics
print(metrics.__file__)

BASE_DIR = Path(__file__).resolve().parent


def load_payload():
    with open(BASE_DIR / "livekit.json", "r") as f:
        return json.load(f)


def main():

    payload = load_payload()

    items = payload.get("items", [])

    tracer = get_tracer("livekit")
    logger = get_logger("livekit")
    metrics = get_metrics()
    print(metrics.keys())

    with tracer.start_as_current_span("AI Voice Call") as root:

        root.set_attribute("total.events", len(items))

        metrics["total_calls"].add(1)

        logger.info(
            "Processing LiveKit conversation",
            extra={
                "events": len(items)
            }
        )

        for index, item in enumerate(items):

            event_type = item.get("type", "unknown")

            span_name = event_type.replace("_", " ").title()

            with tracer.start_as_current_span(span_name) as span:

                span.set_attribute("event.index", index)
                span.set_attribute("event.type", event_type)

                ###################################################
                # Message Events
                ###################################################

                if event_type == "message":

                    role = item.get("role", "")

                    text = " ".join(item.get("content", []))

                    confidence = item.get("transcript_confidence")

                   
                    interrupted = item.get(
                        "interrupted",
                        False
                    )

                    span.set_attribute("role", role)
                    span.set_attribute("message", text)
                    if confidence is not None:
                        span.set_attribute(
                            "transcript.confidence",
                            confidence
                        )
                    span.set_attribute(
                        "interrupted",
                        interrupted
                    )

                    metrics["messages_total"].add(
                        1,
                        {"role": role}
                    )

                    logger.info(
                        "Message Event",
                        extra={
                            "role": role,
                            "message_text": text
                        }
                    )

                    ###############################################
                    # Metrics inside message
                    ###############################################

                    metric = item.get("metrics", {})

                    for key, value in metric.items():

                        if isinstance(value, (int, float)):

                            span.set_attribute(
                                key,
                                value
                            )

                ###################################################
                # Function Call
                ###################################################

                elif event_type == "function_call":

                    span.set_attribute(
                        "function.name",
                        item.get("name", "")
                    )

                    span.set_attribute(
                        "call.id",
                        item.get("call_id", "")
                    )

                    logger.info(
                        "Function Call",
                        extra={
                            "function": item.get("name", "")
                        }
                    )

                ###################################################
                # Function Output
                ###################################################

                elif event_type == "function_call_output":

                    span.set_attribute(
                        "function.name",
                        item.get("name", "")
                    )

                    span.set_attribute(
                        "is.error",
                        item.get("is_error", False)
                    )

                    logger.info(
                        "Function Output",
                        extra={
                            "function": item.get("name", "")
                        }
                    )

                ###################################################
                # Config Updates
                ###################################################

                elif event_type == "agent_config_update":

                    instructions = item.get(
                        "instructions",
                        ""
                    )

                    span.set_attribute(
                        "instruction.length",
                        len(instructions)
                    )

                    logger.info(
                        "Agent Config Updated"
                    )

                ###################################################
                # Agent handoff
                ###################################################

                elif event_type == "agent_handoff":

                    span.set_attribute(
                        "new.agent",
                        item.get("new_agent_id", "")
                    )

                    logger.info(
                        "Agent Handoff"
                    )

                ###################################################
                # Unknown Events
                ###################################################

                else:

                    logger.info(
                        f"Unhandled event {event_type}"
                    )
    
    with tracer.start_as_current_span("Application Logs"):

        with open(BASE_DIR / "log.txt", "r") as f:

            for line_number, line in enumerate(f, start=1):

                logger.info(
                line.strip(),
                extra={
                    "line_number": line_number,
                    "line_text": line.strip(),
                },
                )
                    


if __name__ == "__main__":

    try:
        main()

    finally:

        shutdown_tracing()
        shutdown_logging()
        shutdown_metrics()