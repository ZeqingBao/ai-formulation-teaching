"""Derive self-contained Colab and JupyterLite versions from the verified local notebooks."""
from pathlib import Path
import base64, hashlib, json, textwrap, zlib

ROOT = Path(__file__).resolve().parent.parent
PAYLOADS = ["lab_utils.py", "data/nano_aggregated.csv", "data/README.md", "data/SDL5_Nano_LICENSE.txt"]
payload = {name: base64.b64encode(zlib.compress((ROOT/name).read_bytes(),9)).decode("ascii") for name in PAYLOADS}
hashes = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in PAYLOADS}
version = hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()[:12]
BOOTSTRAP = """# @title Prepare the included public dataset and teaching code (run once)
# The embedded compressed files come from this teaching repository. Nothing is uploaded.
from pathlib import Path
import base64, zlib, hashlib, sys
ROOT = Path.cwd() / "ai_formulation_assets_%s"
ROOT.mkdir(exist_ok=True)
""" % version
BOOTSTRAP += "payload = "+repr(payload)+"\nexpected_hashes = "+repr(hashes)+"\n"
BOOTSTRAP += textwrap.dedent("""
for relative, encoded in payload.items():
    content = zlib.decompress(base64.b64decode(encoded))
    assert hashlib.sha256(content).hexdigest() == expected_hashes[relative]
    target = ROOT / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert hashlib.sha256(target.read_bytes()).hexdigest() == expected_hashes[relative], (
            f"Existing teaching file differs: {target}. Rename that folder and run again.")
    else:
        target.write_bytes(content)
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import lab_utils as u
print("Ready: included public data and teaching code. No upload or paid service required.")
""").strip()+"\n"

def cell(kind,source,id):
    c={"cell_type":kind,"id":id,"metadata":{},"source":source.splitlines(keepends=True)}
    if kind=="code":
        c.update(execution_count=None,outputs=[])
        if id.endswith("-online-payload"): c["metadata"]={"jupyter":{"source_hidden":True}}
    return c

def package_cell(mode,number):
    optional=[]
    if number in {"02","03","04","05"}:optional.append("matplotlib")
    if number=="03":optional.append("scikit-learn")
    if number=="07":optional.append("openpyxl")
    if mode=="colab":
        packages={"numpy":"numpy","pandas":"pandas"}
        packages.update({ "sklearn" if p=="scikit-learn" else p:p for p in optional})
        return textwrap.dedent("""# @title Check the Colab environment (automatically install missing packages only)
import importlib.util, subprocess, sys
try:
    import google.colab
    IN_COLAB = True
except ImportError:
    IN_COLAB = False
requirements = %s
missing = [package for module, package in requirements.items() if importlib.util.find_spec(module) is None]
if missing and IN_COLAB:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", *missing])
elif missing:
    print("Outside Colab; optional packages may be absent:", missing)
print("Environment check complete.")
""" % repr(packages))
    # Pyodide packages are loaded explicitly with piplite. Optional features fail gracefully.
    return textwrap.dedent("""# Run once in JupyterLite (Python / Pyodide).
# Scientific packages load into the browser session; no software installation on your device.
import piplite
await piplite.install(["numpy", "pandas"])
optional = %s
for package in optional:
    try:
        await piplite.install(package)
    except Exception as exc:
        print("Optional package unavailable:", package, str(exc)[:160])
print("Browser packages ready.")
""" % repr(optional))

def create_variants():
    for f in sorted((ROOT/"notebooks").glob("*.ipynb")):
        n0=json.loads(f.read_text())
        assert len([c for c in n0["cells"] if c["cell_type"]=="code" and 'import lab_utils as u' in "".join(c["source"])])==1
        number=f.name[:2]
        for mode in ["colab","lite"]:
            n=json.loads(json.dumps(n0))
            cells=[]
            for c in n["cells"]:
                if c["cell_type"]=="code":
                    source="".join(c["source"])
                    if "import lab_utils as u" in source:
                        instructions=(
                            "## Online setup\n\nRun the next two cells once, then **Runtime → Run all**. "
                            "In Colab use your own notebook copy, not a shared submission. The public dataset and code are embedded; do not mount Drive or upload confidential data."
                            if mode=="colab" else
                            "## Browser setup\n\nChoose the Python (Pyodide) kernel if asked. Run the next two cells once. First-time package loading can take a few minutes and needs internet. Work is stored in this browser; download your notebook before closing or clearing site storage. No paid or personal account required for the browser route."
                        )
                        cells.extend([cell("markdown",instructions,f"{number}-online-note"),
                                      cell("code",package_cell(mode,number),f"{number}-online-packages"),
                                      cell("code",BOOTSTRAP,f"{number}-online-payload")])
                        continue
                    if number=="07" and 'path=ROOT/"data"/"mp_dataset_initial_formulation.xlsx"' in source:
                        source=source.replace('path=ROOT/"data"/"mp_dataset_initial_formulation.xlsx"',
                            'path=Path.cwd()/"mp_dataset_initial_formulation.xlsx"\n# Upload the CC BY public file into the current notebook folder if using this optional extension.')
                        c["source"]=source.splitlines(keepends=True)
                    c["execution_count"]=None;c["outputs"]=[]
                if number=="07" and c["cell_type"]=="markdown":
                    source="".join(c["source"]).replace("place it in the repository data folder","upload it to the current notebook working folder")
                    c["source"]=source.splitlines(keepends=True)
                cells.append(c)
            n["cells"]=cells
            n["metadata"]={"kernelspec":{"display_name":"Python 3" if mode=="colab" else "Python (Pyodide)","language":"python","name":"python3" if mode=="colab" else "python"},
                           "language_info":{"name":"python"}}
            if mode=="colab":n["metadata"]["colab"]={"provenance":[]}
            dest=ROOT/"online"/mode/f.name
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text(json.dumps(n,ensure_ascii=False,indent=1)+"\n")
    print("Generated self-contained online editions:",len(list((ROOT/"online/colab").glob("*.ipynb"))),len(list((ROOT/"online/lite").glob("*.ipynb"))))
    print("Embedded resource version:",version)
if __name__=="__main__":create_variants()
