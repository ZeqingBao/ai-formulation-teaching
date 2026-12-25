"""Create an allowlisted static Pages artifact, optionally building JupyterLite.

No applicant documents or independently downloaded files can enter the artifact.
The deployment marker is written only after the actual browser build is validated.
"""
from pathlib import Path
import argparse, json, re, shutil, subprocess, sys
ROOT=Path(__file__).resolve().parent.parent
def copy(source,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source,dest)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",default="_dist")
    parser.add_argument("--static-only",action="store_true")
    parser.add_argument("--repository",default="")
    parser.add_argument("--commit",default="")
    parser.add_argument("--public",action="store_true")
    args=parser.parse_args()
    dest=Path(args.output).resolve()
    if dest.exists() and any(dest.iterdir()):raise SystemExit("Choose a new or empty output directory; no existing files are overwritten.")
    dest.mkdir(parents=True,exist_ok=True)
    files=[ROOT/"index.html",ROOT/".nojekyll",ROOT/"course-pack.zip",ROOT/"README.md",ROOT/"START_HERE.md"]
    for folder,pattern in [("assets","*.css"),("assets","*.js"),("assets","*.png"),("modules","*.html"),("notebooks","*.ipynb"),("online/colab","*.ipynb")]:
        files+=sorted((ROOT/folder).glob(pattern))
    files += [ROOT/"data"/x for x in ["README.md","SDL5_Nano_LICENSE.txt","nano_aggregated.csv"]]
    # Separate EDA prototype: preserve the existing course site and allowlist public teaching assets only.
    files += [ROOT/"prototype"/name for name in ["index.html","advanced.html","style.css","eda-data.js","eda.js","app.js","eda_example.py"]]
    subprocess.run(["node",str(ROOT/"prototype"/"verify.js")],cwd=ROOT,check=True)
    for f in files:copy(f,dest/f.relative_to(ROOT))
    browser_ready=False
    if not args.static_only:
        subprocess.run(["jupyter","lite","build","--contents",str(ROOT/"online/lite"),"--output-dir",str(dest/"play")],cwd=ROOT,check=True)
        assert (dest/"play/lab/index.html").is_file()
        assert (dest/"play/api/contents/all.json").is_file()
        for f in (ROOT/"online/lite").glob("*.ipynb"):
            target=dest/"play/files"/f.name
            assert target.is_file(),target
            assert json.loads(target.read_text())["cells"]==json.loads(f.read_text())["cells"],target
        browser_ready=True
    deploy=bool(args.public and args.repository=="ZeqingBao/ai-formulation-teaching" and re.fullmatch(r"[a-f0-9]{40}",args.commit))
    if args.public and not deploy:raise SystemExit("Public marker requires the exact teaching repository and a full commit SHA.")
    if deploy:
        (dest/"deployment.json").write_text(json.dumps({"repository":args.repository,"commit":args.commit,"repository_public":True,"jupyterlite_built":browser_ready},indent=2)+"\n")
    print("Packaged site:",dest,"browser build:",browser_ready,"direct launch config:",deploy)
if __name__=="__main__":main()
