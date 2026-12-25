"""Dependency-light integrity, algorithm and static-site checks."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import sys,hashlib,json,base64,zipfile
import numpy as np
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root))
import lab_utils as u
def check():
    raw=(root/"data/nano_aggregated.csv").read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    assert blob=="f4fc610339c24310706da45d72d65c82153a08e7"
    df=u.load_nano()
    assert df.shape==(176,31)
    failed=df["Formulation Quality"].eq(0)
    assert int(failed.sum())==43 and df.loc[failed,"Size"].eq(1000).all() and df.loc[failed,"PDI"].eq(1).all()
    assert np.allclose(df["Theoretical loading"],df["Drug"]*df["Formulation Quality"])
    assert np.allclose(df[u.ORGANIC].sum(axis=1),1,atol=.003)
    assert np.allclose(df[u.AQUEOUS].sum(axis=1),1,atol=.003)
    # Known numerical examples.
    assert u.mae([1,3],[2,2])==1
    assert u.classification_metrics([1,0,1,0],[1,1,0,0])==dict(TP=1,TN=1,FP=1,FN=1,precision=.5,recall=.5,accuracy=.5)
    assert np.array_equal(u.pareto_mask([[.2,.2],[.3,.3],[.1,.4]]),[True,False,True])
    reference=np.ones(2)
    # The 4 equally weighted quadrant center points exactly give HV=.25 for [.5,.5].
    samples=np.array([[.25,.25],[.25,.75],[.75,.25],[.75,.75]])
    assert u.hv_estimate(np.array([[.5,.5]]),samples,reference)==.25
    e=u.expected_improvement(np.array([0.,2.]),np.array([0.,0.]),1.)
    assert np.allclose(e,[1,0])
    x=u.formulation_pool(.1)
    assert x.shape==(66,3) and np.allclose(x.sum(1),1) and (x>=0).all()
    for seed in [1,2,3]:
        run=[u.sequential_trial(s,seed) for s in ["random","uncertainty","EI"]]
        assert run[0][1][:8]==run[1][1][:8]==run[2][1][:8]
        assert np.array_equal(run[0][2],run[1][2]) and np.array_equal(run[0][2],run[2][2])
        for h,c,t in run:
            assert len(c)==20 and len(set(c))==20 and not set(c)&set(t)
            assert (np.diff(h.best)<=1e-12).all()
    ref=np.full(4,1.2); q=np.random.default_rng(712).uniform(0,ref,(4096,4))
    for seed in [1,2,3]:
        r=[u.multiobjective_trial(s,seed,q,ref) for s in ["random","scalarized BO"]]
        assert np.allclose(r[0][1][:8],r[1][1][:8])
        for h,x,c in r:
            assert len(x)==20 and (np.diff(h.HV_est)>=-1e-12).all()
    assert u.check_proposal([.2,.3,.5],[(.2,.3,.5)]).startswith("hold: duplicate")
    assert u.check_proposal([.2,.3,.4],[]).startswith("reject")
    assert "human review" in u.check_proposal([.2,.3,.5],[])
    # All local links, downloads, images and fragment targets exist.
    class HTML(HTMLParser):
        def __init__(self): super().__init__(); self.links=[];self.ids=set()
        def handle_starttag(self,tag,attrs):
            a=dict(attrs)
            if "id" in a:self.ids.add(a["id"])
            for key in ("href","src"):
                if key in a:self.links.append(a[key])
    pages=[root/"index.html",*sorted((root/"modules").glob("*.html"))]
    assert len(pages)==8
    parsed={}
    for f in pages:
        parser=HTML();parser.feed(f.read_text());parsed[f.resolve()]=parser
    for f,parser in parsed.items():
        for link in parser.links:
            z=urlsplit(link)
            if z.scheme or z.netloc:continue
            dest=(f.parent/unquote(z.path)).resolve() if z.path else f
            assert dest.exists(),(f.name,link)
            if z.fragment and dest in parsed:assert z.fragment in parsed[dest].ids,(dest,z.fragment)
    notebooks=list((root/"notebooks").glob("*.ipynb"))
    assert len(notebooks)==7
    code_cells=0;chart_count=0
    for f in notebooks:
        n=json.loads(f.read_text());assert n["nbformat"]==4
        for c in n["cells"]:
            if c["cell_type"]=="code":
                code_cells+=1; assert isinstance(c["execution_count"],int)
                for o in c.get("outputs",[]):
                    assert o["output_type"]!="error"
                    if "image/png" in o.get("data",{}):
                        assert base64.b64decode(o["data"]["image/png"]).startswith(b"\x89PNG")
                        chart_count+=1
    assert chart_count==4
    with zipfile.ZipFile(root/"course-pack.zip") as z:
        assert z.testzip() is None
        assert len([n for n in z.namelist() if n.endswith(".ipynb")])==7
        assert all(not any(s in n.lower() for s in [".docx",".git/","api_key",".venv","__pycache__"]) for n in z.namelist())
    report={"state":"passed","published_data_rows":len(df),"notebooks":len(notebooks),"executed_code_cells":code_cells,"generated_charts":chart_count,"html_pages":len(pages),"checks":"Source blob SHA, failure encodings, objective formulas, split/budget/monotonic invariants, proposal constraints, local links, notebook JSON/PNG outputs, ZIP integrity."}
    (root/"tests"/"integrity_report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__":check()
