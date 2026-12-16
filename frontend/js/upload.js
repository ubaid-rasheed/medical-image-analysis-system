document.addEventListener("DOMContentLoaded", async () => {
  await requireAuthOrRedirect();

  const form = document.getElementById("upload-form");
  const fileInput = document.getElementById("file");
  const previewImg = document.getElementById("preview-img");
  const previewHint = document.getElementById("preview-hint");
  const alertBox = document.getElementById("upload-alert");
  const successBox = document.getElementById("upload-success");
  const analyzeBtn = document.getElementById("analyze-btn");
  let uploadedId = null;

  fileInput.addEventListener("change", () => {
    hideAlert(alertBox);
    hideAlert(successBox);
    uploadedId = null;
    analyzeBtn.classList.add("d-none");
    const file = fileInput.files[0];
    if (!file) {
      previewImg.classList.add("d-none");
      previewImg.removeAttribute("src");
      previewHint.classList.remove("d-none");
      return;
    }
    const lower = file.name.toLowerCase();
    if (!(/\.(jpe?g|png)$/i.test(lower))) {
      showAlert(alertBox, "Unsupported file type. Please choose JPG, JPEG, or PNG.");
      fileInput.value = "";
      return;
    }
    const url = URL.createObjectURL(file);
    previewImg.src = url;
    previewImg.classList.remove("d-none");
    previewHint.classList.add("d-none");
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    hideAlert(alertBox);
    hideAlert(successBox);

    const file = fileInput.files[0];
    const modality = document.getElementById("modality").value;
    if (!file) {
      showAlert(alertBox, "Please select an image file.");
      return;
    }
    if (!modality) {
      showAlert(alertBox, "Please select an imaging modality.");
      return;
    }

    const fd = new FormData();
    fd.append("file", file);
    fd.append("modality", modality);

    const submitBtn = document.getElementById("submit-btn");
    submitBtn.disabled = true;
    submitBtn.textContent = "Uploading…";

    try {
      const res = await fetch("/api/images/upload", {
        method: "POST",
        credentials: "include",
        body: fd,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Upload failed");

      uploadedId = data.image.id;
      showAlert(
        successBox,
        `Uploaded “${data.image.original_filename}” (${data.image.modality}). You can analyze now.`,
        "success"
      );
      analyzeBtn.classList.remove("d-none");
      analyzeBtn.href = `/results.html?id=${uploadedId}&analyze=1`;
    } catch (err) {
      showAlert(alertBox, err.message);
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Upload image";
    }
  });
});
