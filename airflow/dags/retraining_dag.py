from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from subprocess import check_call

from airflow import DAG
from airflow.models import Variable
from airflow.operators.python import PythonOperator
from airflow.providers.cncf.kubernetes.operators.kubernetes_pod import KubernetesPodOperator

DEFAULT_ARGS = {
    "owner": "ml-team",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


def check_drift_task(**context) -> dict:
    reference = Variable.get("reference_data_path", default_var="/data/reference.csv")
    current = Variable.get("current_data_path", default_var="/data/current.csv")
    out_dir = Variable.get("drift_report_dir", default_var="/reports/drift")

    check_call(
        [
            "python",
            "-m",
            "scripts.monitoring.compute_drift",
            "--reference",
            reference,
            "--current",
            current,
            "--out-dir",
            out_dir,
        ]
    )

    report_path = Path(out_dir) / "drift_report.json"
    if report_path.exists():
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        context["ti"].xcom_push(key="drift_report", value=payload)
        return payload
    return {"status": "no_report"}


def validate_model_task(**context) -> dict:
    return {"model_version": "canary"}


with DAG(
    dag_id="credit_scoring_retraining",
    default_args=DEFAULT_ARGS,
    start_date=datetime(2024, 1, 1),
    schedule_interval=timedelta(weeks=1),
    catchup=False,
    tags=["mlops", "retraining"],
) as dag:
    check_drift = PythonOperator(
        task_id="check_data_drift",
        python_callable=check_drift_task,
    )

    retrain_model = KubernetesPodOperator(
        task_id="retrain_model",
        namespace="ml-training",
        image="${IMAGE_REGISTRY}/credit-scoring-trainer:latest",
        arguments=["python", "-m", "scripts.model_training.train_nn"],
        name="retrain-model",
        is_delete_operator_pod=True,
        get_logs=True,
        env_vars={
            "MLFLOW_TRACKING_URI": Variable.get("mlflow_tracking_uri", default_var=""),
            "DVC_REMOTE_URL": Variable.get("dvc_remote_url", default_var=""),
        },
    )

    validate_model = PythonOperator(
        task_id="validate_new_model",
        python_callable=validate_model_task,
    )

    deploy_canary = KubernetesPodOperator(
        task_id="deploy_canary",
        namespace="default",
        image="${IMAGE_REGISTRY}/credit-scoring-deployer:latest",
        arguments=[
            "deploy",
            "--strategy",
            "canary",
            "--version",
            "{{ ti.xcom_pull(task_ids='validate_new_model')['model_version'] }}",
        ],
        name="deploy-canary",
        is_delete_operator_pod=True,
        get_logs=True,
    )

    check_drift >> retrain_model >> validate_model >> deploy_canary
