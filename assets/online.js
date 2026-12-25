/* Progressive enhancement: never advertise a deployed endpoint from a local preview. */
(() => {
  const root = new URL(document.currentScript.dataset.courseRoot, location.href);
  if (!["https:", "http:"].includes(location.protocol)) return;
  const show = (el, url) => {
    el.href = url;
    el.hidden = false;
  };
  async function configure() {
    try {
      const response = await fetch(new URL("deployment.json", root), { cache: "no-cache" });
      if (!response.ok) return;
      const config = await response.json();
      // Only enable direct launch for the explicitly configured teaching repo.
      if (config.repository !== "ZeqingBao/ai-formulation-teaching" ||
          !/^[a-f0-9]{40}$/.test(config.commit)) return;
      const browserReady = config.jupyterlite_built === true;
      const colabReady = config.repository_public === true;
      if (browserReady) {
        document.querySelectorAll(".lite-home").forEach(a => show(a,new URL("play/lab/index.html",root).href));
        document.querySelectorAll("[data-lite-status]").forEach(p => {
          p.textContent = "Browser lab files are deployed. Choose the Python (Pyodide) kernel and run the setup cells. Runtime behavior may vary by browser.";
        });
      }
      document.querySelectorAll(".online-actions[data-notebook]").forEach(block => {
        const notebook=block.dataset.notebook;
        if (!/^0[1-7]_[a-z-]+\.ipynb$/.test(notebook)) return;
        if(colabReady) {
          const colab = block.querySelector(".colab-launch");
          colab.href = "https://colab.research.google.com/github/"+config.repository+"/blob/"+config.commit+"/online/colab/"+encodeURIComponent(notebook);
          colab.textContent = "Run directly in Colab ↗";
          const download = block.querySelector(".colab-download");
          if (download) { download.textContent = "Download independent notebook copy ↓"; }
        }
        if(browserReady) {
          const url = new URL("play/lab/index.html",root);
          url.searchParams.set("path",notebook);
          show(block.querySelector(".lite-launch"),url.href);
        }
        if(colabReady || browserReady) {
          block.querySelector(".online-status").textContent = "Run the online setup cells, then the remaining lesson. Colab: save a copy in your own Drive or download your work. Browser lab: edits remain in your browser storage. The instructor’s published notebook is unchanged.";
        }
      });
    } catch (_) {
      // Offline/local previews use the explicitly labelled manual upload route.
    }
  }
  configure();
})();
