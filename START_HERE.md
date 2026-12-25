# Start the teaching notebooks

This archive contains the notebooks, helper code, open dataset and dependency specification for the six core teaching modules and optional PLGA extension. It contains no applicant materials, private research data, credentials, or real hardware commands.

1. Extract the archive.
2. In the extracted `ai-formulation-teaching` directory, create a Python 3.10+ virtual environment: `python -m venv .venv`.
3. Activate the environment (macOS/Linux: `source .venv/bin/activate`; Windows PowerShell: `.venv\Scripts\Activate.ps1`).
4. Run `python -m pip install -r requirements.txt`, then `python -m jupyterlab`.
5. Open `notebooks/01_problem-and-data.ipynb` and follow the learning sequence. The core notebooks have saved executed outputs; they can also be read without rerunning.
6. The optional PLGA extension requires downloading `mp_dataset_initial_formulation.xlsx` from https://doi.org/10.17632/zzvtdrcy76.2. Its real-data branch has not been tested; use module 03 as the runnable alternative.

See `data/README.md` for sources, licenses, limits and the distinction between published and synthetic data. These are proposed materials, not evidence of previously delivered courses. The standalone course website is in the full repository, not this smaller student archive.
