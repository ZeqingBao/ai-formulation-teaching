# Data provenance

## Bundled published experimental records

- File: `nano_aggregated.csv` (176 aggregate records, 31 columns, iterations 0–10).
- Source: [ZeqingBao/SDL5_Nano, first-round aggregated data](https://github.com/ZeqingBao/SDL5_Nano/blob/main/1st_round_screening/aggregated_data.csv).
- Original Git blob SHA: `f4fc610339c24310706da45d72d65c82153a08e7`. The downloaded file is byte-identical (verified with Git hash-object).
- Bao, Z., Le Devedec, F., Huynh, S. *A Data-Driven Workflow for Nanomedicine Optimization Using Active Learning and Automated Experimentation*. Molecular Pharmaceutics 22 (2025), 7465–7477. [DOI](https://doi.org/10.1021/acs.molpharmaceut.5c00933); [open preprint](https://doi.org/10.26434/chemrxiv-2025-h69wz).
- The source repository publishes an MIT license; the exact license is retained in `SDL5_Nano_LICENSE.txt`. Do not attribute the newly written teaching algorithms to the paper.
- Input features are the published composition fractions for the organic and aqueous phases. Rounding produces small departures from unity. Do not renormalize without considering the original definitions.
- For this analysis, `Formulation Quality == 0` marks records with encoded Size = 1000, PDI = 1 and theoretical loading = 0. These are failure/penalty encodings, not measured sizes. This inference is verified in the table and the source analysis notebook filters on Quality == 1. The source notebook calculates theoretical loading as Drug × Formulation Quality, not independently measured concentration. `Solu` is not used as a concentration endpoint. Use only inputs available before characterization to predict outcomes.
- One drug, one adaptive campaign: chronological test iterations are not an external drug/study validation set.

## Other published cases (linked, not bundled)

- PLGA microparticles: [Mendeley Data version 2](https://doi.org/10.17632/zzvtdrcy76.2), CC BY 4.0; [article](https://doi.org/10.1038/s41597-025-04621-9), Table 3. Download `mp_dataset_initial_formulation.xlsx` for the optional extension. The dataset download could not be verified locally; the extension asks learners to inspect and map actual columns rather than invent schema.
- Binary-solvent drug solubility: [article](https://doi.org/10.1186/s13321-024-00911-3), Figures 4–6; [reported repository](https://github.com/Christine-Allen-Lab/Solubility_ML). The article is a real reading case; the numerical toy in module 01 is synthetic and not extracted from the figures.
- Surfactant CMC: [article](https://doi.org/10.1016/j.colsurfa.2025.139041), a published automated characterization workflow; module 06 discusses it conceptually.

The virtual response functions, screening examples, proposed LLM outputs and multi-objective outputs are all expressly synthetic. No synthetic row is mixed with the published nano dataset. No patient records, private lab data or robot protocols are included.
