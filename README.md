# OKR Flow

## Installation

The notebooks in this repository use Python 3.12. Clone the repository and enter its directory:

```sh
git clone https://github.com/davidvanchiyil/okrflow.git
cd okrflow
```

### Using `uv`

If you have [uv](https://docs.astral.sh/uv/) installed, sync the project dependencies and create a Jupyter kernel:

```sh
uv sync --all-groups
uv run python -m ipykernel install --user --name okrflow --display-name "Python (okrflow)"
```

Start JupyterLab with `uv run jupyter lab`, then select **Python (okrflow)** as the notebook kernel.
### OR
### Using Python and pip

With Python 3.12 installed, create and activate a virtual environment, then install the project and notebook dependencies:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m ipykernel install --user --name okrflow --display-name "Python (okrflow)"
```

If on Windows, activate the environment with `.venv\Scripts\activate` instead of the `source` command. Start JupyterLab with `jupyter lab` and choose **Python (okrflow)** as the kernel.
