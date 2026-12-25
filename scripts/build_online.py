"""Derive compact Colab and JupyterLite notebooks from the verified local notebooks."""
from pathlib import Path
import hashlib, json, subprocess, textwrap

ROOT = Path(__file__).resolve().parent.parent
# Immutable public snapshot of the four teaching resources. Update this reference
# only after deliberately publishing changed resources; never fetch floating main.
RESOURCE_COMMIT = "cb611bf24e69860ad34bd2e6736cbb71ad4b23bb"
RESOURCE_URL = "https://raw.githubusercontent.com/ZeqingBao/ai-formulation-teaching/" + RESOURCE_COMMIT + "/"
RESOURCES = ["lab_utils.py", "data/nano_aggregated.csv", "data/README.md", "data/SDL5_Nano_LICENSE.txt"]
hashes = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in RESOURCES}
version = hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()[:12]

def bootstrap(mode):
    prefix = """# @title Load the public dataset and teaching code
from pathlib import Path
import hashlib, sys
"""
    if mode == "colab":
        prefix += """from urllib.request import urlopen

def read_resource(url):
    with urlopen(url, timeout=30) as response:
        return response.read()
"""
    else:
        prefix += """from pyodide.http import pyfetch

async def read_resource(url):
    response = await pyfetch(url)
    if not response.ok:
        raise RuntimeError(f"Could not load {url}: HTTP {response.status}")
    return await response.bytes()
"""
    prefix += f'\nBASE_URL = "{RESOURCE_URL}"\nROOT = Path.cwd() / "ai_formulation_assets_{version}"\n'
    prefix += "EXPECTED_SHA256 = {\n" + "".join(f'    "{name}": "{digest}",\n' for name,digest in hashes.items()) + "}\n"
    prefix += textwrap.dedent("""
    for relative, expected in EXPECTED_SHA256.items():
        target = ROOT / relative
        if target.exists():
            content = target.read_bytes()
        else:
            content = FETCH(BASE_URL + relative)
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError(f"Integrity check failed for {relative}. Check the file or restart the session.")
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)

    sys.path.insert(0, str(ROOT))
    import numpy as np
    import pandas as pd
    import lab_utils as u
    print("Ready. Public dataset and helper code loaded and verified.")
    """).replace("FETCH(", "read_resource(" if mode=="colab" else "await read_resource(")
    return prefix


def cell(kind,source,id):
    c={"cell_type":kind,"id":id,"metadata":{},"source":source.splitlines(keepends=True)}
    if kind=="code":
        c.update(execution_count=None,outputs=[])
        if id.endswith("-online-resources"): c["metadata"]={"jupyter":{"source_hidden":True}}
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
    # Fail if local resources differ from the pinned snapshot. The Git history
    # contains the immutable source; a future asset update needs a new snapshot.
    # Shallow CI checkout: verify the same bytes over HTTPS in verify_online.py.
    snapshot_available = subprocess.run(["git", "cat-file", "-e", RESOURCE_COMMIT], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    for resource in RESOURCES if snapshot_available else []:
        pinned = subprocess.check_output(["git", "show", f"{RESOURCE_COMMIT}:{resource}"], cwd=ROOT)
        assert hashlib.sha256(pinned).hexdigest() == hashes[resource], resource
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
                            "In Colab use your own notebook copy, not a shared submission. The setup loads versioned public files directly from GitHub and verifies them. No manual file transfer or Drive mount is needed for core activities."
                            if mode=="colab" else
                            "## Browser setup\n\nChoose the Python (Pyodide) kernel if asked. Run the next two cells once. First-time package and public data loading can take a few minutes and needs internet. Work is stored in this browser; download your notebook before closing or clearing site storage. No paid or personal account required for the browser route."
                        )
                        cells.extend([cell("markdown",instructions,f"{number}-online-note"),
                                      cell("code",package_cell(mode,number),f"{number}-online-packages"),
                                      cell("code",bootstrap(mode),f"{number}-online-resources")])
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
    print("Generated compact online editions:",len(list((ROOT/"online/colab").glob("*.ipynb"))),len(list((ROOT/"online/lite").glob("*.ipynb"))))
    print("Pinned resource version:",version)
if __name__=="__main__":create_variants()
