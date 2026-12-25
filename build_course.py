"""Generate notebooks, execute code cells, and render a dependency-light static teaching site."""
import json, html, re, io, contextlib, sys, platform, time, base64
from pathlib import Path
from lessons import MODULES

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"notebooks"
OUT.mkdir(exist_ok=True)
PAGES=ROOT/"modules"
PAGES.mkdir(exist_ok=True)
ESC=html.escape

def inline(s):
    s=ESC(s)
    s=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<a href="\2">\1</a>',s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    return s

def markup(text):
    lines=text.splitlines(); out=[]; group=[]; mode=None
    def flush():
        nonlocal group,mode
        if not group:return
        if mode=="list": out.append("<ol>"+''.join("<li>"+inline(x)+"</li>" for x in group)+"</ol>")
        else: out.append("<p>"+inline(" ".join(group))+"</p>")
        group=[];mode=None
    for line in lines:
        if not line.strip():flush();continue
        if line.startswith('#'):
            flush(); n=min(len(line)-len(line.lstrip('#'))+1,4);out.append(f"<h{n}>{inline(line.lstrip('# '))}</h{n}>");continue
        m=re.match(r'^\d+\. (.*)',line)
        if m:
            if mode!="list":flush()
            mode="list";group.append(m.group(1))
        else:
            if mode=="list":flush()
            mode="p";group.append(line)
    flush();return ''.join(out)

def shell(title,body,depth="",description="Proposed resources for pharmaceutical AI and formulation science."):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{ESC(description)}"><title>{ESC(title)} | AI &amp; Formulation</title><link rel="stylesheet" href="{depth}assets/style.css"><script src="{depth}assets/online.js" data-course-root="{depth or "./"}" defer></script></head><body><a class="skip" href="#main">Skip to content</a><header class="top"><div class="top-inner"><a class="brand" href="{depth}index.html"><span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span><span>AI &amp; Formulation<small>Teaching resources</small></span></a><nav aria-label="Main navigation"><a href="{depth}index.html#foundations">Foundations</a><a href="{depth}index.html#advanced">Advanced SDL</a><a href="{depth}index.html#start">Start here</a><a href="{depth}index.html#sources">Data &amp; sources</a></nav></div></header><main id="main">{body}</main><footer><div><strong>AI &amp; Formulation</strong><p>Proposed teaching materials by Zeqing Bao, PhD. Not an officially approved University of Toronto course.</p></div><a href="{depth}index.html">Course overview ↑</a></footer></body></html>'''

def run_module(module):
    ns={"__name__":"__main__"}; nb_cells=[]; rendered=[]; count=0
    for i,(kind,source) in enumerate(module["cells"]):
        cell={"cell_type":kind,"metadata":{},"source":source.splitlines(keepends=True),"id":f"{module['id']}-{i:02}"}
        if kind=="code":
            count+=1; stdout=io.StringIO()
            with contextlib.redirect_stdout(stdout):
                exec(compile(source,f"{module['slug']} cell {count}","exec"),ns)
            output=stdout.getvalue()
            cell.update(execution_count=count,outputs=[{"output_type":"stream","name":"stdout","text":output.splitlines(keepends=True)}] if output else [])
            rendered.append(f'<details class="code-cell"><summary>Python input · Cell {count}</summary><pre><code>{ESC(source)}</code></pre></details>')
            if output:
                rendered.append(f'<div class="output"><p class="output-label">Executed output</p><pre tabindex="0">{ESC(output)}</pre></div>')
            if "matplotlib.pyplot" in sys.modules:
                plt=sys.modules["matplotlib.pyplot"]
                for j,figid in enumerate(plt.get_fignums()):
                    fig=plt.figure(figid)
                    chart=f"{module['id']}_cell{count}_{j}.png"
                    buf=io.BytesIO();fig.savefig(buf,format="png",dpi=140,bbox_inches="tight")
                    img=buf.getvalue();(ROOT/"assets"/chart).write_bytes(img)
                    cell["outputs"].append({"output_type":"display_data","metadata":{},"data":{"image/png":base64.b64encode(img).decode(),"text/plain":["Chart from executed cell; numerical values are in preceding tables."]}})
                    rendered.append(f'<figure class="chart"><img src="../assets/{chart}" alt="{ESC(module["title"])} chart; numerical outputs are available in the preceding table."><figcaption>Executed chart · {ESC(module["kind"])}</figcaption></figure>')
                    plt.close(fig)

        else:
            rendered.append(markup(source))
        nb_cells.append(cell)
    nb={"cells":nb_cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python","version":platform.python_version()}},"nbformat":4,"nbformat_minor":5}
    filename=f"{module['id']}_{module['slug']}.ipynb"
    (OUT/filename).write_text(json.dumps(nb,ensure_ascii=False,indent=1)+"\n")
    prev=MODULES[MODULES.index(module)-1] if MODULES.index(module)>0 else None
    nxt=MODULES[MODULES.index(module)+1] if MODULES.index(module)<len(MODULES)-1 else None
    links=(f'<a href="{prev["id"]}_{prev["slug"]}.html">← {ESC(prev["title"])}</a>' if prev else '<a href="../index.html">← Course overview</a>')+(f'<a href="{nxt["id"]}_{nxt["slug"]}.html">Next: {ESC(nxt["title"])} →</a>' if nxt else '<a href="../index.html#start">Back to resources →</a>')
    body=f'''<section class="lesson-hero"><div class="wrap"><a class="crumb" href="../index.html">Course overview</a><p class="kicker">{ESC(module["course"])} · {ESC(module["week"])}</p><h1>{ESC(module["title"])}</h1><p class="lead">{ESC(module["summary"])}</p><div class="lesson-meta"><span>{ESC(module["time"])}</span><span>{ESC(module["kind"])}</span></div><div class="online-actions" data-notebook="{filename}"><a class="button secondary colab-launch" href="https://colab.research.google.com/" target="_blank" rel="noopener noreferrer">2. Upload in Colab ↗</a><a class="button primary colab-download" href="../online/colab/{filename}" download>1. Download Colab-ready notebook ↓</a><a class="button secondary lite-launch" hidden>Run in browser (no account) →</a><p class="note online-status" aria-live="polite">Local preview: download the self-contained notebook first, then upload it in Colab and select Run all. Direct launch and browser lab become available after deployment. Save your own copy in Drive or download it; do not modify the instructor’s source.</p><a class="plain-download" href="../notebooks/{filename}" download>Local Jupyter notebook</a> · <a class="plain-download" href="../index.html#start">Compare ways to participate</a></div></div></section><article class="reading">{''.join(rendered[1:] if rendered and module['cells'][0][0]=='markdown' else rendered)}</article>'''
    # Retain opening markdown learning objectives, minus redundant heading.
    first=module["cells"][0][1].split("\n",1)[1].strip()
    body=body.replace('<article class="reading">','<article class="reading">'+markup(first),1)
    body+=f'<nav class="lesson-nav" aria-label="Lesson navigation">{links}</nav>'
    (PAGES/f"{module['id']}_{module['slug']}.html").write_text(shell(module["title"],body,"../",module["summary"]))
    return filename,count

def card(m):
    return f'''<a class="module-card" href="modules/{m['id']}_{m['slug']}.html"><div class="module-top"><span>{ESC(m['week'])}</span><span>{ESC(m['time'])}</span></div><h3>{ESC(m['title'])}</h3><p>{ESC(m['summary'])}</p><div class="module-bottom"><span class="data-type">{ESC(m['kind'])}</span><span class="arrow" aria-hidden="true">↗</span></div></a>'''

def build_index():
    f=[m for m in MODULES if m["course"]=="Foundations" and m["id"]!="07"]
    a=[m for m in MODULES if m["course"]=="Advanced SDL"]
    ext=MODULES[-1]
    body=f'''<section class="hero"><div class="wrap hero-grid"><div><p class="kicker">Zeqing Bao · Proposed course resources</p><h1>AI and autonomous<br class="wide"> formulation development</h1><p class="lead">Learn to formulate a pharmaceutical question, choose the right machine learning method, and turn evidence into the next experimental decision.</p><div class="actions"><a class="button primary" href="#foundations">Explore the modules <span aria-hidden="true">↓</span></a><a class="button secondary" href="#start">Start without installation</a></div><p class="note">Six core practice modules, one public-data extension. All are proposed teaching materials, not previously delivered courses.</p></div><aside class="hero-panel"><p class="panel-title">The learning progression</p><div class="step"><span class="dot"></span><div><strong>Question &amp; evidence</strong><small>Solubility, formulation design, public data</small></div></div><div class="step"><span class="dot"></span><div><strong>Prediction &amp; uncertainty</strong><small>Supervised and unsupervised learning</small></div></div><div class="step"><span class="dot"></span><div><strong>Sequential decisions</strong><small>Active learning, BO, Pareto trade-offs</small></div></div><div class="step last"><span class="dot"></span><div><strong>Human-reviewed SDL</strong><small>Measurement, feedback, responsible LLM use</small></div></div><div class="panel-stats"><div><strong>176</strong><span>published aggregate records</span></div><div><strong>0</strong><span>paid AI accounts required</span></div></div></aside></div></section>
<section class="course-section wrap" id="foundations"><div class="section-head"><div><p class="kicker">Course 1 · Foundation</p><h2>AI and Data-Driven Problem Solving in Pharmaceutical Sciences</h2><p>For senior undergraduate or introductory graduate learners. Start with evidence and interpretation before model selection.</p></div><span class="section-tag">No prior Python required</span></div><div class="cards">{''.join(card(m) for m in f)}</div><div class="extension"><a href="modules/{ext['id']}_{ext['slug']}.html"><strong>Optional extension: PLGA microparticle validation →</strong></a><p>Study-level holdout using the published cross-study PLGA file. Download and inspect the actual data first.</p></div></section>
<section class="course-section band" id="advanced"><div class="wrap"><div class="section-head"><div><p class="kicker">Course 2 · Advanced</p><h2>Autonomous Formulation Development and Self-Driving Laboratories</h2><p>For graduate students and prepared senior undergraduates. Progress from uncertainty-based selection to multi-objective decisions and safe experimental workflows.</p></div><span class="section-tag">Foundation or equivalent</span></div><div class="cards">{''.join(card(m) for m in a)}</div><p class="capstone"><strong>Integrative campaign.</strong> Compare sequential strategies under matched budgets across three seeds. Submit a reproducible decision log, Pareto trade-offs, stopping criteria, measurement validation, and human-approval plan. All campaign responses are synthetic; no hardware or private data are required.</p></div></section>
<section class="wrap course-section" id="start"><div class="section-head"><div><p class="kicker">Getting started</p><h2>Learn without installing Python locally</h2><p>Each module has a browser-readable lesson, a self-contained online notebook, exercises and assessment criteria. Choose the route that works for you.</p></div></div>
<div class="setup-grid online-grid"><div class="setup-card"><h3>Google Colab</h3><p><strong>Recommended for a full Python environment.</strong> A free Google account is normally needed to execute and save work. Download the Colab-ready notebook on a lesson page and upload it in Colab, or use the direct launch link when the site is published. Select Run all.</p><p>The public data and helper code are embedded. Initialization checks missing packages automatically in Colab. No paid plan, Drive mounting or local installation is required for the core activities.</p><a class="button secondary" href="https://colab.research.google.com/" target="_blank" rel="noopener noreferrer">Open Colab upload page ↗</a></div>
<div class="setup-card"><h3>Browser lab (JupyterLite)</h3><p><strong>No account.</strong> The planned browser lab uses Python (Pyodide) on your device, not a hosted server. Initial package loading requires internet and may take a few minutes. Browser memory and package compatibility can vary.</p><p data-lite-status aria-live="polite">This local preview does not include the built browser lab. It becomes available when the JupyterLite site is built and deployed.</p><a class="button secondary lite-home" hidden>Open browser lab →</a><p>Edits are made to your local browser copy, not the published instructor notebook. Use a separate browser profile on shared computers and download your work before clearing storage. If a package or browser is unavailable, use Colab or the static results.</p></div>
<div class="setup-card"><h3>Read, interpret and explain</h3><p>Every lesson includes executed outputs and the same exercises. If you cannot use a cloud account or run Python, use those results to submit a reasoned analysis or pseudocode. Assessment rewards evidence and scientific judgment rather than coding fluency.</p><a href="#foundations">Explore readable modules →</a></div>
<div class="setup-card"><h3>Optional local Jupyter</h3><p>For learners who prefer a local setup, download the full notebook and data pack and follow START_HERE.md. No local setup is compulsory.</p><a class="button secondary" href="course-pack.zip" download>Download local course pack ↓</a><p>Use only public or synthetic information in any online environment. Disclose AI assistance, verify outputs and retain human approval for consequential experimental decisions.</p></div></div></section>
<section class="wrap sources" id="sources"><h2>Data and published cases</h2><p>Published records are kept separate from synthetic exercises. Source files retain their provenance and license.</p><div class="source-grid"><a href="https://doi.org/10.1021/acs.molpharmaceut.5c00933"><strong>Nanomedicine optimization</strong><span>Molecular Pharmaceutics, 2025 · real aggregate CSV</span></a><a href="https://doi.org/10.1038/s41597-025-04621-9"><strong>PLGA microparticle dataset</strong><span>Scientific Data, 2025 · optional download</span></a><a href="https://doi.org/10.1186/s13321-024-00911-3"><strong>Binary-solvent drug solubility</strong><span>Journal of Cheminformatics, 2024 · reading case</span></a><a href="https://doi.org/10.1016/j.colsurfa.2025.139041"><strong>Automated surfactant CMC</strong><span>Colloids and Surfaces A, 2026 · workflow case</span></a><a href="https://doi.org/10.1039/D4DD00115J"><strong>Atlas: a brain for SDLs</strong><span>Digital Discovery, 2025 · decision algorithms</span></a><a href="data/README.md"><strong>Data provenance and limitations</strong><span>Exact source, checks, license and simulation labels</span></a></div></section>'''
    (ROOT/"index.html").write_text(shell("Course overview",body))

if __name__=="__main__":
    import os
    os.chdir(ROOT)
    start=time.monotonic()
    results=[]
    for m in MODULES:
        f,count=run_module(m)
        results.append({"notebook":f,"code_cells":count,"status":"Python cell execution passed" if m["id"]!="07" else "Python cells passed; actual PLGA data branch not executed"})
        print(f"{f}: {count} code cells passed",flush=True)
    build_index()
    import numpy,pandas
    report={"python":platform.python_version(),"numpy":numpy.__version__,"pandas":pandas.__version__,"execution_method":"Sequential Python execution of notebook cells; Jupyter kernel verification recorded separately if performed","results":results,"elapsed_seconds":round(time.monotonic()-start,2)}
    (ROOT/"tests"/"execution_report.json").write_text(json.dumps(report,indent=2)+"\n")
