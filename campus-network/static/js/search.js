// search.js
// ------------------------------------------------------------
// Live suggestions while typing in a search box.
// There are two boxes: one in the side menu and a big one on the
// Search page. Both work the same way, so we set up each one in a loop.
// Every time the text changes we ask the server (/api/search?q=...),
// where Python runs the BINARY SEARCH, and we show the names it returns.
// The JavaScript only displays results; it does not search by itself.
// Pressing Enter submits the form and opens the full results page.
// ------------------------------------------------------------

const searchForms = document.querySelectorAll(".nav-search");

for (let i = 0; i < searchForms.length; i++) {
  setUpSearchBox(searchForms[i]);
}

function setUpSearchBox(form) {
  const input = form.querySelector(".search-input");
  const list = form.querySelector(".suggest-list");

  // Runs on every key press inside this search box.
  input.addEventListener("input", function () {
    const text = input.value.trim();
    if (text === "") {
      list.innerHTML = "";              // empty box -> hide suggestions
      list.classList.remove("open");
      return;
    }

    // fetch() sends a request to our Flask route and waits for the JSON reply.
    fetch("/api/search?q=" + encodeURIComponent(text))
      .then(function (response) { return response.json(); })
      .then(function (results) {
        // Only show the answer if the box still holds the same text.
        if (input.value.trim() === text) {
          showSuggestions(list, results);
        }
      });
  });

  // Hide the list when the user clicks anywhere else on the page.
  document.addEventListener("click", function (event) {
    if (!form.contains(event.target)) {
      list.classList.remove("open");
    }
  });
}

function showSuggestions(list, results) {
  list.innerHTML = "";
  if (results.length === 0) {
    list.innerHTML = '<li class="none">No matches</li>';
  }
  for (let i = 0; i < results.length; i++) {
    const r = results[i];
    const li = document.createElement("li");
    // Each suggestion is a link to that student's profile.
    li.innerHTML = '<a href="/profile/' + r.username + '"><b>' + escapeHtml(r.name) +
                   '</b><span>@' + r.username + ' · ' + escapeHtml(r.programme) + '</span></a>';
    list.appendChild(li);
  }
  list.classList.add("open");
}

// Stops names like "<b>" from being treated as HTML.
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}
