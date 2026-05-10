from datetime import datetime, timedelta

now = datetime.now()

datasets = [
    {
        "id": 1,
        "name": "customer_transactions",
        "description": "Transakce zákazníků z e-shopu",
        "owner": "analytics-team"
    },
    {
        "id": 2,
        "name": "product_events",
        "description": "Kliky, zobrazení a interakce s produkty",
        "owner": "product-analytics"
    },
    {
        "id": 3,
        "name": "warehouse_stock",
        "description": "Skladové zásoby a dostupnost produktů",
        "owner": "data-warehouse-team"
    },
    {
        "id": 4,
        "name": "marketing_campaigns",
        "description": "Data z marketingových kampaní",
        "owner": "marketing-team"
    },
    {
        "id": 5,
        "name": "application_logs",
        "description": "Technické logy aplikace",
        "owner": "platform-team"
    }
]

pipelines = [
    {
        "id": 1,
        "name": "daily-aggregation",
        "dataset_id": 1,
        "schedule": "0 2 * * *",
        "active": True
    },
    {
        "id": 2,
        "name": "product-behavior-summary",
        "dataset_id": 2,
        "schedule": "0 3 * * *",
        "active": True
    },
    {
        "id": 3,
        "name": "stock-quality-check",
        "dataset_id": 3,
        "schedule": "*/30 * * * *",
        "active": True
    },
    {
        "id": 4,
        "name": "campaign-performance-report",
        "dataset_id": 4,
        "schedule": "0 6 * * 1",
        "active": False
    },
    {
        "id": 5,
        "name": "log-error-detection",
        "dataset_id": 5,
        "schedule": "*/15 * * * *",
        "active": True
    }
]

runs = [
    {
        "id": 1,
        "pipeline_id": 1,
        "status": "success",
        "started_at": now - timedelta(hours=8),
        "finished_at": now - timedelta(hours=8, minutes=-4),
        "records_processed": 15200,
        "error_message": None
    },
    {
        "id": 2,
        "pipeline_id": 1,
        "status": "failed",
        "started_at": now - timedelta(hours=6),
        "finished_at": now - timedelta(hours=5, minutes=55),
        "records_processed": 3200,
        "error_message": "Database timeout"
    },
    {
        "id": 3,
        "pipeline_id": 2,
        "status": "success",
        "started_at": now - timedelta(hours=5),
        "finished_at": now - timedelta(hours=4, minutes=52),
        "records_processed": 84500,
        "error_message": None
    },
    {
        "id": 4,
        "pipeline_id": 3,
        "status": "running",
        "started_at": now - timedelta(minutes=18),
        "finished_at": None,
        "records_processed": 0,
        "error_message": None
    },
    {
        "id": 5,
        "pipeline_id": 5,
        "status": "failed",
        "started_at": now - timedelta(minutes=40),
        "finished_at": now - timedelta(minutes=36),
        "records_processed": 12000,
        "error_message": "Too many error logs detected"
    },
    {
        "id": 6,
        "pipeline_id": 5,
        "status": "success",
        "started_at": now - timedelta(hours=2),
        "finished_at": now - timedelta(hours=1, minutes=57),
        "records_processed": 67000,
        "error_message": None
    }
]

alerts = [
    {
        "id": 1,
        "pipeline_id": 1,
        "run_id": 2,
        "message": "Database timeout",
        "severity": "high",
        "created_at": now - timedelta(hours=5, minutes=55)
    },
    {
        "id": 2,
        "pipeline_id": 5,
        "run_id": 5,
        "message": "Too many error logs detected",
        "severity": "medium",
        "created_at": now - timedelta(minutes=36)
    }
]

alert_rules = [
    {
        "id": 1,
        "pipeline_id": 1,
        "rule_type": "failed_run",
        "threshold_seconds": None,
        "severity": "high",
        "active": True
    },
    {
        "id": 2,
        "pipeline_id": 3,
        "rule_type": "runtime_exceeded",
        "threshold_seconds": 600,
        "severity": "medium",
        "active": True
    },
    {
        "id": 3,
        "pipeline_id": 5,
        "rule_type": "failed_run",
        "threshold_seconds": None,
        "severity": "medium",
        "active": True
    }
]

run_steps = [
    {
        "id": 1,
        "run_id": 1,
        "name": "extract",
        "status": "success",
        "started_at": now - timedelta(hours=8),
        "finished_at": now - timedelta(hours=7, minutes=59)
    },
    {
        "id": 2,
        "run_id": 1,
        "name": "transform",
        "status": "success",
        "started_at": now - timedelta(hours=7, minutes=59),
        "finished_at": now - timedelta(hours=7, minutes=57)
    },
    {
        "id": 3,
        "run_id": 1,
        "name": "load",
        "status": "success",
        "started_at": now - timedelta(hours=7, minutes=57),
        "finished_at": now - timedelta(hours=7, minutes=56)
    },

    {
        "id": 4,
        "run_id": 2,
        "name": "extract",
        "status": "success",
        "started_at": now - timedelta(hours=6),
        "finished_at": now - timedelta(hours=5, minutes=59)
    },
    {
        "id": 5,
        "run_id": 2,
        "name": "transform",
        "status": "failed",
        "started_at": now - timedelta(hours=5, minutes=59),
        "finished_at": now - timedelta(hours=5, minutes=55)
    },
    {
        "id": 6,
        "run_id": 2,
        "name": "load",
        "status": "pending",
        "started_at": None,
        "finished_at": None
    },

    {
        "id": 7,
        "run_id": 3,
        "name": "extract",
        "status": "success",
        "started_at": now - timedelta(hours=5),
        "finished_at": now - timedelta(hours=4, minutes=58)
    },
    {
        "id": 8,
        "run_id": 3,
        "name": "transform",
        "status": "success",
        "started_at": now - timedelta(hours=4, minutes=58),
        "finished_at": now - timedelta(hours=4, minutes=54)
    },
    {
        "id": 9,
        "run_id": 3,
        "name": "load",
        "status": "success",
        "started_at": now - timedelta(hours=4, minutes=54),
        "finished_at": now - timedelta(hours=4, minutes=52)
    },

    {
        "id": 10,
        "run_id": 4,
        "name": "extract",
        "status": "success",
        "started_at": now - timedelta(minutes=18),
        "finished_at": now - timedelta(minutes=16)
    },
    {
        "id": 11,
        "run_id": 4,
        "name": "transform",
        "status": "running",
        "started_at": now - timedelta(minutes=16),
        "finished_at": None
    },
    {
        "id": 12,
        "run_id": 4,
        "name": "load",
        "status": "pending",
        "started_at": None,
        "finished_at": None
    }
]