import { useEffect, useState } from "react";

const API = "http://localhost:8000/api/v1";

type Dataset = {
  id: string; filename: string; rows: number; columns_count: number;
  missing_values: number; status: string;
};
type Model = {
  id: string; version: string; algorithm: string; accuracy: number;
  precision: number; recall: number; f1_score: number; is_active: boolean;
  feature_names: string[];
};

export default function App() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [models, setModels] = useState<Model[]>([]);
  const [message, setMessage] = useState("");
  const [target, setTarget] = useState("is_fraud");
  const [selectedDataset, setSelectedDataset] = useState("");
  const [prediction, setPrediction] = useState("");

  async function refresh() {
    try {
      const [d, m] = await Promise.all([
        fetch(`${API}/datasets`), fetch(`${API}/models`)
      ]);
      if (!d.ok || !m.ok) throw new Error("API request failed");
      const datasetRows: Dataset[] = await d.json();
      setDatasets(datasetRows);
      setModels(await m.json());
      if (!selectedDataset && datasetRows.length) setSelectedDataset(datasetRows[0].id);
    } catch {
      setMessage("Cannot reach API. Start FastAPI at http://localhost:8000.");
    }
  }

  useEffect(() => { refresh(); }, []);

  async function upload(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    const body = new FormData();
    body.append("file", file);
    const response = await fetch(`${API}/datasets/upload`, { method: "POST", body });
    const result = await response.json();
    setMessage(response.ok ? `Uploaded ${result.filename}` : (result.detail || "Upload failed"));
    await refresh();
  }

  async function train() {
    if (!selectedDataset) return setMessage("Upload a dataset first.");
    const response = await fetch(`${API}/training/${selectedDataset}`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ target_column: target, algorithm: "random_forest" })
    });
    const result = await response.json();
    setMessage(response.ok ? `Trained ${result.version}. Activate it in Models.` : (result.detail || "Training failed"));
    await refresh();
  }

  async function activate(modelId: string) {
    const response = await fetch(`${API}/models/${modelId}/activate`, { method: "POST" });
    setMessage(response.ok ? "Model activated." : "Could not activate model.");
    await refresh();
  }

  async function predictDemo() {
    const active = models.find(m => m.is_active);
    if (!active) return setMessage("Train and activate a model first.");
    const sample: Record<string, number> = {};
    active.feature_names.forEach((feature, index) => {
      // Demo values only; enter real feature values through the API for meaningful predictions.
      sample[feature] = [30, 500, 500, 2, 0.2, 0][index] ?? 0;
    });
    const response = await fetch(`${API}/predictions`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ features: sample })
    });
    const result = await response.json();
    setPrediction(JSON.stringify(result, null, 2));
  }

  return <main className="shell">
    <header>
      <div><p className="eyebrow">MACHINE LEARNING OPERATIONS</p><h1>ModelOps</h1>
      <p className="sub">Insurance fraud detection lifecycle</p></div>
      <button onClick={refresh}>Refresh data</button>
    </header>
    {message && <div className="notice">{message}</div>}
    <section className="stats">
      <article><span>Datasets</span><strong>{datasets.length}</strong></article>
      <article><span>Registered models</span><strong>{models.length}</strong></article>
      <article><span>Active models</span><strong>{models.filter(m => m.is_active).length}</strong></article>
    </section>
    <section className="panel">
      <h2>1. Dataset management</h2>
      <p>Upload a CSV file. The backend profiles it and stores its metadata in PostgreSQL.</p>
      <label className="upload">Choose CSV file<input type="file" accept=".csv" onChange={upload} /></label>
      <div className="table-wrap"><table><thead><tr><th>File</th><th>Rows</th><th>Columns</th><th>Missing values</th></tr></thead>
        <tbody>{datasets.map(d => <tr key={d.id}><td>{d.filename}</td><td>{d.rows}</td><td>{d.columns_count}</td><td>{d.missing_values}</td></tr>)}
        {!datasets.length && <tr><td colSpan={4}>No datasets uploaded yet.</td></tr>}</tbody></table></div>
    </section>
    <section className="panel">
      <h2>2. Model training</h2>
      <p>Select a dataset and the column the model should learn to predict.</p>
      <div className="controls">
        <select value={selectedDataset} onChange={e => setSelectedDataset(e.target.value)}>
          <option value="">Select dataset</option>{datasets.map(d => <option key={d.id} value={d.id}>{d.filename}</option>)}
        </select>
        <input value={target} onChange={e => setTarget(e.target.value)} placeholder="Target column e.g. is_fraud" />
        <button onClick={train}>Train Random Forest</button>
      </div>
    </section>
    <section className="panel">
      <h2>3. Model registry</h2>
      <p>Compare model metrics and activate the version used by prediction APIs.</p>
      <div className="table-wrap"><table><thead><tr><th>Version</th><th>Algorithm</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th><th>Action</th></tr></thead>
      <tbody>{models.map(m => <tr key={m.id}><td>{m.version}{m.is_active && <span className="active"> ACTIVE</span>}</td><td>{m.algorithm}</td>
        <td>{(m.accuracy * 100).toFixed(1)}%</td><td>{(m.precision * 100).toFixed(1)}%</td><td>{(m.recall * 100).toFixed(1)}%</td><td>{(m.f1_score * 100).toFixed(1)}%</td>
        <td><button className="small" onClick={() => activate(m.id)}>Activate</button></td></tr>)}
      {!models.length && <tr><td colSpan={7}>No trained models yet.</td></tr>}</tbody></table></div>
    </section>
    <section className="panel">
      <h2>4. Prediction smoke test</h2>
      <p>Runs a small illustrative record against the active model. For actual feature values use the API docs.</p>
      <button onClick={predictDemo}>Run demo prediction</button>
      {prediction && <pre>{prediction}</pre>}
    </section>
    <footer>ModelOps learning project · FastAPI · Scikit-learn · MLflow · PostgreSQL</footer>
  </main>;
}
