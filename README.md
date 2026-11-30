# StereoCheck

**A SMILES-based stereochemistry identifier with 2D and interactive 3D molecular visualization.**

StereoCheck is an educational Python application for exploring molecular chirality. Enter a SMILES string to inspect stereogenic centers, view assigned CIP labels, and examine the molecule in 2D and 3D.

> **Scope:** R/S labels displayed by the application are assigned by RDKit. The determinant-based geometry function and simplified CIP comparator developed during the project are exploratory modules, not a general-purpose CIP implementation.

## Features

| Capability | Description |
|---|---|
| SMILES parsing | Reads molecular structures from SMILES |
| Chiral-center detection | Reports atom index, element, and configuration |
| CIP labels | Displays R/S or ? for unassigned centers |
| 2D visualization | Draws stereochemical bond notation |
| 3D visualization | Generates and optimizes molecular conformers |
| Bond-order rendering | Distinguishes single, double, and triple bonds |
| Error handling | Handles invalid SMILES and molecules without chiral centers |

## Screenshots

### Application overview

![StereoCheck overview](screenshots/01-stereocheck-overview.png)

### Interactive 3D molecular structure

![3D structure](screenshots/02-3D-structure.png)

### Analysis results

![Analysis results](screenshots/03-Analysis%20Results.png)

## How It Works

```mermaid
flowchart TD
    A[SMILES Input] --> B[RDKit Parsing]
    B --> C{Valid Structure?}
    C -- No --> D[Input Error]
    C -- Yes --> E[Chiral Center Detection]
    E --> F[CIP Assignment]
    E --> G[2D Visualization]
    E --> H[3D Conformer Generation]
    F --> I[Analysis Results]
    G --> I
    H --> I
```

## Example Test Cases

| Test | SMILES | Expected Result |
|---|---|---|
| Single center | `N[C@@](C)(O)Cl` | S |
| Mirror structure | `N[C@](C)(O)Cl` | R |
| Multiple centers | `N[C@@H](C)[C@H](O)C(=O)O` | S, S |
| Unassigned centers | `NC(C)C(O)C(=O)O` | ?, ? |
| No chiral centers | `CCO` | Empty center list |
| Invalid SMILES | `N[C@@](C)(O` | Input error |

## Technology Stack

- Python — application logic
- RDKit — molecular parsing and stereochemistry assignment
- NumPy — coordinate processing
- Plotly — interactive 3D visualization
- Gradio — web interface
- Pillow — 2D image handling

## Installation

```bash
python -m pip install -r requirements.txt
```

## Run

```bash
python stereocheck.py
```

Open the Gradio URL printed in the terminal. The default configuration does not create a public sharing link.

## Run Tests

```bash
python -m unittest tests.py -v
```

The regression test file contains six checks covering single-center assignment, mirror inversion, multiple centers, unassigned centers, molecules without chiral centers, and invalid SMILES.

The application was also manually exercised in Google Colab, including 2D stereochemical bond rendering and 3D single-, double-, and triple-bond visualization. The automated tests focus on analysis results rather than visual regression.

## Limitations

- This is an educational/demo application, not a validated cheminformatics or clinical tool.
- R/S assignment is performed by RDKit. The custom simplified CIP experiment does not implement every CIP sequence rule.
- The 3D model is a computationally generated conformer, not an experimentally determined structure.
- Aromatic bonds use a simplified parallel-line representation in the 3D view.
- Local execution depends on compatible Python package builds and system security policies.

## Project Structure

```text
StereoCheck/
├── stereocheck.py
├── tests.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Development Background

StereoCheck began as an exploration of stereochemical geometry and CIP priority comparison. During development, the project separated exploratory custom algorithms from the RDKit-backed R/S assignment, then added molecular visualization and regression examples.

This distinction is intentional: the application reports the configurations assigned by RDKit rather than overstating the capabilities of the experimental custom comparator.
## Development notes

The prototype was developed and functionally checked in Google Colab. Local execution depends on the user's Python, RDKit, and Windows code-integrity environment.
