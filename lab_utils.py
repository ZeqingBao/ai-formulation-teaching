"""Small, transparent teaching algorithms. No lab hardware, API calls, or clinical decisions."""
from pathlib import Path
from math import erf, sqrt, pi
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
FEATURES = ["Drug", "SL_1", "SL_2", "SL_3", "LL_1", "LL_2", "LL_3",
            "P_1", "P_2", "P_3", "S_1", "S_2", "S_3", "Water"]
ORGANIC = FEATURES[:10]
AQUEOUS = FEATURES[10:]

def load_nano():
    df = pd.read_csv(ROOT / "data/nano_aggregated.csv")
    assert df.trial_index.is_unique
    assert df[FEATURES].notna().all().all()
    return df

def standardize_fit(x):
    x = np.asarray(x, dtype=float)
    mean = x.mean(axis=0)
    sd = x.std(axis=0)
    return mean, np.where(sd > 1e-12, sd, 1.0)

def pca(x, n=2):
    """Standardize then calculate principal components via SVD."""
    mean, sd = standardize_fit(x)
    z = (x - mean) / sd
    _, s, vt = np.linalg.svd(z, full_matrices=False)
    return z @ vt[:n].T, vt[:n], (s[:n]**2 / (s**2).sum())

def kmeans(x, k=3, seed=12, max_iter=100):
    """Lloyd iterations with seeded initialization and empty-cluster handling."""
    x = np.asarray(x, dtype=float)
    rng = np.random.default_rng(seed)
    centers = x[rng.choice(len(x), k, replace=False)].copy()
    for _ in range(max_iter):
        labels = ((x[:, None] - centers[None, :])**2).sum(axis=2).argmin(axis=1)
        updated = np.array([x[labels == j].mean(axis=0) if np.any(labels == j)
                            else centers[j] for j in range(k)])
        if np.allclose(updated, centers):
            centers = updated
            break
        centers = updated
    labels = ((x[:, None] - centers[None, :])**2).sum(axis=2).argmin(axis=1)
    return labels, centers

def ridge_predict(x_train, y_train, x_test, alpha=1.0):
    mean, sd = standardize_fit(x_train)
    train = (x_train - mean) / sd
    test = (x_test - mean) / sd
    ym = np.mean(y_train)
    beta = np.linalg.solve(train.T @ train + alpha*np.eye(train.shape[1]), train.T @ (y_train - ym))
    return ym + test @ beta

def knn_predict(x_train, y_train, x_test, k=5):
    mean, sd = standardize_fit(x_train)
    train = (x_train - mean) / sd
    test = (x_test - mean) / sd
    dist = ((test[:, None] - train[None, :])**2).sum(axis=2)
    neighbors = np.argsort(dist, axis=1, kind="stable")[:, :k]
    return np.mean(np.asarray(y_train)[neighbors], axis=1)

def mae(y, pred):
    return float(np.mean(np.abs(np.asarray(y) - pred)))

def classification_metrics(y, pred):
    y, pred = np.asarray(y, bool), np.asarray(pred, bool)
    tp, tn = int(np.sum(y & pred)), int(np.sum(~y & ~pred))
    fp, fn = int(np.sum(~y & pred)), int(np.sum(y & ~pred))
    return dict(TP=tp,TN=tn,FP=fp,FN=fn,precision=tp/(tp+fp) if tp+fp else float("nan"),
                recall=tp/(tp+fn) if tp+fn else float("nan"), accuracy=(tp+tn)/len(y))

def formulation_pool(step=0.1):
    """Hypothetical fractions a,b,c on a simplex. Not a preparation protocol."""
    n = round(1/step)
    assert np.isclose(n*step,1.0)
    return np.array([(i/n,j/n,(n-i-j)/n) for i in range(n+1) for j in range(n-i+1)])

def virtual_response(x):
    """Synthetic, noiseless response in arbitrary units; lower is better."""
    a,b,c = np.asarray(x).T
    return 0.12 + 2.1*(a-.35)**2 + 1.4*(b-.45)**2 + .18*np.sin(7*b)**2 + .08*c

def gp_posterior(x_train, y_train, x_eval, length=0.32, noise=1e-5):
    """RBF GP with fixed, illustrative hyperparameters; returns latent mean and SD."""
    x_train, x_eval = np.asarray(x_train), np.asarray(x_eval)
    y_train = np.asarray(y_train)
    center = y_train.mean()
    scale = max(float(y_train.std()),0.05)
    def kernel(a,b):
        return np.exp(-np.sum((a[:, None] - b[None, :])**2,axis=2)/(2*length**2))
    K = kernel(x_train,x_train)+noise*np.eye(len(x_train))
    Ks = kernel(x_train,x_eval)
    L = np.linalg.cholesky(K)
    alpha = np.linalg.solve(L.T,np.linalg.solve(L,(y_train-center)/scale))
    v = np.linalg.solve(L,Ks)
    return center+scale*(Ks.T@alpha), scale*np.sqrt(np.maximum(1-(v*v).sum(axis=0),0))

def expected_improvement(mu, sd, incumbent):
    """Expected reduction in a minimization objective."""
    gap = incumbent - mu
    z = gap/np.maximum(sd,1e-15)
    cdf = .5*(1+np.array([erf(float(v)/sqrt(2)) for v in z]))
    pdf = np.exp(-z*z/2)/sqrt(2*pi)
    return np.where(sd > 1e-12, np.maximum(gap*cdf+sd*pdf,0), np.maximum(gap,0))

def sequential_trial(strategy, seed, n_start=8, n_steps=12):
    """Identical initial design and disjoint test pool per seed; only selected labels revealed."""
    x = formulation_pool(.1)
    y = virtual_response(x)
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(x))
    test = order[:15]
    chosen = list(order[15:15+n_start])
    available = list(order[15+n_start:])
    history=[]
    for step in range(n_steps+1):
        mu, sd = gp_posterior(x[chosen], y[chosen], x[test])
        history.append({"strategy":strategy,"seed":seed,"n":len(chosen),
                        "test_mae":mae(y[test],mu),"best":float(np.min(y[chosen]))})
        if step==n_steps: break
        mu_pool, sd_pool = gp_posterior(x[chosen], y[chosen], x[available])
        if strategy=="random": j=int(rng.integers(len(available)))
        elif strategy=="uncertainty": j=int(np.argmax(sd_pool))
        elif strategy=="EI": j=int(np.argmax(expected_improvement(mu_pool,sd_pool,min(y[chosen]))))
        else: raise ValueError(strategy)
        chosen.append(available.pop(j))
    assert len(set(chosen))==len(chosen) and not set(chosen)&set(test)
    return pd.DataFrame(history), chosen, test

def synthetic_objectives(x):
    """Four dimensionless costs to MINIMIZE: size proxy, PDI proxy, inverse loading proxy, complexity proxy.
    All values and formulas are teaching simulations, not empirical estimates."""
    a,b,c = np.asarray(x).T
    size = .2 + .65*(a-.38)**2 + .4*(b-.3)**2 + .12*c
    pdi = .12 + .65*(b-.48)**2 + .12*a
    inverse_loading = 1 - (.15 + .7*a) * (1-.35*c)
    complexity = (np.asarray(x)>1e-9).sum(axis=1)/3
    return np.column_stack([size,pdi,inverse_loading,complexity])

def pareto_mask(costs):
    """True for points not strictly dominated; all columns minimized."""
    c=np.asarray(costs,float)
    assert c.ndim==2 and np.isfinite(c).all()
    return np.array([not np.any(np.all(c<=p,axis=1)&np.any(c<p,axis=1)) for p in c])

def hv_estimate(costs, samples, reference):
    """Monte Carlo approximation of dominated hypervolume in [0, reference].
    Use the same precomputed samples for every strategy and iteration."""
    costs=np.asarray(costs)
    reference=np.asarray(reference)
    assert (costs>=0).all() and (samples>=0).all() and (samples<=reference).all()
    front=costs[pareto_mask(costs)]
    dominated=np.any(np.all(front[:,None,:]<=samples[None,:,:],axis=2),axis=0)
    return float(np.prod(reference)*dominated.mean())

def multiobjective_trial(strategy, seed, samples, reference, n_start=8, n_steps=12):
    """Scalarized BO (random positive weights + EI) vs random; evaluate a Pareto front with common HV points."""
    x=formulation_pool(.1)
    y=synthetic_objectives(x)
    rng=np.random.default_rng(seed)
    order=rng.permutation(len(x))
    chosen=list(order[:n_start]); available=list(order[n_start:])
    rows=[]
    for step in range(n_steps+1):
        costs=y[chosen]
        rows.append({"strategy":strategy,"seed":seed,"n":len(chosen),
                     "HV_est":hv_estimate(costs,samples,reference),
                     "n_nondominated":int(pareto_mask(costs).sum())})
        if step==n_steps: break
        if strategy=="random": j=int(rng.integers(len(available)))
        elif strategy=="scalarized BO":
            weights=rng.dirichlet(np.ones(y.shape[1]))
            # Fixed objectives are already dimensionless; this weighted sum is an illustrative scalarization.
            scalar=costs@weights
            mu,sd=gp_posterior(x[chosen],scalar,x[available])
            j=int(np.argmax(expected_improvement(mu,sd,min(scalar))))
        else: raise ValueError(strategy)
        chosen.append(available.pop(j))
    assert len(chosen)==len(set(chosen))
    return pd.DataFrame(rows),x[chosen],y[chosen]

def check_proposal(proposal, completed):
    """Check an illustrative proposal only. No commands or instrument calls."""
    try: v=np.asarray(proposal,float)
    except (TypeError,ValueError): return "reject: nonnumeric"
    if v.shape!=(3,) or not np.isfinite(v).all() or (v<0).any() or not np.isclose(v.sum(),1,atol=1e-6):
        return "reject: composition constraint"
    if any(np.allclose(v,p,atol=1e-6) for p in completed):
        return "hold: duplicate; replicate requires justification"
    return "hold: feasible candidate; human review required"
