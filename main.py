from fastapi import FastAPI, HTTPException #hlášení chyb 
from pydantic import BaseModel #definice jak má vypadat dataset
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
# povolení komunikace mezi frontendem a backendem (CORS)
    CORSMiddleware, 
    allow_origins = ["*"],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"],
)

from seed_data import (
    datasets,
    pipelines,
    runs,
    alerts,
    alert_rules,
    run_steps
)

class DatasetCreate(BaseModel):
 #jak mají vypadat data při vytvoření datasetu
    name: str
    description: str
    owner: str

class PipelineCreate(BaseModel):
# jaká data mají přijít při vytvoření pipeline
# (pipeline nesmí být vytvořená na neexistující dataset)
    name: str
    dataset_id: int
    schedule: str
    active: bool = True

class RunUpdate(BaseModel):
# jaká data se můžou poslat při změně běhu
    status: str
    records_processed: int = 0
    error_message: str | None = None

class AlertCreate(BaseModel):
# vytvoření alertu pro případ run fail
    message: str
    severity: str

class AlertRuleCreate(BaseModel):
# jak mají vypadat data při vytvoření alert rule
    pipeline_id: int
    rule_type: str
    threshold_seconds: int | None = None
    severity: str = "medium"
    active:bool = True

class PipelineUpdate(BaseModel):
# možnost změny active stavu pipeline
    active:bool

@app.get("/")
def home():
    return {"message": "API Běží"}


@app.post("/datasets")
#endpoint pro vytvoření datasetu
def create_dataset(dataset: DatasetCreate):
#převedení JSON requestu do objektu DatasetCreate
    new_dataset = {
        "id": len(datasets) + 1,
        "name": dataset.name, 
        "description": dataset.description,
        "owner": dataset.owner
     }
    
    datasets.append(new_dataset)
    return new_dataset


@app.get("/datasets")
def get_datasets():
    return datasets

@app.get("/datasets/{dataset_id}")
#dynamické URL
def get_dataset(dataset_id: int):
    for dataset in datasets:
        if dataset["id"] == dataset_id:
            return dataset
    
    # vrátí chybu pokud dataset neexistuje
    raise HTTPException(status_code=404, detail="Dataset nenalezen")

@app.post("/pipelines")
def create_pipeline(pipeline: PipelineCreate):
    dataset_exists = False

    for dataset in datasets:
        if dataset["id"] == pipeline.dataset_id:
            dataset_exists = True
            break

    if not dataset_exists:
        raise HTTPException(status_code=400, detail="Dataset neexistuje")
    
    new_pipeline = {
        "id": len(pipelines) + 1,
        "name": pipeline.name,
        "dataset_id": pipeline.dataset_id,
        "schedule": pipeline.schedule, 
        "active": pipeline.active
    }
    pipelines.append(new_pipeline)
    return new_pipeline

@app.get("/pipelines")
def get_pipelines():
    return pipelines

@app.get("/pipelines/{pipeline_id}")
def get_pipeline(pipeline_id: int):
    for pipeline in pipelines:
        if pipeline["id"] == pipeline_id:
            return pipeline
        
    raise HTTPException(status_code=404, detail="Pipeline nenalezena")

@app.post("/pipelines/{pipeline_id}/run")
def run_pipeline(pipeline_id: int):
    pipeline = None

    for p in pipelines:
        if p["id"] == pipeline_id:
            pipeline = p
            break

    if pipeline is None: 
        raise HTTPException(status_code=404, detail="Pipeline nenalezena")
    
    if not pipeline ["active"]:
        raise HTTPException(status_code=400, detail="Pipeline není aktivní")

    new_run = {
        "id": len(runs) + 1,
        "pipeline_id": pipeline["id"],
        "status": "running",
        "started_at": datetime.now(),
        "finished_at": None,
        "records_processed": 0,
        "error_message": None,
    }

    runs.append(new_run)

    steps = ["extract", "transform", "load"]
    # kroky běhu pipeline - JobRunStep
    for step_name in steps:
        new_step = {
            "id": len(run_steps) + 1,
            "run_id": new_run["id"],
            "name": step_name,
            "status": "pending",
            "started_at": None, 
            "finished_at": None
        }

        run_steps.append(new_step)
        
    return new_run

@app.patch("/pipelines/{pipeline_id}")
def update_pipeline(pipeline_id: int, update: PipelineUpdate):
    for pipeline in pipelines:
        if pipeline["id"] == pipeline_id:
        # změna active stavu pipeline
            pipeline["active"] = update.active
            return pipeline

    raise HTTPException(status_code=404, detail="Pipeline nenalezena")

@app.get("/pipelines/{pipeline_id}/detail")
def get_pipeline_detail(pipeline_id: int):
    selected_pipeline = None

    for pipeline in pipelines:
    # najde pipeline podle ID
        if pipeline["id"] == pipeline_id:
            selected_pipeline = pipeline
            break
    if selected_pipeline is None:
        raise HTTPException(status_code=404, detail="Pipeline nenalezena")
    selected_dataset = None

    for dataset in datasets:
    # najde dataset na který odkazuje pipeline
        if dataset["id"] == selected_pipeline["dataset_id"]:
            selected_dataset = dataset
            break
    
    pipeline_runs = []
    success_runs = 0
    failed_runs = 0

    for run in runs:
    # najde runy patřící k dané pipeline
        if run["pipeline_id"] == pipeline_id:
            pipeline_runs.append(run)

            if run["status"] == "success":
                success_runs += 1
  
            if run["status"] == "failed":
                failed_runs += 1

    pipeline_alerts = []

    for alert in alerts:
    # najde alerty patřící k pipeline
        if alert["pipeline_id"] == pipeline_id:
            pipeline_alerts.append(alert)

    return {
        "pipeline": selected_pipeline,
        "dataset": selected_dataset,
        "runs": pipeline_runs,
        "alerts": pipeline_alerts,
        "statistics": {
            "success_runs": success_runs,
            "failed_runs": failed_runs,
            "total_runs": len(pipeline_runs)
        }
    }

@app.get("/runs")
def get_runs():
    return runs

@app.get("/runs/{run_id}")
# endpoint pro získání konkrétního runu podle ID
def get_run(run_id: int):
    for run in runs:
        if run ["id"] == run_id:
            return run
    raise HTTPException(status_code=404, detail="Run nenalezen")

@app.patch("/runs/{run_id}")
def update_run(run_id: int, update: RunUpdate):
    allowed_statuses = ["success", "failed"]
    # povolené statusy pro ukončení běhu


    if update.status not in allowed_statuses:
        raise HTTPException(status_code=400, detail="Status může být pouze success nebo failed")
    
    for run in runs:
        if run["id"] == run_id:
            if run["status"] != "running":
                raise HTTPException(status_code=400, detail="Ukončit lze pouze běžící run")
            
            run["status"] = update.status
            run["finished_at"] = datetime.now()
            run["records_processed"] = update.records_processed
            run["error_message"] = update.error_message

            if update.status == "failed":
            # automatický prompt alertu v případě fail runu
                new_alert = {
                    "id": len(alerts) + 1,
                    "pipeline_id": run["pipeline_id"],
                    "run_id": run["id"],
                    "message": update.error_message or "Pipeline failed",
                    "severity": "high",
                    "created_at": datetime.now()
                }
                
                alerts.append(new_alert)

            return run
        
    raise HTTPException(status_code=404, detail="Run nenalezen")

@app.get("/alerts")
# endpoint pro získání alertu podle id
def get_alerts():
    return alerts

@app.get("/alerts/{alert_id}")
def get_alert(alert_id: int):

    for alert in alerts:
        if alert["id"] == alert_id:
            return alert
        
    raise HTTPException(status_code=404, detail="Alert nenalezen")


@app.get("/dashboard")
# dashboard pro počet pipelines a runů

def  get_dashboard():
    active_pipelines = 0
    failed_runs = 0

    for pipeline in pipelines:
        if pipeline["active"]:
            active_pipelines += 1

    for run in runs:
        if run["status"] == "failed":
            failed_runs += 1

    dashboard = {
        "datasets_count": len(datasets),
        "pipelines_count": len(pipelines),
        "active_pipelines_count": active_pipelines,
        "runs_count": len(runs),
        "failed_runs_count": failed_runs,
        "alerts_count": len(alerts)
    }

    return dashboard

@app.post("/alert-rules")
# endpoint pro vytvoření alert pravidla
def create_alert_rule(rule: AlertRuleCreate):
    pipeline_exists = False

    for pipeline in pipelines:
    # ověření existence pipeline pro alert rule
        if pipeline["id"] == rule.pipeline_id:
            pipeline_exists = True
            break

    if not pipeline_exists:
        raise HTTPException(status_code=400, detail="Pipeline neexistuje")
    
    new_rule = {
        "id": len(alert_rules) + 1,
        "pipeline_id": rule.pipeline_id,
        "rule_type": rule.rule_type,
        "threshold_seconds": rule.threshold_seconds,
        "severity": rule.severity,
        "active": rule.active
    }
    alert_rules.append(new_rule)
    return new_rule

@app.get("/alert-rules")
def get_alert_rules():
    return alert_rules


@app.get("/alert-rules/{rule_id}")
def get_alert_rule(rule_id: int):
    for rule in alert_rules:
        if rule["id"] == rule_id:
            return rule 

    raise HTTPException(status_code=404, detail="Alert rule nenalezeno")


@app.get("/runs/{run_id}/steps")
# endpoint pro zobrazení kroků runu
def get_run_steps(run_id: int):
    selected_steps = []

    for step in run_steps:
        if step["run_id"] == run_id:
            selected_steps.append(step)

    return selected_steps


@app.patch("/alert-rules/{rule_id}")
# endpoint pro úpravu alert pravidla podle ID
def update_alert_rule(rule_id: int, update: AlertRuleCreate):
    for rule in alert_rules:
        if rule["id"] == rule_id:
            rule["pipeline_id"] = update.pipeline_id
            rule["rule_type"] = update.rule_type
            rule["threshold_seconds"] = update.threshold_seconds
            rule["severity"] = update.severity
            rule["active"] = update.active

            return rule
        
    raise HTTPException(status_code=404, detail="Alert rule nenalezeno")    
    
@app.delete("/alert-rules/{rule_id}")
# endpoint pro smazání alert pravidla podle ID
def delete_alert_rule(rule_id: int):
    for rule in alert_rules:
        if rule["id"] == rule_id:
            alert_rules.remove(rule)
            return{"message": "Alert rule smazáno"}
    
    raise HTTPException(status_code=404, detail="Alert rule nenalezeno")