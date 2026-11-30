# StereoCheck

**StereoCheck** is a small stereochemistry visualization app. It accepts a molecular SMILES string, identifies stereogenic centers with RDKit, reports assigned CIP labels (R/S) or `?` for unassigned centers, and displays 2D and interactive 3D molecular views.

> **Scope:** R/S labels in the current application are assigned by RDKit. The project's earlier determinant-based geometry function and simplified CIP comparator are exploratory algorithm modules; they are not used as a general-purpose CIP implementation in this app.

## Features

- Parse molecular structures from SMILES.
- Identify chiral centers and report atom index, element, and CIP configuration.
- Display a 2D structure with stereochemical bond notation.
- Generate an ETKDG 3D conformer and optimize it with MMFF (or UFF fallback).
- Display a rotatable 3D model with single, double, and triple bonds drawn with different line counts.
- Handle invalid SMILES and molecules without chiral centers.

## Requirements

- Python with compatible builds of RDKit, NumPy, Pillow, Plotly, and Gradio.
- Install dependencies:

```bash
python -m pip install -r requirements.txt
```

If a Windows security policy blocks native `.pyd` or `.dll` files, use a trusted environment where the packages can load (for example, the tested Google Colab environment). Do not disable system security protections just to run this project.

## Run

```bash
python stereocheck.py
```

Open the local Gradio URL printed in the terminal (normally `http://127.0.0.1:7860`).

## Test

```bash
python -m unittest tests.py -v
```

The regression tests cover:

| Case | Input | Expected result |
|---|---|---|
| Single stereocenter | `N[C@@](C)(O)Cl` | `S` |
| Mirror structure | `N[C@](C)(O)Cl` | `R` |
| Two assigned centers | `N[C@@H](C)[C@H](O)C(=O)O` | `S`, `S` |
| Unassigned centers | `NC(C)C(O)C(=O)O` | `?`, `?` |
| No chiral centers | `CCO` | Empty center list |
| Invalid SMILES | `N[C@@](C)(O` | `ValueError` |

## Important limitations

- This is an educational/demo application, not a validated cheminformatics or clinical tool.
- The 3D structure is a computationally generated conformer, not an experimentally determined structure.
- The 3D bond drawing is a simplified visualization. Aromatic bonds are currently represented using the same parallel-line convention as double bonds.
- The app relies on RDKit for CIP assignment; it does not claim that the custom simplified CIP experiment supports every CIP sequence rule.

## Project structure

```text
StereoCheck/
├── stereocheck.py
├── requirements.txt
├── tests.py
├── README.md
└── .gitignore
```

## Development notes

The prototype was developed and functionally checked in Google Colab. Local execution depends on the user's Python, RDKit, and Windows code-integrity environment.
