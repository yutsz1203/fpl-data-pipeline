import requests
from config import EVENT_STATUS_URL, FIXTURES_URL, MASTER_URL, USER_AGENT
from db import connect
from http_client import get_json
from psycopg.types.json import Jsonb


def event_already_checked(conn, event: int) -> bool:
    row = conn.execute(
        """
        SELECT coalesce(bool_or(event_data_checked), false)
        FROM raw.gw_status_checks
        WHERE event = %s AND checked_at > now() - interval '30 days'
        """,
        (event,),
    ).fetchone()
    return row[0]


def main():
    with requests.Session() as session, connect() as conn:
        session.headers.update({"User-Agent": USER_AGENT})
        status = get_json(session, EVENT_STATUS_URL).json()
        if not status["status"]:
            print("event-status lists no gameweek: nothing to check")
            return
        event = max(s["event"] for s in status["status"])

        fixtures = get_json(session, f"{FIXTURES_URL}?event={event}").json()
        total = len(fixtures)
        provisional = sum(f["finished_provisional"] for f in fixtures)
        finished = sum(f["finished"] for f in fixtures)

        event_finished = event_data_checked = None
        if total and provisional == total and not event_already_checked(conn, event):
            events = get_json(session, MASTER_URL).json()["events"]
            gw = next(e for e in events if e["id"] == event)
            event_finished, event_data_checked = gw["finished"], gw["data_checked"]

        conn.execute(
            """
            INSERT INTO raw.gw_status_checks (
                event, fixtures_total, fixtures_provisional, fixtures_finished,
                event_finished, event_data_checked, event_status
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                event,
                total,
                provisional,
                finished,
                event_finished,
                event_data_checked,
                Jsonb(status),
            ),
        )
        print(
            f"GW{event}: {finished}/{total} fixtures finished, "
            f"{provisional}/{total} provisional, "
            f"event finished={event_finished} data_checked={event_data_checked}"
        )


if __name__ == "__main__":
    main()
