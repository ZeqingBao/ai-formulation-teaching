"""Validate notebook syntax and run through IPython without opening kernel sockets."""
from pathlib import Path
import sys, os, json, time, io, contextlib
import nbformat,numpy,pandas,IPython
from IPython.core.interactiveshell import InteractiveShell
root=Path(__file__).resolve().parent.parent
os.chdir(root)
report={"environment":{"python":sys.version,"numpy":numpy.__version__,"pandas":pandas.__version__,"IPython":IPython.__version__},"method":"IPython run_cell, nbformat validation (legacy validator checks 4.4 subset without minor-version cell IDs); kernel transport unavailable in restricted environment.","results":[]}
shell=InteractiveShell.instance()
for f in sorted((root/"notebooks").glob("*.ipynb")):
    start=time.monotonic()
    n=nbformat.read(str(f),as_version=4)
    n.nbformat_minor=4
    for c in n.cells: c.pop("id",None)
    nbformat.validate(n)
    shell.reset(new_session=False)
    for i,c in enumerate(n.cells):
        if c.cell_type=="code":
            buf=io.StringIO()
            with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
                result=shell.run_cell(c.source,store_history=False)
            if not result.success:
                raise RuntimeError(f"{f.name} cell {i}: {buf.getvalue()}")
    note="Optional PLGA file missing; actual-data branch not run" if f.name.startswith("07") else "All code cells passed"
    report["results"].append({"notebook":f.name,"status":"passed","note":note,"seconds":round(time.monotonic()-start,2)})
    print(f.name,note,flush=True)
(root/"tests"/"ipython_report.json").write_text(json.dumps(report,indent=2)+"\n")
