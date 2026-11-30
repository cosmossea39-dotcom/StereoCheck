
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rdkit import Chem
import gradio as gr

from stereocheck import demo

app = FastAPI(
    title="StereoCheck API",
    description="Molecular stereochemistry analysis API"
)

# Allow the local Ketcher editor to communicate with the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class MolfileRequest(BaseModel):
    molfile: str


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "StereoCheck",
        "rdkit": Chem.rdBase.rdkitVersion
    }


@app.post("/api/analyze-molfile")
def analyze_molfile(payload: MolfileRequest):

    if not payload.molfile.strip():
        raise HTTPException(
            status_code=400,
            detail="Molfile is empty."
        )

    try:
        mol = Chem.MolFromMolBlock(
            payload.molfile,
            sanitize=True,
            removeHs=True,
            strictParsing=True
        )
    except Exception as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Molfile parsing failed: {exc}"
        )

    if mol is None:
        raise HTTPException(
            status_code=422,
            detail="Invalid molecular structure."
        )

    Chem.AssignStereochemistry(
        mol,
        cleanIt=True,
        force=True
    )

    centers = Chem.FindMolChiralCenters(
        mol,
        includeUnassigned=True,
        includeCIP=True
    )

    results = []

    for atom_index, configuration in centers:
        atom = mol.GetAtomWithIdx(atom_index)

        results.append({
            "atom_index": atom_index,
            "element": atom.GetSymbol(),
            "configuration": configuration
        })

    return {
        "canonical_smiles": Chem.MolToSmiles(
            mol,
            isomericSmiles=True
        ),
        "chiral_centers": results,
        "message": (
            "No chiral centers detected."
            if not results
            else f"Detected {len(results)} chiral center(s)."
        )
    }


# Preserve the original Gradio application.
app = gr.mount_gradio_app(
    app,
    demo,
    path="/legacy"
)
