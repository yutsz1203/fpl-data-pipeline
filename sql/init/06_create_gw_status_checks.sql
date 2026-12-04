CREATE TABLE IF NOT EXISTS raw.gw_status_checks (
    checked_at           timestamptz PRIMARY KEY DEFAULT now(),
    event                integer     NOT NULL,
    fixtures_total       integer     NOT NULL,
    fixtures_provisional integer     NOT NULL,
    fixtures_finished    integer     NOT NULL,
    event_finished       boolean,
    event_data_checked   boolean,
    event_status         jsonb       NOT NULL
);
