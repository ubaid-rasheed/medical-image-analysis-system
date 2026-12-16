document.addEventListener("DOMContentLoaded", async () => {
  const welcome = document.getElementById("welcome-name");
  const listEl = document.getElementById("recent-images");
  const emptyEl = document.getElementById("empty-images");
  const alertBox = document.getElementById("dash-alert");

  try {
    const profile = await requireAuthOrRedirect();
    if (welcome) welcome.textContent = profile.full_name || profile.email;
  } catch (err) {
    if (alertBox) showAlert(alertBox, err.message);
    return;
  }

  try {
    const data = await api("/api/images");
    const images = data.images || [];
    if (!images.length) {
      if (emptyEl) emptyEl.classList.remove("d-none");
      return;
    }
    if (emptyEl) emptyEl.classList.add("d-none");
    listEl.innerHTML = images
      .map(
        (img) => `
      <tr>
        <td>
          <img class="image-thumb" src="${img.preview_url}" alt="preview"
               onerror="this.style.display='none'" />
        </td>
        <td>${escapeHtml(img.original_filename)}</td>
        <td><span class="badge badge-modality">${escapeHtml(img.modality)}</span></td>
        <td class="text-muted small">${escapeHtml(img.uploaded_at || "")}</td>
        <td class="text-end">
          <a class="btn btn-sm btn-outline-secondary me-1" href="/results.html?id=${img.id}">Results</a>
          <a class="btn btn-sm btn-brand" href="/results.html?id=${img.id}&analyze=1">Analyze</a>
        </td>
      </tr>`
      )
      .join("");
  } catch (err) {
    if (alertBox) showAlert(alertBox, err.message);
  }
});

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}
