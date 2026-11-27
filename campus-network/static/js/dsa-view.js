// dsa-view.js
// ------------------------------------------------------------
// The "DSA view" switch in the corner. Normally the site looks like
// any social app. Switching DSA view on adds the class "dsa-on" to the
// page, and CSS then shows every element marked class="dsa"
// (labels such as "Queue · FIFO", "Max-heap", the adjacency list line).
// The choice is remembered in the browser (localStorage).
// This is display only: it changes nothing in the Python engine.
// ------------------------------------------------------------

const toggle = document.getElementById("dsa-toggle");
const label = document.getElementById("dsa-toggle-text");
const root = document.documentElement;

function showState() {
  const on = root.classList.contains("dsa-on");
  toggle.setAttribute("aria-pressed", on ? "true" : "false");
  label.textContent = on ? "DSA view: on" : "DSA view";
}

toggle.addEventListener("click", function () {
  root.classList.toggle("dsa-on");
  try {
    localStorage.setItem("dsa-view", root.classList.contains("dsa-on") ? "on" : "off");
  } catch (e) {
    // private window: the switch still works, it just isn't remembered
  }
  showState();
});

showState();
