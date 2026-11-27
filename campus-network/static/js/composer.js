// composer.js
// ------------------------------------------------------------
// Shows a small preview of the picture chosen for a new post,
// before it is uploaded. Display only; no DSA here.
// ------------------------------------------------------------

const imageInput = document.getElementById("image-input");
const preview = document.getElementById("image-preview");
const imageName = document.getElementById("image-name");

// Runs when the user picks (or changes) a file.
imageInput.addEventListener("change", function () {
  const file = imageInput.files[0];
  if (!file) {
    preview.hidden = true;
    imageName.textContent = "Add picture";
    return;
  }
  // URL.createObjectURL gives the browser a temporary link to the local file.
  preview.src = URL.createObjectURL(file);
  preview.hidden = false;
  imageName.textContent = file.name;
});
