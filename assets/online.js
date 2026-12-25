/* Direct launch links work without JavaScript; pin Colab to the deployed commit when available. */
(() => {
  const root = new URL(document.currentScript.dataset.courseRoot, location.href);
  if (!["https:", "http:"].includes(location.protocol)) return;
  async function configure() {
    try {
      const response = await fetch(new URL("deployment.json", root), { cache: "no-cache" });
      if (!response.ok) return;
      const config = await response.json();
      if (config.repository !== "ZeqingBao/ai-formulation-teaching" ||
          !/^[a-f0-9]{40}$/.test(config.commit) || config.repository_public !== true) return;
      document.querySelectorAll(".online-actions[data-notebook]").forEach(block => {
        const notebook=block.dataset.notebook;
        if (!/^0[1-7]_[a-z-]+\.ipynb$/.test(notebook)) return;
        block.querySelector(".colab-launch").href =
          "https://colab.research.google.com/github/"+config.repository+"/blob/"+config.commit+"/online/colab/"+encodeURIComponent(notebook);
      });
    } catch (_) {
      // The static public launch links remain usable.
    }
  }
  configure();
})();
