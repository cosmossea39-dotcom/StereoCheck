import { useState } from "react";
import { Editor } from "ketcher-react";
import { StandaloneStructServiceProvider } from "ketcher-standalone";

import "ketcher-react/dist/index.css";

const structServiceProvider =
  new StandaloneStructServiceProvider();

export default function App() {
  const [ketcher, setKetcher] = useState(null);
  const [status, setStatus] = useState("Loading editor...");
  const [molfile, setMolfile] = useState("");
  const [error, setError] = useState("");

  async function exportMolecule() {
    if (!ketcher) return;

    try {
      setError("");

      const result = await ketcher.getMolfile();

      if (!result || !result.trim()) {
        setError("Please draw a molecule first.");
        return;
      }

      setMolfile(result);
      setStatus("Molecular structure exported successfully.");
    } catch (err) {
      setError(err.message || "Export failed.");
    }
  }

  async function clearMolecule() {
    if (!ketcher) return;

    try {
      await ketcher.setMolecule("");
      setMolfile("");
      setError("");
      setStatus("Canvas cleared.");
    } catch (err) {
      setError(err.message || "Could not clear canvas.");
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
          disabled={!ketcher}
        >
          Clear
        </button>

        <button
          className="primary"
          onClick={exportMolecule}
          disabled={!ketcher}
        >
          Export Structure
        </button>

      </section>

      <section className="results">

        <h2>Structure Export</h2>

        <p className="status">{status}</p>

        {error && (
          <p className="error">{error}</p>
        )}

        {molfile && (
          <textarea
            readOnly
            value={molfile}
            rows={8}
          />
        )}

      </section>

    </main>
  );
}
