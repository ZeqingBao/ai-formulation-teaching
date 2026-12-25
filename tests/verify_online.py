"""Exercise the online setup and lesson logic using public files in clean sessions.

GitHub Actions verifies actual versioned HTTPS resources first. Local tests use
the byte-identical checked-in resources to simulate the Colab and Pyodide transport
APIs. Browser package installation and real hosted kernels are not simulated.
"""
from pathlib import Path
import ast, asyncio, contextlib, hashlib, io, json, os, sys, tempfile, types
from unittest.mock import patch
from urllib.request import Request, urlopen
import numpy,pandas

root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/"scripts"))
from build_online import RESOURCE_URL, RESOURCES, hashes
live = os.environ.get("GITHUB_ACTIONS")=="true" or os.environ.get("COURSE_TEST_LIVE")=="1"
resources={}
for relative in RESOURCES:
    content=(root/relative).read_bytes()
    if live:
        with urlopen(Request(RESOURCE_URL+relative, headers={'Origin':'https://zeqingbao.github.io'}),timeout=30) as response:
            assert response.headers.get("Access-Control-Allow-Origin") in ("*", "https://zeqingbao.github.io"), relative
            content=response.read()
    assert hashlib.sha256(content).hexdigest()==hashes[relative],relative
    resources[RESOURCE_URL+relative]=content

class BrowserResponse:
    ok=True
    status=200
    def __init__(self,content):
        self.content=content
    async def bytes(self):
        return self.content

@contextlib.contextmanager
def mock_pyodide(pyodide,http):
    # Restore only two module entries: patch.dict(sys.modules) could remove newly
    # imported native scientific extensions, causing CPython teardown crashes.
    missing=object()
    prior={name:sys.modules.get(name,missing) for name in ("pyodide","pyodide.http")}
    sys.modules.update({"pyodide":pyodide,"pyodide.http":http})
    try:
        yield
    finally:
        for name,original in prior.items():
            if original is missing:
                sys.modules.pop(name,None)
            else:
                sys.modules[name]=original

def execute_online(source,namespace,filename):
    outcome=eval(compile(source,filename,"exec",flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT),namespace)
    if outcome is not None:
        asyncio.run(outcome)

report={"python":sys.version,"numpy":numpy.__version__,"pandas":pandas.__version__,"resource_transport":"actual public HTTPS verified" if live else "byte-identical local transport fixtures","runs":[]}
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
                count=0; skipped=0; requested=[]
                def fixture(url,timeout=30):
                    requested.append(url)
                    return io.BytesIO(resources[url])
                async def browser_fixture(url):
                    requested.append(url)
                    return BrowserResponse(resources[url])
                pyodide=types.ModuleType("pyodide")
                http=types.ModuleType("pyodide.http")
                http.pyfetch=browser_fixture
                pyodide.http=http
                with patch("urllib.request.urlopen",fixture), mock_pyodide(pyodide,http):
                    for i,c in enumerate(n["cells"]):
                        if c["cell_type"]!="code":continue
                        source="".join(c["source"])
                        assert "payload =" not in source and max(map(len,source.splitlines()),default=0)<3000
                        if mode=="lite" and c["id"].endswith("online-packages"):
                            compile(source,path.name,"exec",flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
                            skipped+=1;continue
                        with contextlib.redirect_stdout(io.StringIO()):
                            execute_online(source,namespace,f"{path.name}:{i}")
                        count+=1
                    assert requested==[RESOURCE_URL+r for r in RESOURCES],requested
                    # Re-running setup uses verified cached files, not a second download.
                    setup=next("".join(c["source"]) for c in n["cells"] if c["id"].endswith("online-resources"))
                    with contextlib.redirect_stdout(io.StringIO()):
                        execute_online(setup,namespace,path.name)
                    assert len(requested)==len(RESOURCES)
                    # Refuse a corrupted existing resource rather than silently using it.
                    corrupt=namespace["ROOT"]/"data/nano_aggregated.csv"
                    corrupt.write_bytes(b"corrupted test file")
                    try:
                        execute_online(setup,namespace,path.name)
                    except ValueError as exc:
                        assert "Integrity check failed" in str(exc)
                    else:
                        raise AssertionError("Corrupted resource accepted")
                    corrupt.write_bytes(resources[RESOURCE_URL+"data/nano_aggregated.csv"])
                assert isinstance(namespace.get("ROOT"),Path) and Path(work).resolve() in namespace["ROOT"].resolve().parents
                for relative in RESOURCES:
                    assert hashlib.sha256((namespace["ROOT"]/relative).read_bytes()).hexdigest()==hashes[relative]
                assert namespace["u"].load_nano().shape==(176,31)
                report["runs"].append({"edition":mode,"notebook":path.name,"executed_code_cells":count,"browser_package_cell_syntax_only":skipped,"resource_hash_and_cache_check":"passed","PLGA_actual_branch":"not run (optional file absent)" if path.name.startswith("07") else "n/a","status":"passed"})
                print(mode,path.name,count,"executed",flush=True)
            finally:
                if "matplotlib.pyplot" in sys.modules:sys.modules["matplotlib.pyplot"].close("all")
                sys.modules.pop("lab_utils",None);sys.path[:]=oldpath;os.chdir(saved_cwd)
report["scope"]="Versioned resource retrieval and SHA-256 checks, clean-session lesson execution, cache reuse and corruption rejection. Actual hosted Colab and JupyterLite kernel execution not tested by these Python transport fixtures."
(root/"tests/online_report.json").write_text(json.dumps(report,indent=2)+"\n")
