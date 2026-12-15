"""A closed registry of read-only operations on a supplied incident snapshot."""

from backend.domain import Evidence
from backend.retrieval import retrieve, words

SOURCES = {
    "search_logs": "log",
    "get_service_metrics": "metric",
    "inspect_supplied_diff": "change",
    "get_service_dependencies": "dependency",
}
TOOLS = tuple(SOURCES) + (
    "retrieve_runbooks",
    "search_historical_incidents",
    "get_incident_timeline",
    "retrieve_evidence",
)


def execute(name, rows, query):
    if name not in TOOLS:
        raise ValueError("Unrecognised tool")
    if name in SOURCES:
        result = [row for row in rows if row["kind"] == SOURCES[name]]
        if name == "search_logs":
            terms = set(words(query))

            def overlap(row):
                return len(
                    terms.intersection(
                        words(row["text"] + " " + row["source"] + " " + row["service"])
                    )
                )

            result = sorted(result, key=overlap, reverse=True)[:30]
    elif name == "get_incident_timeline":
        result = sorted(rows, key=lambda row: row["at"])
    elif name == "retrieve_evidence":
        result = [row for row in rows if row["id"] == query]
    else:
        result = retrieve(query, 3, "document" if name == "retrieve_runbooks" else "history")
    return [Evidence.model_validate(row).model_dump() for row in result]
