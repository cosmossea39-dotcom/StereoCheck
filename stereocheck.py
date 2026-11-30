# StereoCheck V1
# Core R/S identification uses RDKit. The custom determinant/CIP experiments
# remain separate research modules and are not used as a general CIP engine.

import gradio as gr
import numpy as np
import plotly.graph_objects as go
import io

from PIL import Image

from rdkit import Chem
from rdkit.Chem import AllChem, rdDepictor
from rdkit.Chem.Draw import rdMolDraw2D


def StereoCheck(smiles):

    mol = Chem.MolFromSmiles(smiles)

    if mol is None:
        raise ValueError("Invalid SMILES!")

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
            "Atom index": atom_index,
            "Element": atom.GetSymbol(),
            "Configuration": configuration
        })

    return {
        "mol": mol,
        "Canonical SMILES": Chem.MolToSmiles(
            mol,
            isomericSmiles=True
        ),
        "Chiral centers": results
    }


def draw_2d_molecule(mol, chiral_centers):

    mol2d = Chem.Mol(mol)

    # 生成二维坐标
    rdDepictor.Compute2DCoords(mol2d)

    # 预处理分子，自动生成立体楔形键
    prepared_mol = rdMolDraw2D.PrepareMolForDrawing(
        mol2d,
        kekulize=True,
        addChiralHs=True,
        wedgeBonds=True
    )

    # 创建绘图画布
    drawer = rdMolDraw2D.MolDraw2DCairo(
        1000, 700
    )

    options = drawer.drawOptions()
    options.addStereoAnnotation = True
    options.bondLineWidth = 2
    options.padding = 0.12
    options.clearBackground = True

    # 绘制预处理后的分子
    drawer.DrawMolecule(prepared_mol)

    drawer.FinishDrawing()

    # 转换成图片
    png_data = drawer.GetDrawingText()

    image = Image.open(
        io.BytesIO(png_data)
    ).convert("RGB")

    return image


def build_3d_view(mol):

    mol3d = Chem.AddHs(Chem.Mol(mol))

    # 生成三维坐标
    params = AllChem.ETKDGv3()
    params.randomSeed = 42

    status = AllChem.EmbedMolecule(
        mol3d, params
    )

    if status != 0:
        raise ValueError("3D generation failed")

    # 优化构象
    if AllChem.MMFFHasAllMoleculeParams(mol3d):
        AllChem.MMFFOptimizeMolecule(mol3d)
    else:
        AllChem.UFFOptimizeMolecule(mol3d)

    conf = mol3d.GetConformer()

    positions = np.array([
        list(conf.GetAtomPosition(i))
        for i in range(mol3d.GetNumAtoms())
    ])

    colors = {
        "C": "#777777",
        "O": "#E53935",
        "N": "#304FFE",
        "Cl": "#43A047",
        "H": "#BBBBBB",
        "F": "#66BB6A",
        "S": "#FBC02D",
        "Br": "#8D4A32"
    }

    fig = go.Figure()


    # 5. 绘制化学键：区分单键、双键和三键

    for bond in mol3d.GetBonds():

        i = bond.GetBeginAtomIdx()
        j = bond.GetEndAtomIdx()

        p1 = positions[i]
        p2 = positions[j]

        direction = p2 - p1
        length = np.linalg.norm(direction)

        if length < 1e-8:
            continue

        direction = direction / length

        # 找到与键方向不平行的参考向量
        reference = np.eye(3)[
            np.argmin(np.abs(direction))
        ]

        # 计算垂直于键方向的偏移向量
        perpendicular = np.cross(
            direction, reference
        )
        perpendicular /= np.linalg.norm(perpendicular)

        bond_order = bond.GetBondTypeAsDouble()

        # 根据键级确定绘制几条线
        if bond_order >= 2.5:
            offsets = [-0.10, 0.0, 0.10]

        elif bond_order >= 1.5:
            offsets = [-0.07, 0.07]

        else:
            offsets = [0.0]

        for offset in offsets:

            shift = perpendicular * offset

            start = p1 + shift
            end = p2 + shift

            fig.add_trace(go.Scatter3d(
                x=[start[0], end[0]],
                y=[start[1], end[1]],
                z=[start[2], end[2]],
                mode="lines",
                line=dict(
                    color="#777777",
                    width=5
                ),
                hoverinfo="skip",
                showlegend=False
            ))


    # 绘制原子
    elements = [
        atom.GetSymbol()
        for atom in mol3d.GetAtoms()
    ]

    fig.add_trace(go.Scatter3d(
        x=positions[:, 0],
        y=positions[:, 1],
        z=positions[:, 2],
        mode="markers+text",
        text=[
            e if e != "H" else ""
            for e in elements
        ],
        textposition="top center",
        marker=dict(
            size=[
                10 if e != "H" else 5
                for e in elements
            ],
            color=[
                colors.get(e, "#AAAAAA")
                for e in elements
            ],
            line=dict(
                color="white",
                width=1
            )
        ),
        hovertext=[
            f"Atom {i}: {e}"
            for i, e in enumerate(elements)
        ],
        hoverinfo="text",
        showlegend=False
    ))

    fig.update_layout(
        title=None,
        scene=dict(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            aspectmode="data",
            bgcolor="white"
        ),
        paper_bgcolor="white",
        margin=dict(
            l=10,
            r=10,
            t=10,
            b=10
        ),
        height=550
    )

    return fig


def analyze_molecule(smiles):

    if not smiles.strip():
        return None, None, "", "Please enter SMILES."

    try:

        result = StereoCheck(smiles)

        mol = result["mol"]
        centers = result["Chiral centers"]

        image_2d = draw_2d_molecule(
            mol, centers
        )

        figure_3d = build_3d_view(mol)

        if centers:

            center_text = "\n".join([
                f"Atom {c['Atom index']} | "
                f"{c['Element']} | "
                f"{c['Configuration']}"
                for c in centers
            ])

        else:
            center_text = "No chiral centers detected."

        return (
            image_2d,
            figure_3d,
            result["Canonical SMILES"],
            center_text
        )

    except Exception as e:

        return (
            None,
            None,
            "",
            f"Error: {str(e)}"
        )


with gr.Blocks(title="StereoCheck") as demo:

    gr.Markdown("""
    # StereoCheck

    ### Stereochemistry Identifier

    Analyze molecular chirality using SMILES.
    """)

    smiles_input = gr.Textbox(
        label="SMILES Input",
        placeholder="Enter a molecular SMILES..."
    )

    analyze_button = gr.Button(
        "Analyze",
        variant="primary"
    )

    gr.Markdown("## 2D Molecular Structure")

    molecule_image_2d = gr.Image(
        label="2D Structure",
        type="pil"
    )

    gr.Markdown("## 3D Molecular Structure")

    molecule_plot_3d = gr.Plot(
        label="Interactive 3D Structure"
    )

    gr.Markdown("## Analysis Results")

    canonical_output = gr.Textbox(
        label="Canonical SMILES"
    )

    centers_output = gr.Textbox(
        label="Chiral Centers",
        lines=5
    )

    analyze_button.click(
        fn=analyze_molecule,
        inputs=smiles_input,
        outputs=[
            molecule_image_2d,
            molecule_plot_3d,
            canonical_output,
            centers_output
        ]
    )

import os

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 10000)),
        share=False
    )
