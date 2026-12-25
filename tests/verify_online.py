"""Execute the self-contained online editions without any external downloads.

Colab-specific pip operations are conditional on Colab. Pyodide package loading
requires the real browser runtime, so its single async initialization cell is
syntax-checked but not executed here. The embedded bootstrap and all lesson cells
are run in isolated temporary folders with no access to the repository data.
"""
from pathlib import Path
import ast, contextlib, hashlib, io, json, os, sys, tempfile
import numpy,pandas
root=Path(__file__).resolve().parent.parent
report={"python":sys.version,"numpy":numpy.__version__,"pandas":pandas.__version__,"runs":[]}
expected=hashlib.sha256((root/"data/nano_aggregated.csv").read_bytes()).hexdigest()
for mode in ("colab","lite"):
    notebooks=sorted((root/"online"/mode).glob("*.ipynb"))
    assert len(notebooks)==7
    for path in notebooks:
        n=json.loads(path.read_text()); assert n["nbformat"]==4
        saved_cwd=Path.cwd();oldpath=list(sys.path)
        with tempfile.TemporaryDirectory(prefix="course-online-") as work:
            try:
                os.chdir(work)
                sys.modules.pop("lab_utils",None)
                namespace={"__name__":"__main__"}
                count=0; skipped=0
                for i,c in enumerate(n["cells"]):
                    if c["cell_type"]!="code":continue
                    source="".join(c["source"])
                    if mode=="lite" and c["id"].endswith("online-packages"):
                        compile(source,path.name,"exec",flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
                        skipped+=1;continue
                    with contextlib.redirect_stdout(io.StringIO()):
                        exec(compile(source,f"{path.name}:{i}","exec"),namespace)
                    count+=1
                assert isinstance(namespace.get("ROOT"),Path) and Path(work).resolve() in namespace["ROOT"].resolve().parents
                embedded=namespace["ROOT"]/"data/nano_aggregated.csv"
                assert hashlib.sha256(embedded.read_bytes()).hexdigest()==expected
                assert namespace["u"].load_nano().shape==(176,31)
                report["runs"].append({"edition":mode,"notebook":path.name,"executed_code_cells":count,"browser_package_cell_syntax_only":skipped,"PLGA_actual_branch":"not run (optional file absent)" if path.name.startswith("07") else "n/a","status":"passed"})
                print(mode,path.name,count,"executed",flush=True)
            finally:
                if "matplotlib.pyplot" in sys.modules:sys.modules["matplotlib.pyplot"].close("all")
                sys.modules.pop("lab_utils",None);sys.path[:]=oldpath;os.chdir(saved_cwd)
report["scope"]="Portable payload and lesson logic executed locally; actual Colab and JupyterLite package install/browser execution not tested here."
(root/"tests/online_report.json").write_text(json.dumps(report,indent=2)+"\n")
