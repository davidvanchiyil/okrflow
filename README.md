# OKR Flow

## Installation

Download this repository using **Code → Download ZIP** on GitHub, then extract it. Alternatively, if you have Git installed:

```sh
git clone https://github.com/davidvanchiyil/okrflow.git
```

Open a terminal in the downloaded or cloned repository folder—the folder containing `pyproject.toml` and `analysis.ipynb`.

Choose **one** installation method below.

### Option 1: Using uv

With [uv](https://docs.astral.sh/uv/) installed, run:

```sh
uv sync --locked
uv run jupyter lab analysis.ipynb
```

<<<<<<< HEAD
Start JupyterLab with `uv run jupyter lab`, then select **Python (okrflow)** as the notebook kernel.
### OR
### Using Python and pip
=======
JupyterLab will open in your browser with `analysis.ipynb`. Keep the terminal running while using the notebook.

### Option 2: Using Python and pip
>>>>>>> 98e39e1 (update README.md and add requirements.txt)

Install Python 3.12 first.

**macOS/Linux:**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyterlab analysis.ipynb
```

<<<<<<< HEAD
If on Windows, activate the environment with `.venv\Scripts\activate` instead of the `source` command. Start JupyterLab with `jupyter lab` and choose **Python (okrflow)** as the kernel.
=======
**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab analysis.ipynb
```

JupyterLab will open in your browser with `analysis.ipynb`. Keep the terminal running while using the notebook.

## Running the analysis

Use the Python kernel from this project’s `.venv` environment if prompted to select a kernel.

Update the notebook’s data paths to point to your own data files before running the relevant analysis cells. Downloading this repository does not provide access to separately stored research data.

Run the setup and function-definition cells first, then the analysis section you want to use.

## Opening the notebook again

Open a terminal in the repository folder.

If you installed with uv:

```sh
uv run jupyter lab analysis.ipynb
```

If you installed with pip, use the commands below.

**macOS/Linux:**

```sh
source .venv/bin/activate
python -m jupyterlab analysis.ipynb
```

**Windows PowerShell:**

```powershell
.\.venv\Scripts\python.exe -m jupyterlab analysis.ipynb
```
>>>>>>> 98e39e1 (update README.md and add requirements.txt)
