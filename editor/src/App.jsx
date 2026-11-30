
import { useState } from "react";
import { Editor } from "ketcher-react";
import { StandaloneStructServiceProvider } from "ketcher-standalone";

import "ketcher-react/dist/index.css";

const structServiceProvider =
  new StandaloneStructServiceProvider();

const API_URL = "https://stereocheck.onrender.com";

export default function App() {
  const [ketcher, setKetcher] = useState(null);
  const [status, setStatus] = useState("Loading editor...");
  const [molfile, setMolfile] = useState("");
  const [results, setResults] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function analyzeMolecule() {
    if (!ketcher || loading) return;

    try {
      setLoading(true);
      setError("");
      setResults(null);

      const mol = await ketcher.getMolfile();

      if (!mol || !mol.trim()) {
        throw new Error("Please draw a molecule first.");
      }

      setMolfile(mol);
      setStatus("Analyzing molecular structure...");

      const response = await fetch(
        `${API_URL}/api/analyze-molfile`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Accept": "application/json"
          },
          body: JSON.stringify({
            molfile: mol
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || `Server error: ${response.status}`
        );
      }

      setResults(data);
      setStatus("Analysis completed successfully.");

    } catch (err) {
      setError(err.message || "Analysis failed.");
      setStatus("Analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  async function exportMolecule() {
    if (!ketcher) return;

    try {
      const mol = await ketcher.getMolfile();

      if (!mol || !mol.trim()) {
        setError("Please draw a molecule first.");
        return;
      }

      setMolfile(mol);
      setError("");
      setStatus("Molecular structure exported.");

    } catch (err) {
      setError(err.message);
    }
  }

  async function clearMolecule() {
    if (!ketcher) return;

    try {
      await ketcher.setMolecule("");

      setMolfile("");
      setResults(null);
      setError("");
      setStatus("Canvas cleared.");

    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main className="page">

      <header className="header">
        <div>
          <p className="eyebrow">STEREOCHECK</p>

          <h1>Molecular Structure Editor</h1>

          <p className="intro">
            Draw your molecule and specify its
            stereochemistry using wedge and dashed bonds.
          </p>
        </div>
      </header>

      <section className="editor-container">
        <Editor
          staticResourcesUrl={import.meta.env.BASE_URL}
          structServiceProvider={structServiceProvider}
          disableMacromoleculesEditor
          onInit={(instance) => {
            setKetcher(instance);
            setStatus("Editor ready. Draw a molecule.");
          }}
          errorHandler={(message) => {
            setError(String(message));
          }}
        />
      </section>

      <section className="controls">

        <button
          className="secondary"
          onClick={clearMolecule}
          disabled={!ketcher || loading}
        >
          Clear
        </button>

        <button
          className="secondary"
          onClick={exportMolecule}
          disabled={!ketcher || loading}
        >
          Export Structure
        </button>

        <button
          className="primary"
          onClick={analyzeMolecule}
          disabled={!ketcher || loading}
        >
          {loading ? "Analyzing..." : "Analyze Structure"}
        </button>

      </section>

      <section className="results">

        <h2>Analysis Results</h2>

        <p className="status">{status}</p>

        {error && (
          <p className="error">{error}</p>
        )}

        {results && (
          <div className="analysis-results">

            <h3>Canonical SMILES</h3>
            <pre>{results.canonical_smiles}</pre>

            <h3>Chiral Centers</h3>

            {results.chiral_centers.length === 0 ? (
              <p>No chiral centers detected.</p>
            ) : (
              results.chiral_centers.map((center) => (
                <div key={center.atom_index}>
                  Atom {center.atom_index + 1} |
                  {center.element} |
                  <strong>
                    {" "}{center.configuration}
                  </strong>
                </div>
              ))
            )}

            <p>{results.message}</p>

          </div>
        )}

        {molfile && (
          <details>
            <summary>View exported Molfile</summary>
            <textarea
              readOnly
              value={molfile}
              rows={8}
            />
          </details>
        )}

      </section>

    </main>
  );
}
