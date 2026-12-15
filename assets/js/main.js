// Leblanc Concept — scripts du site
(function () {
  document.documentElement.classList.remove("no-js");

  // Année du copyright
  var y = document.getElementById("y");
  if (y) y.textContent = String(new Date().getFullYear());

  // Menu mobile
  var toggle = document.querySelector(".menu-toggle");
  var nav = document.getElementById("nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
  }

  // Horaires : [ouverture, fermeture] en minutes, par jour (0 = dimanche)
  var H = {
    0: [],
    1: [[450, 720], [780, 1080]],
    2: [[450, 720], [780, 1080]],
    3: [[450, 720], [780, 1080]],
    4: [[450, 720], [780, 1080]],
    5: [[450, 720], [780, 1080]],
    6: [[450, 720]]
  };
  // Heure de Bruxelles, quel que soit le fuseau du visiteur
  var parts = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Europe/Brussels", weekday: "short", hour: "2-digit", minute: "2-digit", hour12: false
  }).formatToParts(new Date());
  var get = function (t) { for (var i = 0; i < parts.length; i++) if (parts[i].type === t) return parts[i].value; };
  var day = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(get("weekday"));
  var mins = parseInt(get("hour"), 10) % 24 * 60 + parseInt(get("minute"), 10);
  var open = (H[day] || []).some(function (r) { return mins >= r[0] && mins < r[1]; });

  document.querySelectorAll("[data-open-status]").forEach(function (el) {
    var dot = el.querySelector(".dot");
    var label = el.querySelector("[data-label]");
    if (dot) dot.classList.toggle("is-open", open);
    if (label) label.textContent = open ? "Ouvert maintenant" : "Fermé actuellement";
  });
  document.querySelectorAll(".hours tr[data-day='" + day + "']").forEach(function (tr) {
    tr.classList.add("is-today");
  });

  // Apparition au défilement
  var els = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -60px 0px" });
    els.forEach(function (el) { io.observe(el); });
  } else {
    els.forEach(function (el) { el.classList.add("is-in"); });
  }

  // Galerie : visionneuse
  var lb = document.querySelector(".lightbox");
  if (lb) {
    var lbImg = lb.querySelector("img");
    var close = function () { lb.classList.remove("is-open"); lbImg.src = ""; };
    document.querySelectorAll(".gallery a").forEach(function (a) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        lbImg.src = a.getAttribute("href");
        lbImg.alt = (a.querySelector("img") || {}).alt || "";
        lb.classList.add("is-open");
        lb.querySelector("button").focus();
      });
    });
    lb.addEventListener("click", function (e) { if (e.target !== lbImg) close(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
  }

  // Horodatage du formulaire (les robots l'envoient trop vite)
  var ts = document.getElementById("ts");
  if (ts) ts.value = String(Math.floor(Date.now() / 1000));

  // Retour du formulaire de contact
  var q = new URLSearchParams(location.search);
  var box = document.getElementById("form-status");
  if (box && q.has("envoi")) {
    var ok = q.get("envoi") === "ok";
    box.hidden = false;
    box.className = "alert " + (ok ? "alert--ok" : "alert--err");
    box.textContent = ok
      ? "Merci ! Votre message a bien été envoyé. Nous vous répondons au plus vite."
      : "Le message n'a pas pu être envoyé. Appelez-nous au 071 72 71 12 ou écrivez à info@leblancsanitaire.be.";
  }
})();
