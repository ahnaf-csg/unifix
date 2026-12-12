// CH-01 chat assistant (C-19, docs/04, docs/05 §8). Small helper, no framework,
// no animation. It opens and closes the panel, sends a typed message or a tapped
// chip to assistant:chat as JSON, and adds the HTML the server sends back.
// It never changes data itself: actions are normal form posts from the
// confirm cards the server renders (docs/03 §8).

document.addEventListener("DOMContentLoaded", function () {
  var panel = document.getElementById("chat-panel");
  if (!panel) return;
  var launcher = document.querySelector("[data-chat-open]");
  var log = panel.querySelector(".chat-log");
  var form = panel.querySelector("form[data-chat-form]");
  var input = form.querySelector("input[name=message]");
  // The panel form's own {% csrf_token %} (docs/07, Q3).
  var token = form.querySelector("input[name=csrfmiddlewaretoken]").value;

  function send(payload, replace) {
    return fetch(form.action, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRFToken": token },
      body: JSON.stringify(payload)
    })
      .then(function (response) {
        var type = response.headers.get("Content-Type") || "";
        if (response.redirected || type.indexOf("application/json") === -1) {
          // Signed out (or suspended): reloading shows the login page.
          window.location.reload();
          return null;
        }
        return response.json();
      })
      .then(function (data) {
        if (!data) return;
        if (replace) log.innerHTML = data.html;
        else log.insertAdjacentHTML("beforeend", data.html);
        log.scrollTop = log.scrollHeight;
      })
      .catch(function () {
        log.insertAdjacentHTML("beforeend", '<div class="chat-msg"><p>Something went wrong. Please try again.</p></div>');
      });
  }

  function open(focus) {
    panel.hidden = false;
    launcher.hidden = true;
    launcher.setAttribute("aria-expanded", "true");
    send({ open: true }, true);
    if (focus !== false) input.focus();
  }

  function close() {
    panel.hidden = true;
    launcher.hidden = false;
    launcher.setAttribute("aria-expanded", "false");
    launcher.focus();
  }

  launcher.addEventListener("click", function () { open(true); });
  // FB-22: the page after a card's post opens the panel for its "✓ Done" line. No focus,
  // so a phone keyboard does not cover the page.
  if (panel.hasAttribute("data-chat-auto-open")) open(false);
  panel.querySelector("[data-chat-close]").addEventListener("click", close);
  panel.addEventListener("keydown", function (event) {
    if (event.key === "Escape") close();
  });

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var text = input.value.trim();
    if (!text) return;
    input.value = "";
    send({ message: text });
  });

  // Chips come and go with the replies, so one listener on the log handles them all.
  log.addEventListener("click", function (event) {
    var chip = event.target.closest(".chat-chip");
    if (!chip) return;
    send({ chip: chip.dataset.chip, value: chip.dataset.value || "" });
  });
});
