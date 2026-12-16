document.addEventListener("DOMContentLoaded", async () => {
  await requireAuthOrRedirect();

  const params = new URLSearchParams(window.location.search);
  const imageId = params.get("id");
  const autoAnalyze = params.get("analyze") === "1";
  const alertBox = document.getElementById("results-alert");
  const content = document.getElementById("results-content");
  const loading = document.getElementById("results-loading");

  if (!imageId) {
    showAlert(alertBox, "Missing image id. Open results from the dashboard or upload page.");
    loading.classList.add("d-none");
    return;
  }

  try {
    if (autoAnalyze) {
      loading.textContent = "Running analysis…";
      await api(`/api/images/${imageId}/analyze`, {
        method: "POST",
        body: "{}",
      });
      // Clean URL so refresh does not re-analyze unnecessarily
      window.history.replaceState({}, "", `/results.html?id=${imageId}`);
    }

    const data = await api(`/api/images/${imageId}/results`);
    renderResults(data);
    content.classList.remove("d-none");
  } catch (err) {
    if (err.status === 404 && !autoAnalyze) {
      // No results yet — offer analyze
      try {
        loading.textContent = "No saved results — analyzing now…";
        await api(`/api/images/${imageId}/analyze`, { method: "POST", body: "{}" });
        const data = await api(`/api/images/${imageId}/results`);
        renderResults(data);
        content.classList.remove("d-none");
      } catch (err2) {
        showAlert(alertBox, err2.message);
      }
    } else {
      showAlert(alertBox, err.message);
    }
  } finally {
    loading.classList.add("d-none");
  }
});

function renderResults(data) {
  const img = data.image;
  const cv = data.cv;
  const nlp = data.nlp;

  document.getElementById("result-filename").textContent = img.original_filename;
  document.getElementById("result-modality").textContent = img.modality;
  document.getElementById("result-image").src = img.preview_url;

  const availEl = document.getElementById("result-availability");
  const classBlock = document.getElementById("classification-block");
  const unavailBlock = document.getElementById("unavailable-block");

  if (cv.analysis_available) {
    availEl.textContent = "Available";
    availEl.className = "badge text-bg-success";
    classBlock.classList.remove("d-none");
    unavailBlock.classList.add("d-none");
    document.getElementById("result-classification").textContent = cv.classification || "—";
    const confPct = cv.confidence != null ? `${(cv.confidence * 100).toFixed(1)}%` : "—";
    document.getElementById("result-confidence").textContent = confPct;
    document.getElementById("result-model").textContent = cv.model_name || "—";
  } else {
    availEl.textContent = "Not available";
    availEl.className = "badge text-bg-secondary";
    classBlock.classList.add("d-none");
    unavailBlock.classList.remove("d-none");
    document.getElementById("unavailable-message").textContent =
      cv.message || "AI analysis is not available for this image type.";
  }

  document.getElementById("nlp-explanation").textContent = nlp.explanation || "";
  document.getElementById("nlp-condition").textContent = nlp.condition_information || "";
  document.getElementById("nlp-specialist").textContent = nlp.suggested_specialist || "—";
  document.getElementById("nlp-disclaimer").textContent =
    nlp.disclaimer ||
    "This system is not a substitute for professional medical evaluation.";

  const symptoms = nlp.common_symptoms || [];
  const symptomsEl = document.getElementById("nlp-symptoms");
  if (!symptoms.length) {
    symptomsEl.innerHTML = "<li class='text-muted'>None listed for this result.</li>";
  } else {
    symptomsEl.innerHTML = symptoms.map((s) => `<li>${escapeHtml(s)}</li>`).join("");
  }

  const sources = nlp.sources || [];
  const sourcesEl = document.getElementById("nlp-sources");
  if (!sources.length) {
    sourcesEl.innerHTML = "<li class='text-muted'>No sources listed.</li>";
  } else {
    sourcesEl.innerHTML = sources
      .map(
        (s) =>
          `<li><a href="${escapeAttr(s.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(
            s.title || s.url
          )}</a></li>`
      )
      .join("");
  }
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function escapeAttr(str) {
  return escapeHtml(str).replaceAll("'", "&#39;");
}
