import "./App.css";
import {useEffect, useState} from "react";

function App() {
// uložení dat do dashboardu

  const [dashboard, setDashboard] = useState(null);
  const [error, setError] = useState(null);
  const [pipelines, setPipelines] = useState([]);
  const [runs, setRuns] = useState([]); //seznam runů
  const [alerts, setAlerts] = useState([]);
  const [selectedPipelineDetail, setSelectedPipelineDetail] = useState(null);
  const [selectedRunSteps, setSelectedRunSteps] = useState([]);
  const [datasets, setDatasets] = useState([]);

  useEffect(() => {
  // načtení dashboard dat
    fetch("http://127.0.0.1:8000/dashboard")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend vrátil chybu");
        }
        return response.json();
      })
      .then((data) => {
        setDashboard(data);
      })
      .catch((error) => {
        setError(error.message);
      });

    fetch("http://127.0.0.1:8000/pipelines")
    // načtení seznamu pipeline
    .then((response) => response.json())
    .then((data) => {
      setPipelines(data);
    })

    fetch("http://127.0.0.1:8000/alerts")
    // načtení alertů
      .then((response) => response.json())
      .then((data) => {
        setAlerts(data);
      });
  
    fetch("http://127.0.0.1:8000/datasets")
    // délka běhu
      .then((response) => response.json())
      .then((data) => {
        setDatasets(data);
    });

    function loadRuns() {
    // načtení runů
      fetch("http://127.0.0.1:8000/runs")
      // načtení seznamu runů
      .then((response) => response.json())
      .then((data) => {
        setRuns(data);
      })
    }


    loadRuns();
    // automatický refresh každé 3 sekundy
    const intervalId = setInterval(loadRuns, 3000);
    return () => clearInterval(intervalId);
  }, []);

  function runPipeline(pipelineId) {
  // funkce spuštěná buttonem
    fetch(`http://127.0.0.1:8000/pipelines/${pipelineId}/run`, {
      method: "POST",
    })
      .then((response) => response.json())
      .then((data) => {
        console.log("Pipeline spuštěna:", data);
        alert("Pipeline byla spuštěna");
      });
  }

  function updateRun(runId, status) {
  // tlačítko pro ukončení runu
    fetch(`http://127.0.0.1:8000/runs/${runId}`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        status: status,
        records_processed: status === "success" ? 1500 : 300,
        error_message: status === "failed" ? "Simulated pipeline error" : null,
      }),
    })
      .then((response) => response.json())
      .then((data) => {
        console.log("Run updated:", data);
        alert(`Run změněn na ${status}`);
      })
  }

  function loadPipelineDetail(pipelineId) {
  // načtení detailu pipeline
    fetch(`http://127.0.0.1:8000/pipelines/${pipelineId}/detail`)
      .then((response) => response.json())
      .then((data) => {
        setSelectedPipelineDetail(data);
      });
  }

  function loadRunSteps(runId) {
  // načtení kroků konkrétního runu
    fetch(`http://127.0.0.1:8000/runs/${runId}/steps`)
      .then((response) => response.json())
      .then((data) => {
        setSelectedRunSteps(data);
      });
  }

  if (error) {
    return <h1>Chyba: {error}</h1>;
  }


  if (!dashboard) {
    return <h1>Načítání dashboardu . . .</h1>;
  }

  return(
    <div style={{ padding: "20px", fontFamily: "Arial" }}>

      <h1>Big Data Pipeline Monitor</h1>
      
      <div className="dashboard-card">
        <h2>Dashboard</h2>

        <div className="dashboard-grid">

          <div className="dashboard-item">
            <span className="dashboard-label">Počet datasetů:</span>
            <span className="dashboard-value">{dashboard.datasets_count}</span>
          </div>

          <div className="dashboard-item">
            <span className="dashboard-label">Počet pipeline:</span>
            <span className="dashboard-value">{dashboard.pipelines_count}</span>
          </div>

          <div className="dashboard-item">
            <span className="dashboard-label">Aktivní pipeline:</span>
            <span className="dashboard-value">{dashboard.active_pipelines_count}</span>
          </div>

          <div className="dashboard-item">
            <span className="dashboard-label">Počet runů:</span>
            <span className="dashboard-value">{dashboard.runs_count}</span>
          </div>

          <div className="dashboard-item">
            <span className="dashboard-label">Failed runy:</span>
            <span className="dashboard-value">{dashboard.failed_runs_count}</span>
          </div>

          <div className="dashboard-item">
            <span className="dashboard-label">Počet alertů:</span>
            <span className="dashboard-value">{dashboard.alerts_count}</span>
          </div>

        </div>
      </div>

      <div className="section">
        <div className="section-inner">
          <h2>Datasety</h2>
          {datasets.length === 0 ? (
            <p>Žádné datasety.</p> ) 
            : (
            <div className="table-wrapper">
              <table border="1" cellPadding="8">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Description</th>
                    <th>Owner</th>
                  </tr>
                </thead>

                <tbody>
                  {datasets.map((dataset) => (
                    <tr key={dataset.id}>
                      <td>{dataset.id}</td>
                      <td>{dataset.name}</td>
                      <td>{dataset.description}</td>
                      <td>{dataset.owner}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      <div className="section">
        <div className="section-inner">
          <h2>Pipeline</h2>

          {pipelines.length === 0 ? (
            <p>Zatím nejsou vytvořené ádné pipeline</p>
            ) : (
            <div className="table-wrapper">
              <table border="1" cellPadding="8">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Název</th>
                    <th>Dataset ID</th>
                    <th>Schedule</th>
                    <th>Active</th>
                    <th>Akce</th>
                  </tr>
                </thead>

                <tbody>
                  {pipelines.map((pipeline) => (
                    <tr key={pipeline.id}>
                      <td>{pipeline.id}</td>
                      <td>{pipeline.name}</td>
                      <td>{pipeline.dataset_id}</td>
                      <td>{pipeline.schedule}</td>
                      <td>{pipeline.active ? "Ano" : "Ne"}</td>
                      <td>
                        <button  className="btn-run" onClick={() => runPipeline(pipeline.id)}>Run pipeline</button>
                        <button onClick={() => loadPipelineDetail(pipeline.id)}>Detail</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {selectedPipelineDetail && (
            <div style={{ marginTop: "20px", padding: "15px", border: "1px solid #ccc" }}>
              <h2>Detail pipeline</h2>

              <p><strong>Název:</strong>{selectedPipelineDetail.pipeline.name}</p>
              <p><strong>Schedule:</strong>{selectedPipelineDetail.pipeline.schedule}</p>
              <p><strong>Aktivní:</strong>{selectedPipelineDetail.pipeline.active ? "Ano" : "Ne"}</p>

              <h3>Dataset</h3>
              {selectedPipelineDetail.dataset ? (
                <>
                  <p><strong>Název datasetu:</strong> {selectedPipelineDetail.dataset.name}</p>
                  <p><strong>Popis:</strong> {selectedPipelineDetail.dataset.description}</p>
                  <p><strong>Owner:</strong> {selectedPipelineDetail.dataset.owner}</p>
                </>
              ) : ( <p>Dataset nenalezen.</p>)}

              <h3>Statistiky</h3>
              <p>Celkem runů: {selectedPipelineDetail.statistics.total_runs}</p>
              <p>Úspěšné runy: {selectedPipelineDetail.statistics.success_runs}</p>
              <p>Failed runy: {selectedPipelineDetail.statistics.failed_runs}</p>

              <h3>Runy této pipeline</h3>
              {selectedPipelineDetail.runs.length === 0 ? (
                <p>Tato pipeline zatím nemá žádné runy.</p>) 
                : (
                  <ul>
                    {selectedPipelineDetail.runs.map((run) => (
                      <li key={run.id}>Run #{run.id} – {run.status}</li>))}
                  </ul>
              )}

              <h3>Alerty této pipeline</h3>
              {selectedPipelineDetail.alerts.length === 0 ? (
                <p>Tato pipeline nemá žádné alerty.</p>) 
                : (
                  <ul>
                    {selectedPipelineDetail.alerts.map((alert) => (
                      <li key={alert.id}>
                        {alert.severity}: {alert.message}
                      </li>
                    ))}
                  </ul>
                )}
            </div>
          )}

        {selectedRunSteps.length > 0 && (
          <div
            style={{
              marginTop: "20px",
              padding: "15px",
              border: "1px solid #ccc",
              background: "white",
            }}
          >
              <h2>Run Steps</h2>

              <div className="table-detail-wrapper">
                <table border="1" cellPadding="8">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Name</th>
                      <th>Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    {selectedRunSteps.map((step) => (
                      <tr key={step.id}>
                        <td>{step.id}</td>
                        <td>{step.name}</td>

                        <td>
                          <span
                            style={{
                              color:
                                step.status === "success"
                                  ? "green"
                                  : step.status === "failed"
                                  ? "red"
                                  : "orange",
                              fontWeight: "bold",
                            }}
                          >
                            {step.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
            </div>
          </div>
        )}
        </div>
      </div>

      <div className="section">
        <div className="section-inner">
          <h2>Runy</h2>
          {runs.length === 0 ? (
            <p>Zatím nejsou vytvořené žádné runy.</p>
            ) : (
            <div className="table-wrapper">
              <table border="1" cellPadding="8">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Pipeline ID</th>
                    <th>Status</th>
                    <th>Started at</th>
                    <th>Finished at</th>
                    <th>Records processed</th>
                    <th>Error message</th>
                    <th>Akce</th>
                    <th>Detail</th>
                  </tr>
                </thead>

                <tbody>
                  {runs.map((run) => (
                    <tr key={run.id}>
                      <td>{run.id}</td>
                      <td>{run.pipeline_id}</td>
                      <td>
                        {/* změny barvy statusu */}
                        <span 
                          style={{
                            color: 
                              run.status === "success" 
                                ? "green" 
                                : run.status === "failed" 
                                ? "red" : "orange",
                            fontWeight: "bold",
                        }}>
                          {run.status}
                        </span>
                      </td>
                      <td>{run.started_at}</td>
                      <td>{run.finished_at || "-"}</td>
                      <td>{run.records_processed}</td>
                      <td>{run.error_message || "-"}</td>
                      <td>
                        {run.status === "running" ? (
                            <>
                              <button onClick={() => updateRun(run.id, "success")}>Mark success</button>
                              <button onClick={() => updateRun(run.id, "failed")}>Mark failed</button>
                            </>
                          ) : (<span style={{ color: "#6B7280" }}><small>Completed</small></span>)
                        }
                      </td>
                      <td><button onClick={() => loadRunSteps(run.id)}>Detail</button></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      <div className="section">
        <div className="section-inner">
          <h2>Alerty</h2>
          {alerts.length === 0 ? (
            <p>Žádné alerty.</p>
            ) : (
            <div className="table-wrapper">
              <table border="1" cellPadding="8">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Pipeline ID</th>
                    <th>Run ID</th>
                    <th>Message</th>
                    <th>Severity</th>
                    <th>Created at</th>
                  </tr>
                </thead>

                <tbody>
                  {alerts.map((alert) => (
                    <tr key={alert.id}>
                      <td>{alert.id}</td>
                      <td>{alert.pipeline_id}</td>
                      <td>{alert.run_id}</td>
                      <td>{alert.message}</td>
                      <td>{alert.severity}</td>
                      <td>{alert.created_at}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

    </div>
  );
}

export default App;