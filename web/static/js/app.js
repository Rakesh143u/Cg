/* app.js — tabs, drag/drop, preview, toasts */
document.addEventListener("DOMContentLoaded", () => {
  console.debug("app.js loaded");

  /* ---------- Tabs ------------- */
  const tabLinks = document.querySelectorAll(".site-nav .tab-link");
  const ctaBtns = document.querySelectorAll(".cta-btn[data-target]");
  const panels = document.querySelectorAll(".tab-panel");

  function showTab(name, push = false) {
    panels.forEach(p => {
      if (p.dataset.panel === name) {
        p.hidden = false;
        p.style.opacity = "1";
      } else {
        p.hidden = true;
        p.style.opacity = "0";
      }
    });
    tabLinks.forEach(a => a.classList.toggle("active", a.dataset.target === name));
    ctaBtns.forEach(b => b.classList.toggle("active", b.dataset.target === name));
    if (push) history.replaceState(null, "", `#${name}`);
  }

  // init from hash or default
  let initial = (location.hash || "#embed").replace("#", "");
  if (!["embed", "extract", "info"].includes(initial)) initial = "embed";
  showTab(initial);

  // header tab links
  tabLinks.forEach(a => {
    a.addEventListener("click", (e) => {
      e.preventDefault();
      showTab(a.dataset.target, true);
      if (a.dataset.target === "extract") setTimeout(()=> document.getElementById("image2")?.focus(), 150);
    });
  });

  // hero CTA buttons (ensure they work)
  ctaBtns.forEach(b => {
    b.addEventListener("click", (e) => {
      e.preventDefault();
      const t = b.dataset.target;
      showTab(t, true);
      if (t === "extract") setTimeout(()=> document.getElementById("image2")?.focus(), 150);
    });
  });

  // respond to hash navigation
  window.addEventListener("hashchange", () => {
    const h = (location.hash || "#embed").replace("#", "");
    showTab(h);
  });

  /* ---------- Toast helper ------------- */
  function showToast(text, timeout = 3000) {
    const root = document.getElementById("toast-root");
    if (!root) return;
    const t = document.createElement("div");
    t.className = "toast";
    t.textContent = text;
    root.appendChild(t);
    requestAnimationFrame(() => t.classList.add("visible"));
    setTimeout(() => { t.classList.remove("visible"); setTimeout(()=>t.remove(),300); }, timeout);
  }

  /* ---------- Preview + drag/drop ------------- */
  function bindPreview(inputId, previewId, metaId, dropzoneId) {
    const inp = document.getElementById(inputId);
    const preview = document.getElementById(previewId);
    const meta = document.getElementById(metaId);
    const dropzone = document.getElementById(dropzoneId);

    if (!inp) return;
    inp.addEventListener("change", (e) => {
      const f = e.target.files[0];
      if (!f) return;
      if (meta) meta.textContent = `${f.name} • ${Math.round(f.size/1024)} KB`;
      const reader = new FileReader();
      reader.onload = (ev) => {
        if (preview) { preview.src = ev.target.result; preview.style.display = "block"; }
      };
      reader.readAsDataURL(f);
    });

    if (!dropzone) return;
    ["dragenter","dragover"].forEach(ev => dropzone.addEventListener(ev, (e)=>{ e.preventDefault(); dropzone.classList.add("drag"); }));
    ["dragleave","drop"].forEach(ev => dropzone.addEventListener(ev, (e)=>{ e.preventDefault(); dropzone.classList.remove("drag"); }));
    dropzone.addEventListener("drop", (e) => {
      const f = e.dataTransfer.files[0];
      if (!f) { showToast("No file dropped"); return; }
      inp.files = e.dataTransfer.files;
      inp.dispatchEvent(new Event("change"));
      showToast("File ready for upload");
    });
  }

  bindPreview("image", "preview", "file-meta", "dropzone-embed");
  bindPreview("image2", null, null, "dropzone-extract");

  /* ---------- Reset behavior ------------- */
  const resetBtn = document.getElementById("reset-embed");
  if (resetBtn) resetBtn.addEventListener("click", () => {
    const preview = document.getElementById("preview");
    const meta = document.getElementById("file-meta");
    if (preview) { preview.src = ""; preview.style.display = "none"; }
    if (meta) meta.textContent = "";
    showToast("Form reset");
  });

  /* ---------- Show any flash messages (server-rendered) ------------- */
  const flashRoot = document.getElementById("flash-data");
  if (flashRoot && flashRoot.dataset && flashRoot.dataset.msg) {
    showToast(flashRoot.dataset.msg, 4000);
  }
});