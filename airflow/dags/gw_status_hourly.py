from datetime import UTC, datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG, CronTriggerTimetable


def log_failure(context):
    ti = context["ti"]
    with open("/opt/airflow/logs/failures.log", "a") as f:
        f.write(
            f"{datetime.now(UTC):%Y-%m-%d %H:%M:%S} {ti.task_id} "
            f"run={ti.run_id} try={ti.try_number}: {context['exception']}\n"
        )


with DAG(
    dag_id="gw_status_hourly",
    schedule=CronTriggerTimetable("0 * * * *", timezone="UTC"),
    start_date=datetime(2026, 12, 4, tzinfo=UTC),
    catchup=False,
    max_active_runs=1,
    default_args={
        "retries": 1,
        "retry_delay": timedelta(minutes=5),
        "execution_timeout": timedelta(minutes=10),
        "on_failure_callback": log_failure,
    },
):
    BashOperator(
        task_id="check_gw_status",
        bash_command=".venv/bin/python scripts/check_gw_status.py",
        cwd="/opt/fpl",
    )
