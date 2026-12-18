# OKR Flow

## Installation

Download this repository using **Code → Download ZIP** on GitHub, then extract it. Alternatively, if you have Git installed:

```sh
git clone https://github.com/davidvanchiyil/okrflow.git
cd okrflow
```

Open a terminal in the repository’s root folder—the folder containing `pyproject.toml`, `okrflow/`, and `notebooks/`.

Choose **one** installation method below.

### Option 1: Using uv

With `uv` installed, create a Python 3.12 environment and install the project:

```sh
uv venv --python 3.12
uv pip install -r requirements.txt -e . ipykernel
```

This installs the dependencies, the notebook kernel, and OKR Flow in **editable mode**. Changes to the Python files in `okrflow/` are available without reinstalling the package, although you may need to restart your notebook kernel.

### Option 2: Using Python and pip

Install Python 3.12 first.

**macOS/Linux:**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -e . ipykernel
```

**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -e . ipykernel
```

The Windows commands use the environment’s Python directly, so activating the environment is not required.

## Running the analysis

Open the repository folder in an IDE that supports notebooks, such as VS Code. In VS Code, install the **Python** and **Jupyter** extensions if prompted. The Jupyter extension provides notebook support inside VS Code; you do not need to launch JupyterLab.

Open a notebook from `notebooks/`, then select the Python kernel from this project’s `.venv` environment:

- **macOS/Linux:** `.venv/bin/python`
- **Windows:** `.venv\Scripts\python.exe`

Run the notebook’s import and setup cells first. The installed package can be imported from any notebook:

```python
from okrflow import *
import matplotlib.pyplot as plt
```

Update the notebook’s data paths to point to your own data files, then run the analysis cells you need. Downloading this repository does not provide access to separately stored research data.

After editing functions in `okrflow/`, restart the notebook kernel and rerun the import and setup cells to load the changes.

## Project structure

```text
okrflow/
├── pyproject.toml
├── requirements.txt
├── uv.lock
├── README.md
├── okrflow/
│   ├── __init__.py
│   ├── analysis.py
│   ├── preprocessing.py
│   └── helpers.py
└── notebooks/
    └── test.ipynb
```

Reusable functions live in `okrflow/`. Notebooks in `notebooks/` import those functions for specific analyses.