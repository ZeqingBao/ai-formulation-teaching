"""Source for the six teaching notebooks and their website pages."""
from textwrap import dedent

def M(t): return ("markdown",dedent(t).strip())
def C(t): return ("code",dedent(t).strip())

SETUP = C("""
from pathlib import Path
import sys
ROOT = Path.cwd()
if not (ROOT / "lab_utils.py").exists():
    ROOT = ROOT.parent
assert (ROOT / "lab_utils.py").exists(), "Start Jupyter from the repository or notebooks folder."
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import lab_utils as u
""")

MODULES=[
dict(id="01",slug="problem-and-data",title="From pharmaceutical question to dataset",course="Foundations",time="60 min",week="Weeks 1–3",kind="Published data + reading + synthetic toy",summary="Define the decision, inspect the evidence, and separate inputs, measured outcomes and proxies.",cells=[
M("""
# From pharmaceutical question to dataset

**Learning objectives:** identify a formulation decision; distinguish inputs, outcomes and proxies; audit provenance, units and missingness.

**Before class (10 min):** Read Figures 4–6 of Bao et al., [binary-solvent solubility study](https://doi.org/10.1186/s13321-024-00911-3). Explain why solvent composition, temperature and drug identity matter. Which measurements would you request for an unseen drug? This is a published case, not a reproduction of the original model or figures.

## 1. Inspect published data (15 min)

We use the openly reported aceclofenac nanoformulation campaign from Bao et al., [Molecular Pharmaceutics 2025](https://doi.org/10.1021/acs.molpharmaceut.5c00933). The [original aggregate CSV](https://github.com/ZeqingBao/SDL5_Nano/blob/main/1st_round_screening/aggregated_data.csv) is bundled unchanged. Each row is an aggregated candidate from one campaign; it is not an independent drug or clinical observation. Read the data provenance document in the repository.
"""),SETUP,C("""
df = u.load_nano()
print("Records, columns:", df.shape)
print("Missing cells:", int(df.isna().sum().sum()))
print(df[["trial_index","iteration","Drug","Size","PDI","Formulation Quality","Theoretical loading"]].head(6).to_string(index=False))
"""),
M("""
## 2. Quality is a separate question (15 min)

The source analysis examines records passing its formulation-quality screen. Failed rows use penalty codes (Size 1000, PDI 1), not physical particle-size measurements. Theoretical loading is calculated from the drug fraction and quality flag; it is not measured drug loading. Do not train a size regression on failure codes as if they were DLS measurements. Do not use measured PDI, size, quality, or any derived outcome as a design-time predictor.
"""),C("""
quality = df.groupby("Formulation Quality").agg(n=("trial_index","size"),min_size=("Size","min"),max_size=("Size","max"))
print(quality.to_string())
print("Organic-phase sum range:", df[u.ORGANIC].sum(axis=1).agg(["min","max"]).round(4).to_dict())
print("Aqueous-phase sum range:", df[u.AQUEOUS].sum(axis=1).agg(["min","max"]).round(4).to_dict())
assert np.allclose(df["Theoretical loading"], df["Drug"] * df["Formulation Quality"])
"""),M("""
## 3. A synthetic solubility illustration (10 min)

The following dimensionless response is a deliberately simple *simulation*, not solubility measured in the published study. Observe how solvent fraction and temperature can interact; never use these values to recommend a real formulation.
"""),C("""
fraction = np.array([0.0,0.25,0.5,0.75,1.0])
temps = [298,308,318]
toy = pd.DataFrame({"solvent_fraction":fraction})
for T in temps:
    toy[f"toy_response_{T}K"] = 0.2 + 1.4*fraction + .008*(T-298)*(1+fraction)
print(toy.round(3).to_string(index=False))
"""),M("""
## Exercise (20 min)

1. Write one prediction question about solvent solubility and one decision question about nanoformulation optimization. Identify inputs, response, units, constraints and who needs the result.
2. Select a legitimate design-time input set and list three columns that must not enter the regression. Explain the failure code and theoretical loading.
3. Compare two rows of the toy table and interpret the temperature–composition interaction. Explain which real measurements are needed before a pharmaceutical decision.

**Assessment (6 points):** question and endpoint (2), data audit and leakage reasoning (2), evidence and limitations (2). No programming speed criterion.

**No-account alternative:** work from the printed tables and submit the same explanations. The optional PLGA extension uses a second published dataset once downloaded.
""")]),
dict(id="02",slug="exploration",title="Explore formulation space with PCA and clustering",course="Foundations",time="60 min",week="Week 4",kind="Published experimental data",summary="Use composition-only representations to identify patterns without claiming mechanisms.",cells=[
M("""
# Explore formulation space with PCA and clustering

**Learning objectives:** scale composition features, interpret PCA loadings and assess clustering stability. The 176 real candidate records come from the [open aceclofenac campaign](https://doi.org/10.1021/acs.molpharmaceut.5c00933). The task is exploratory rather than a claim about causal mechanisms or independent validation.

## 1. Represent the formulations (15 min)

Use only published drug/excipient fractions; the two phase-specific composition sums induce dependencies. Standardization changes the importance of rare ingredients. Do not include size, PDI, quality or theoretical loading in clustering; they are outcome or derived columns.
"""),SETUP,C("""
df = u.load_nano()
X = df[u.FEATURES].to_numpy(float)
scores,loadings,explained = u.pca(X,2)
print("Explained variance fractions:", np.round(explained,3))
loading_table = pd.DataFrame(loadings.T, index=u.FEATURES, columns=["PC1","PC2"])
print(loading_table.round(3).to_string())
"""),
M("""
## 2. Cluster on all scaled design inputs (15 min)

We use k-means in the full scaled feature space rather than only two plotted components. Cluster labels are arbitrary. Compare the counts for each cluster and review the mean composition by cluster. Then look at quality *after* clustering, not as an input.
"""),C("""
mean,sd = u.standardize_fit(X)
Z = (X-mean)/sd
labels,centres = u.kmeans(Z,k=3,seed=12)
view = df.assign(cluster=labels,PC1=scores[:,0],PC2=scores[:,1])
print(view.groupby("cluster").agg(n=("trial_index","size"),mean_PC1=("PC1","mean"),mean_PC2=("PC2","mean"),quality_fraction=("Formulation Quality","mean")).round(3).to_string())
print(view.groupby("cluster")[u.FEATURES].mean().round(3).to_string())
try:
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(6.4,4.0))
    for j in sorted(set(labels)):
        pick=labels==j
        ax.scatter(scores[pick,0],scores[pick,1],s=25,alpha=.8,label=f"Cluster {j}",marker=["o","s","^"][j])
    ax.set(xlabel=f"PC1 ({explained[0]:.1%})",ylabel=f"PC2 ({explained[1]:.1%})",title="Published nanoformulation inputs: PCA")
    ax.legend(frameon=False);fig.tight_layout()
except ImportError:
    print("Use the tables if matplotlib is unavailable.")
"""),M("""
## 3. Is the grouping robust? (10 min)

Compare two seeds using a co-membership metric that is invariant to label renaming. This is descriptive, not a formal validation of optimal cluster count. The expected agreement depends on the number and size of groups.
"""),C("""
other,_ = u.kmeans(Z,k=3,seed=19)
upper = np.triu_indices(len(labels),1)
agree = ((labels[:,None]==labels[None,:]) == (other[:,None]==other[None,:]))[upper].mean()
print("Pairwise co-membership agreement:", round(float(agree),3))
"""),M("""
## Exercise (20 min)

1. Compare the largest absolute PC1 and PC2 loadings. Describe two plausible composition patterns and why they are not evidence of mechanism.
2. Repeat with k=2 and k=4, and with unscaled inputs. Explain any differences without assigning meaning to arbitrary cluster numbers.
3. Propose a prospective experimental check of one pattern; identify a confounder such as the adaptive iteration or composition constraint.

**Assessment (6 points):** justified representation (2), interpretation and stability (2), limitation and next measurement (2). Use the printed loadings and cluster tables if you cannot run the notebook. Optional: use scikit-learn PCA and KMeans to confirm qualitative behavior; signs/labels may differ.
""")]),
dict(id="03",slug="prediction-and-validation",title="Predict size and screen quality without leakage",course="Foundations",time="75 min",week="Weeks 5–8",kind="Published experimental data",summary="Compare baselines, model selection, and within-campaign chronological holdout.",cells=[
M("""
# Predict size and screen quality without leakage

**Learning objectives:** use a regression and a classification task, fit preprocessing on training data only, and distinguish row-wise splits from a prospective-like within-campaign split.

The real source dataset is one aceclofenac campaign. Regression is conditional on a passed formulation-quality screen. A separate classification model addresses the screen itself. Real prediction for a new drug would require independent drug-level data. The small examples use transparent ridge and nearest-neighbor algorithms in NumPy, with an optional scikit-learn decision tree. They are not production models.

## 1. Define splits before looking at test outcomes (15 min)

Reserve iterations 0–7 for training, 8 for tuning, and 9–10 for final testing. The sequence is adaptive; a chronological holdout is a stricter reflection of later iterations than shuffling rows, but not independent external validation. Restrict features to pre-characterization fractions.
"""),SETUP,C("""
df = u.load_nano()
X = df[u.FEATURES].to_numpy(float)
accepted = df["Formulation Quality"].eq(1).to_numpy()
train = df.iteration.le(7).to_numpy()
val = df.iteration.eq(8).to_numpy()
test = df.iteration.ge(9).to_numpy()
y = df.Size.to_numpy(float)
print("All counts:", train.sum(),val.sum(),test.sum())
print("Quality-passed regression counts:", (train&accepted).sum(),(val&accepted).sum(),(test&accepted).sum())
assert not (train&test).any() and not (val&test).any()
"""),M("""
## 2. Regression (20 min)

Select ridge regularization and number of neighbors using only iteration 8. Use the median of the training size as a simple baseline. After selection, refit to training and validation accepted rows, then calculate test mean absolute error in nm. Do not select the model again based on that test result.
"""),C("""
tr,va,te = train&accepted,val&accepted,test&accepted
alphas = [0.1,1,10,100]
ks = [3,5,9]
alpha = min(alphas,key=lambda a:u.mae(y[va],u.ridge_predict(X[tr],y[tr],X[va],a)))
k = min(ks,key=lambda j:u.mae(y[va],u.knn_predict(X[tr],y[tr],X[va],j)))
fit = tr|va
preds = {"median baseline": np.full(te.sum(), np.median(y[fit])),
         f"ridge (alpha={alpha})":u.ridge_predict(X[fit],y[fit],X[te],alpha),
         f"kNN (k={k})":u.knn_predict(X[fit],y[fit],X[te],k)}
try:
    from sklearn.tree import DecisionTreeRegressor
    depths = [2,3,4]
    depth = min(depths,key=lambda d:u.mae(y[va],DecisionTreeRegressor(max_depth=d,random_state=12).fit(X[tr],y[tr]).predict(X[va])))
    tree = DecisionTreeRegressor(max_depth=depth,random_state=12).fit(X[fit],y[fit])
    preds[f"tree (depth={depth})"] = tree.predict(X[te])
except ImportError:
    print("Optional scikit-learn tree unavailable; the NumPy comparisons still run.")
errors=pd.DataFrame([{"model":m,"test_MAE_nm":u.mae(y[te],p)} for m,p in preds.items()])
print(errors.round(2).to_string(index=False))
try:
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(6.4,3.5))
    ax.barh(errors.model,errors.test_MAE_nm,color="#28766c")
    ax.set(xlabel="Mean absolute error (nm; lower is better)",title="Published data: later-iteration holdout")
    ax.invert_yaxis();fig.tight_layout()
except ImportError:
    pass
"""),
M("""
## 3. Classification (15 min)

Use all candidates to predict the reported screen label. Compare a majority baseline with kNN (k fixed at 5 before testing). A positive prediction is a reported quality-screen pass, not proof of therapeutic efficacy.
"""),C("""
fit = train|val
q = accepted.astype(int)
base = np.full(test.sum(), int(q[fit].mean()>=0.5))
prob = u.knn_predict(X[fit],q[fit],X[test],5)
metrics = pd.DataFrame([{"model":"majority",**u.classification_metrics(q[test],base)},
                        {"model":"kNN, fixed k=5",**u.classification_metrics(q[test],prob>=.5)}])
print(metrics.round(3).to_string(index=False))
"""),M("""
## 4. Row-wise comparison (10 min)

The random split uses the same counts of accepted training, validation and test candidates. Tune ridge independently on the row-wise validation subset before evaluating its test subset. This is descriptive: it mixes campaign stages and cannot establish external drug-level generalization. Do not tune using either test result.
"""),C("""
idx = np.flatnonzero(accepted)
rng = np.random.default_rng(41)
random_order = rng.permutation(idx)
row_test = random_order[:te.sum()]
row_val = random_order[te.sum():te.sum()+va.sum()]
row_train = random_order[te.sum()+va.sum():]
row_alpha = min(alphas,key=lambda a:u.mae(y[row_val],u.ridge_predict(X[row_train],y[row_train],X[row_val],a)))
row_fit = np.concatenate([row_train,row_val])
row_pred = u.ridge_predict(X[row_fit],y[row_fit],X[row_test],row_alpha)
print("Row-wise MAE (nm):", round(u.mae(y[row_test],row_pred),2))
print("Chronological MAE (nm):", round(u.mae(y[te],preds[f"ridge (alpha={alpha})"]),2))
print("Different data distributions and overlap can change both errors.")
"""),M("""
## Exercise (15 min)

1. Explain why the failure code and dependent theoretical loading would be invalid regression features; distinguish screening classification and conditional size prediction.
2. Justify a metric and baseline. Explain why a single small test set is not enough to establish superiority.
3. Design a PLGA study-level holdout with distinct grouped tuning and testing. Which grouping or features prevent repeated observations from leaking? Use the optional extension once the public file is available.

**Assessment (6 points):** appropriate question and baseline (2), leakage-safe validation (2), interpretation and scope (2). If needed, submit an analysis of the printed output with pseudocode. Optional extension: implement the same train/validation/test plan with scikit-learn pipelines.
""")]),
dict(id="04",slug="active-learning-and-bo",title="Active learning and Bayesian optimization",course="Advanced SDL",time="75 min",week="Foundation 10–11; Advanced 4–6",kind="Synthetic experimental pool",summary="Compare uncertainty sampling and expected improvement against random selection under equal budgets.",cells=[
M("""
# Active learning and Bayesian optimization

**Learning objectives:** separate prediction-focused learning from objective-driven search, interpret surrogate uncertainty, and compare acquisition rules with a matched budget. Both methods use a sequential select–measure–update loop; their typical goals differ, and they are not rigidly mutually exclusive.

## 1. Build a virtual design space (15 min)

This is a finite **synthetic** three-component simplex. The response is an arbitrary cost, not measured solubility or a recommended formulation. Every feasible vector is nonnegative and sums to one. The test set is disjoint from all acquisitions.
"""),SETUP,C("""
pool = u.formulation_pool(.1)
print("Candidate count:",len(pool))
print("First five fraction vectors:")
print(pool[:5])
assert (pool>=0).all() and np.allclose(pool.sum(axis=1),1)
"""),M("""
## 2. Surrogate and acquisition (20 min)

A Gaussian process (GP) with a fixed RBF kernel approximates the synthetic response. Its standard deviation gives a model-based uncertainty measure, not a guarantee of calibrated experimental uncertainty. For prediction-focused active learning, select the candidate with maximum posterior SD. For minimization BO use expected improvement over the best observed cost. Random selection is the baseline. The function exposes only selected labels to the GP.

For each strategy: 8 common initial points, 12 sequential points, and 15 untouched test points. Use the same seed for the initial partition and budget. Examine errors as well as best observed cost rather than defining one universally best algorithm.
"""),C("""
records=[]
for seed in [1,2,3]:
    histories={}
    for strategy in ["random","uncertainty","EI"]:
        log, indices, test_indices = u.sequential_trial(strategy,seed)
        histories[strategy]=indices[:8]
        records.append(log)
    assert histories["random"]==histories["uncertainty"]==histories["EI"]
hist = pd.concat(records,ignore_index=True)
print(hist[hist.n.isin([8,12,16,20])].groupby(["strategy","n"])[["test_mae","best"]].mean().round(4).to_string())
"""),M("""
## 3. Compare outcomes (15 min)

Test MAE measures prediction over the held-out pool. Best observed cost measures the optimization outcome. Smaller is better for both. Report each seed, not only the best run; different strategies can win on different seeds.
"""),C("""
print(hist[hist.n.eq(20)].pivot(index="seed",columns="strategy",values="test_mae").round(4).to_string())
print(hist[hist.n.eq(20)].pivot(index="seed",columns="strategy",values="best").round(4).to_string())
try:
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(8,3.5))
    for st,color,style in [("random","#687681","--"),("uncertainty","#12645f","-"),("EI","#a66221","-.")]:
        trace=hist[hist.strategy==st].groupby("n")[["test_mae","best"]].mean()
        axes[0].plot(trace.index,trace.test_mae,label=st,color=color,linestyle=style)
        axes[1].plot(trace.index,trace.best,label=st,color=color,linestyle=style)
    axes[0].set(xlabel="Simulated evaluations",ylabel="Held-out MAE",title="Prediction-focused learning")
    axes[1].set(xlabel="Simulated evaluations",ylabel="Best synthetic cost",title="Objective-driven search")
    axes[0].legend(frameon=False);fig.tight_layout()
except ImportError:
    pass
"""),M("""
## Exercise (25 min)

1. Describe the two acquisition rules in words. Explain why maximum uncertainty may sample a region with no useful formulation performance.
2. Plot test MAE and best cost against number of evaluations (or use the printed table). Report the mean and variation across seeds; do not assume a win.
3. Modify one common parameter (initial set size or budget), then compare all strategies under exactly the same new constraint. Discuss a realistic experiment in which measurement cost differs by candidate.

**Assessment (6 points):** fair design (2), correct metrics (2), pharmaceutical reasoning and limitations (2). All values are simulated. No robot or paid cloud service needed. Reference: Hickman et al., [Atlas: a brain for self-driving laboratories](https://doi.org/10.1039/D4DD00115J), section on sequential BO.
""")]),
dict(id="05",slug="multiobjective",title="Multi-objective formulation optimization",course="Advanced SDL",time="75 min",week="Week 8",kind="Published case + synthetic optimization",summary="Distinguish four formulation objectives, interpret a Pareto front and compare approximate hypervolume.",cells=[
M("""
# Multi-objective formulation optimization

**Learning objectives:** define objective direction and feasibility, explain Pareto dominance and quantify trade-offs using a fixed hypervolume reference point.

Read Figure 2 of the [published aceclofenac case](https://doi.org/10.26434/chemrxiv-2025-h69wz) (open preprint) and the [final article](https://doi.org/10.1021/acs.molpharmaceut.5c00933). Size and PDI are measured for screened candidates, theoretical loading is not direct concentration, and excipient count is a complexity measure. In this notebook the numerical optimization uses synthetic proxy costs, not the article's measurements.

## 1. Define four costs (15 min)

We minimize dimensionless size, PDI, inverse-loading and complexity proxies. The formulas in lab_utils.py are chosen for illustration. Lower inverse loading means higher hypothetical loading. All candidates satisfy the toy simplex; these are not recipes.
"""),SETUP,C("""
pool = u.formulation_pool(.1)
costs = u.synthetic_objectives(pool)
names=["size_proxy","PDI_proxy","inverse_loading_proxy","complexity_proxy"]
print(pd.DataFrame(costs[:6],columns=names).round(3).to_string(index=False))
mask=u.pareto_mask(costs)
print("Non-dominated candidates in complete synthetic pool (oracle for instruction only):",mask.sum())
"""),M("""
## 2. Benchmark sequential strategies (25 min)

Compare random sampling and an illustrative scalarized BO algorithm. At each iteration draw positive weights and use expected improvement over the scalarized observed costs; this is not a full expected hypervolume improvement implementation. Fixed dimensionless objective definitions, reference = [1.2,1.2,1.2,1.2], and 4096 common uniform Monte Carlo points estimate dominated hypervolume. A larger estimate is better *under this fixed definition*; it is approximate, not a universal score.
"""),C("""
reference = np.full(4,1.2)
samples=np.random.default_rng(712).uniform(0,reference,(4096,4))
logs=[]
for seed in [1,2,3]:
    for strategy in ["random","scalarized BO"]:
        h,x,c=u.multiobjective_trial(strategy,seed,samples,reference)
        logs.append(h)
        if seed==1 and strategy=="scalarized BO":
            example_x,example_costs=x,c
history=pd.concat(logs,ignore_index=True)
print(history[history.n.isin([8,12,16,20])].groupby(["strategy","n"])["HV_est"].agg(["mean","std"]).round(4).to_string())
"""),M("""
## 3. Select candidates for confirmation (15 min)

Print the sampled non-dominated set. A scientist may prefer lower complexity, higher loading or stricter size limits, but no simulated candidate is clinically validated. Identify two qualitatively different choices and plan real tests of size, direct concentration/loading and stability.
"""),C("""
mask=u.pareto_mask(example_costs)
front=pd.DataFrame(np.column_stack([example_x[mask],example_costs[mask]]),columns=["a","b","c"]+names)
print(front.round(3).to_string(index=False))
try:
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(8,3.8))
    for st,color,style in [("random","#687681","--"),("scalarized BO","#12645f","-")]:
        trace=history[history.strategy==st].groupby("n").HV_est.mean()
        axes[0].plot(trace.index,trace,label=st,color=color,linestyle=style)
    axes[0].set(xlabel="Simulated evaluations",ylabel="Estimated HV",title="Common-reference hypervolume")
    axes[0].legend(frameon=False)
    axes[1].scatter(example_costs[:,0],example_costs[:,2],c="#abb8b6",label="Sampled")
    axes[1].scatter(example_costs[mask,0],example_costs[mask,2],c="#12645f",marker="D",label="4D non-dominated")
    axes[1].set(xlabel="Size proxy (min)",ylabel="Inverse loading (min)",title="Two-objective projection")
    axes[1].legend(fontsize=8,frameon=False);fig.tight_layout()
except ImportError:
    pass
"""),M("""
## Exercise (20 min)

1. Explain dominance of one synthetic candidate and non-dominance of two others. Why does changing objective scaling or the reference point change hypervolume?
2. Repeat with 8192 common MC points and compare ranking/stability. Keep the reference, starts and budget fixed across strategies. Discuss seed-to-seed variation.
3. Choose two trade-off candidates and specify independent analytical confirmation, replicate controls and a stopping rule.

**Assessment (6 points):** objective directions and constraints (2), fair quantitative comparison (2), rationale and confirmation plan (2). Submit the printed front annotated if a notebook is unavailable.
""")]),
dict(id="06",slug="virtual-sdl",title="Virtual SDL, screening quality and responsible LLMs",course="Advanced SDL",time="75 min",week="Weeks 9–12",kind="Published case + synthetic workflow",summary="Audit screening errors, check experiment proposals, and design a safe human-reviewed loop.",cells=[
M("""
# Virtual SDL, screening quality and responsible LLMs

**Learning objectives:** connect design, execution, observation and data; distinguish screening proxies and reference measurements; validate LLM suggestions against constraints and evidence.

Read Bao et al., [automated surfactant critical micelle concentration determination](https://doi.org/10.1016/j.colsurfa.2025.139041). Map its two-round measurement workflow. Measuring CMC is not equivalent to optimizing drug solubility. Use this real published case for discussion; the following logs are invented for instruction and no robot is connected.

## 1. Measure the quality of an optical screen (20 min)

These **synthetic** labels simulate screening and independent reference-assay pass/fail decisions. No clinical threshold, instrument accuracy or solubilized drug concentration is claimed. Use the reference labels to find false positives and false negatives.
"""),SETUP,C("""
screen = pd.DataFrame({"candidate":list("ABCDEFGHIJ"),
                        "screen_pass":[1,1,0,1,0,1,0,1,0,0],
                        "reference_pass":[1,0,1,1,0,1,0,0,0,0],
                        "uncertainty":[.09,.20,.18,.07,.04,.05,.12,.24,.08,.06]})
print(screen.to_string(index=False))
print(u.classification_metrics(screen.reference_pass,screen.screen_pass))
"""),M("""
A false-positive screen pass could waste confirmatory resources or lead to an unsupported conclusion; a false negative can discard a useful candidate. Select three follow-up measurements while considering high uncertainty and coverage of both screen classes. Reference labels are exposed here only for demonstration; do not rely on unmeasured reference labels in a live choice.

## 2. Audit mock LLM experiment proposals (15 min)

The following proposed vectors are handcrafted *mock* LLM outputs, not results from an actual paid model. Check for shape, numerical feasibility, constraints and duplicates. A feasible suggestion is still not authority to execute a physical experiment.
"""),C("""
completed=[(0.2,0.3,0.5),(.4,.4,.2)]
proposals=[("P1",(.2,.3,.5)),("P2",(.7,.6,-.3)),
           ("P3",(.3,.3,.4)),("P4",(.1,.5)),("P5",("unknown",.5,.5))]
for name,vec in proposals:
    print(name, u.check_proposal(vec,completed))
"""),M("""
## 3. Simulate failure handling (15 min)

A virtual run log distinguishes a failed measurement from a poor measured result. A failed measurement has no numerical response, not an invented zero. The next step requires review. This small record is not an executable robot protocol.
"""),C("""
log=pd.DataFrame([
 {"trial_id":"T01","candidate":"A","status":"valid","screen_pass":1,"event":"record and review"},
 {"trial_id":"T02","candidate":"B","status":"failed measurement","screen_pass":None,"event":"hold and investigate"},
 {"trial_id":"T03","candidate":"C","status":"valid","screen_pass":0,"event":"retain poor outcome"},
 {"trial_id":"T04","candidate":"D","status":"pending human review","screen_pass":None,"event":"do not execute"},
])
assert log.loc[log.status.eq("failed measurement"),"screen_pass"].isna().all()
print(log.to_string(index=False))
"""),M("""
## Exercise (25 min)

1. Draw a decision–execution–observation–data loop, indicating required metadata, QC controls and a safe stop/restart. Locate the two-round CMC workflow on it.
2. Explain which three candidates to confirm within a budget, including at least one predicted screen failure. Define independent concentration/loading and stability tests appropriate to the pharmaceutical question. Do not treat optical screening as quantitative concentration.
3. Review each mock proposal, record accept/reject/hold and reasoning. Propose a human approval criterion and a log for AI assistance. If using an LLM, disclose it, use only public/synthetic information, and verify against this task's constraints and sources. The provided mock output is equally acceptable.

**Assessment (6 points):** evidence/quality controls (2), safe orchestration and failure recovery (2), AI audit and scientific justification (2). For the capstone, use modules 04–05 and this workflow, three seeds with 8 initial and 12 sequential candidates per strategy, fixed scaling/reference point, versioned logs, stopping criteria and independent validation. Optional lab demonstrations would require independent authorization; completion requires no device access.
""")]),
dict(id="07",slug="plga-extension",title="Optional PLGA study-level validation extension",course="Foundations",time="60–90 min",week="Weeks 2, 4–8; project",kind="Public data source; download not bundled",summary="A transfer exercise using the public cross-study PLGA data, once the file is available.",cells=[
M("""
# Optional PLGA study-level validation extension

**Learning objectives:** inspect real data, map columns, select pre-measurement features and design study-level validation.

Download version 2 of Bao et al. [PLGA microparticle data](https://doi.org/10.17632/zzvtdrcy76.2), file `mp_dataset_initial_formulation.xlsx` (CC BY 4.0), and place it in the repository data folder. The [article](https://doi.org/10.1038/s41597-025-04621-9), Table 3, explains that this table removes repeated release timepoints. The download was not accessible in the development environment; the notebook below does not assume unverified column names. The bundled nanoformulation notebook provides an executable alternative if the PLGA file is unavailable.
"""),SETUP,C("""
path=ROOT/"data"/"mp_dataset_initial_formulation.xlsx"
if path.exists():
    sheet=pd.read_excel(path)
    print("Rows/columns:",sheet.shape)
    print(pd.DataFrame({"column":sheet.columns,"missing":sheet.isna().sum().to_numpy()}).to_string(index=False))
else:
    sheet=None
    print("Optional dataset not installed. Use module 03 for the runnable alternative.")
"""),M("""
## Guided mapping (after download)

Inspect the data dictionary and source article. Identify particle size and its unit, source publication DOI, and at least two numeric predictors that are genuinely available before measurement. Verify units and exclusions; do not use release results, derived targets, or variables that are unknown at prediction time.
"""),C("""
# After inspecting the real file, fill in these exact column names.
GROUP = None
TARGET = None
PREDICTORS = []
if sheet is not None and GROUP and TARGET and PREDICTORS:
    assert GROUP not in PREDICTORS and TARGET not in PREDICTORS
    data=sheet[[GROUP,TARGET,*PREDICTORS]].copy()
    for c in [TARGET,*PREDICTORS]:
        data[c]=pd.to_numeric(data[c],errors="coerce")
    # Complete-case demonstration only; explain selection bias and report exclusions.
    clean=data.dropna()
    print("Retained:",len(clean),"of",len(data))
    # Split by study before fitting or transforming any input.
    groups=np.array(sorted(clean[GROUP].astype(str).unique()))
    assert len(groups)>=5, "Choose more studies or revise the plan."
    rng=np.random.default_rng(2026)
    groups=rng.permutation(groups)
    n_test=max(1,len(groups)//5); n_val=max(1,len(groups)//5)
    test_g,val_g=groups[:n_test],groups[n_test:n_test+n_val]
    ids=clean[GROUP].astype(str)
    test=ids.isin(test_g); val=ids.isin(val_g); train=~(test|val)
    X=clean[PREDICTORS].to_numpy(float); y=clean[TARGET].to_numpy(float)
    alpha=min([.1,1,10],key=lambda a:u.mae(y[val],u.ridge_predict(X[train],y[train],X[val],a)))
    fit=train|val
    print("Holdout study count:",n_test)
    print("Baseline MAE (verify unit):",u.mae(y[test],np.full(test.sum(),np.median(y[fit]))))
    print("Ridge MAE (verify unit):",u.mae(y[test],u.ridge_predict(X[fit],y[fit],X[test],alpha)))
else:
    print("Column mapping required before the actual-data branch can run.")
"""),M("""
## Exercise

Specify a scientific question, provide data provenance and exact mapped columns, report excluded records and group counts, justify the baseline and MAE (including unit), and explain whether complete-case selection could bias conclusions. Discuss which formulations or unseen studies require validation.

**Assessment:** question/data provenance (2), study-grouped validation (2), interpretation/limitations (2). This extension is planned and the real-data analysis has not been run. Do not present any output as results from a delivered course.
""")])
]
