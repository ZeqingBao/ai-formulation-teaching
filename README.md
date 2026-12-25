# AI & Formulation — Open Teaching Resources

Zeqing Bao, PhD | Proposed sample course materials for pharmaceutical sciences and autonomous formulation development.

This is a standalone teaching prototype, not an official University of Toronto course or evidence of prior course delivery.

## Start

Open the [course website](https://zeqingbao.github.io/ai-formulation-teaching/) in a browser to read the six core lessons, executed outputs and assessment criteria. The seventh, optional PLGA extension uses an external public file. All materials in this repository are examples prepared for future teaching.

| Module | Course alignment | Evidence |
|---|---|---|
| 01 Problem and data | Foundations, weeks 1–3 | Published nanoformulation data and binary-solvent paper; explicitly synthetic illustration |
| 02 PCA and clustering | Foundations, week 4 | Published nanoformulation composition |
| 03 Prediction and validation | Foundations, weeks 5–8 | Published nanoformulation size and quality; chronological within-campaign test |
| 04 Active learning and BO | Foundations 10–11; Advanced 4–6 | Synthetic feasible simplex, matched starts and budgets |
| 05 Multi-objective optimization | Advanced, week 8 | Published paper discussion; synthetic costs and approximate hypervolume |
| 06 Virtual SDL and LLMs | Advanced, weeks 9–12 | Published CMC workflow; synthetic screening, mock LLM outputs and failure events |
| 07 PLGA extension | Foundations, weeks 2, 4–8/project | Public CC BY dataset; file unavailable in current environment, actual-data branch untested |

## Run without installing Python locally (preferred)

- **Google Colab:** click Open in Google Colab on the lesson page, sign in and select Run all. Use Copy to Drive for an independent copy. Each online notebook automatically loads the public dataset, license and helper code from a pinned GitHub commit, verifies their SHA-256 hashes, and installs missing packages only inside Colab. Internet access is needed on first load. No Drive mount or repository clone required. A Google account is generally required to run/save notebooks. Free resources are subject to Colab limits.
- **Browser lab (JupyterLite):** the `online/lite/` notebooks use the Python (Pyodide) kernel and load scientific libraries automatically using piplite. No account, server or paid AI needed; first load needs internet and packages/browser support can vary. Download your notebook to keep a copy. The optional PLGA extension still needs the external public data file.
- **Static lesson pages:** use the executed outputs and equivalent reasoning-based assessment if neither online route is accessible.

The online editions are checked for resource integrity and lesson logic; local tests simulate the two download APIs and the GitHub Actions run verifies actual public file downloads. Colab's hosted runtime and the JupyterLite browser package initialization have not yet been verified. The local lesson pages also link directly to the published Colab and browser lab editions; the core materials do not require manual downloads or uploads.

## Optional local run

Download or clone the repository (or extract the course pack). From the project directory, using Python 3.10 or later:

```sh
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m jupyterlab
```

Open a notebook in `notebooks/` and Run All. The included NumPy implementations deliberately expose the learning logic; scikit-learn supplies an optional tree and Matplotlib makes illustrative figures. For equal-access alternatives, use the static pages with executed results, explain the calculations and submit pseudocode or written reasoning. No paid AI service or lab hardware is required.

## Data and evidence

See [data provenance](data/README.md). The real bundled data are taken from the published [SDL5_Nano repository](https://github.com/ZeqingBao/SDL5_Nano), with its MIT license reproduced in full. The original source is credited and the file is byte-identical. The examples do not reproduce the original analysis or claim generalizable predictions for new drugs. Synthetic responses, mock LLM outputs, and illustrative campaign budgets are independent teaching examples.

## Assessment and course delivery

The activities are representative practice exercises, not additional assessments beyond the proposed syllabi. They include objectives, instructions, independent reasoning, six-point sample criteria and accessible alternatives. The core examples demonstrate the planned pedagogical progression; all 24 weekly sessions and full instructor materials are not yet implemented.

## Reproduce or verify

```sh
python build_course.py
python tests/verify_project.py
```

The static site and notebook outputs are generated from the same lesson source. If you want to check code execution using an existing compatible IPython installation, run `python tests/verify_ipython.py`. For an environment that allows local kernel ports, `python tests/verify_kernel.py`.

Development checks: all seven notebooks' code cells ran in the development environment (including scikit-learn tree and Matplotlib charts under the installed legacy Anaconda Python), with the optional PLGA actual-data branch explicitly skipped; IPython cell execution independently passed. Initial Jupyter kernel launch was blocked by local socket permissions, so a full kernel session was not verified. The recommended modern dependency environment has not yet been installed end-to-end. See the machine-readable test reports in `tests/`.

## Publication

Static HTML, CSS, local charts, data and notebooks are suitable for GitHub Pages. The workflow in `.github/workflows/pages.yml` creates an allowlisted artifact for the standalone public repository `ZeqingBao/ai-formulation-teaching` only. The repository is published and Pages is configured to use GitHub Actions. It installs JupyterLite, builds `play/` from the portable notebooks and verifies the notebook contents. Only after successful build does it generate `deployment.json`; the site pins the direct Colab links to the deployed commit. The initial build and deploy succeeded and a Colab notebook opened directly; full hosted execution and browser runtime remain unverified. To test the static artifact locally, run `python scripts/build_pages.py --static-only --output /tmp/unique-course-preview`. If teaching resources change, publish the updated resource files and update the immutable RESOURCE_COMMIT in scripts/build_online.py before regenerating the online editions. To build the actual browser lab locally, install `requirements-lite.txt` and omit `--static-only`.
 Keep applicant CVs, job materials, and unpublished research outside this repository. Publish only after content and sharing review. No credentials or API keys are needed. The code is newly created for instruction; licensing of newly authored materials is for the project owner to decide. The upstream data license is retained separately.
