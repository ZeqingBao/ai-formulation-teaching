"""Execute every notebook with a Jupyter kernel; no modification of source notebooks."""
import json, os, sys, time
from pathlib import Path
import nbformat
from nbclient import NotebookClient
import numpy,pandas
root=Path(__file__).resolve().parent.parent
report={"environment":{"python":sys.version,"numpy":numpy.__version__,"pandas":pandas.__version__},"results":[]}
for f in sorted((root/"notebooks").glob("*.ipynb")):
    start=time.monotonic()
    n=nbformat.read(str(f),as_version=4)
    # Older nbformat supports the notebook structure but not 4.5 IDs; strip for this legacy test only.
    n.nbformat_minor=4
    for c in n.cells:
        c.pop("id",None)
        if c.cell_type=="code":c.outputs=[];c.execution_count=None
    client=NotebookClient(n,timeout=120,kernel_name="python3",resources={"metadata":{"path":str(root)}})
    n=client.execute()
    outputs=[o for c in n.cells if c.cell_type=="code" for o in c.outputs]
    assert not any(o.output_type=="error" for o in outputs)
    text="".join(o.get("text","") for o in outputs if o.output_type=="stream")
    note="Real-data branch not executed; optional PLGA file unavailable" if f.name.startswith("07") else "All code cells executed"
    report["results"].append({"notebook":f.name,"status":"passed","note":note,"seconds":round(time.monotonic()-start,2)})
    print(f.name,note,flush=True)
    (root/"tests"/"jupyter_kernel_report.json").write_text(json.dumps(report,indent=2)+"\n")
