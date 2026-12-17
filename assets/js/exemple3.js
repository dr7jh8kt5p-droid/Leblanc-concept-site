// Exemple 3 : le parcours de l'eau.
// Derrière la page, un décor dessiné qui descend avec vous : la salle de bain,
// puis l'intérieur des murs, la chaufferie, le sous-sol et les égouts.
// Une goutte d'eau suit le tuyau principal pendant le défilement.
(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var NS = "http://www.w3.org/2000/svg";
  var raf = window.requestAnimationFrame || function (f) { return setTimeout(f, 16); };

  // Étapes du voyage : début (en part de la hauteur du décor) et nom affiché
  var STAGES = [
    [0, "Salle de bain"],
    [0.22, "Dans les murs"],
    [0.46, "Chaufferie"],
    [0.66, "Sous-sol"],
    [0.84, "Égouts"]
  ];

  var scene = document.createElement("div");
  scene.className = "scene";
  scene.setAttribute("aria-hidden", "true");
  document.body.insertBefore(scene, document.body.firstChild);

  var gauge = document.createElement("div");
  gauge.className = "depth";
  gauge.setAttribute("aria-hidden", "true");
  gauge.innerHTML = '<div class="depth__rail"><span class="depth__fill"></span></div>' +
    STAGES.map(function (s, i) { return '<span class="depth__mark" data-i="' + i + '"></span>'; }).join("") +
    '<span class="depth__label"></span>';
  document.body.appendChild(gauge);

  var svg, track, drop, mainPipe, mainLen = 0, W = 0, H = 0, VH = 0;

  // Petits outils de dessin
  var rnd = (function () { var s = 7; return function () { s = (s * 9301 + 49297) % 233280; return s / 233280; }; })();
  var pipe = function (d, cls, w) {
    return '<path class="p-shell ' + cls + '" d="' + d + '" stroke-width="' + (w + 8) + '"/>' +
      '<path class="p-body ' + cls + '" d="' + d + '" stroke-width="' + w + '"/>' +
      '<path class="p-flow ' + cls + '" d="' + d + '" stroke-width="' + Math.max(3, w * 0.32) + '"/>';
  };
  var valve = function (x, y, color) {
    return '<g class="valve" transform="translate(' + x + ' ' + y + ')"><rect x="-13" y="-13" width="26" height="26" rx="6" class="valve__body"/>' +
      '<g class="valve__wheel"><circle r="15" fill="none" stroke="' + color + '" stroke-width="4"/><path d="M-15 0H15M0 -15V15" stroke="' + color + '" stroke-width="3"/></g></g>';
  };

  var draw = function () {
    VH = window.innerHeight;
    W = document.documentElement.clientWidth;
    H = Math.round(VH * 4.6);
    var y = function (f) { return Math.round(H * f); };
    var narrow = W < 720;
    // Le tuyau principal court dans les marges sur grand écran, plus près du bord sur téléphone
    var L = narrow ? 18 : Math.max(46, (W - 1200) / 2 + 10);
    var R = W - L;
    var r = 46; // rayon des coudes

    var out = [];
    out.push('<defs>' +
      '<pattern id="tiles" width="64" height="64" patternUnits="userSpaceOnUse"><rect width="64" height="64" fill="#f2faf9"/><path d="M64 0H0V64" fill="none" stroke="#d6ecea" stroke-width="3"/></pattern>' +
      '<pattern id="tiles-blue" width="64" height="64" patternUnits="userSpaceOnUse"><rect width="64" height="64" fill="#e9f0fd"/><path d="M64 0H0V64" fill="none" stroke="#d3def7" stroke-width="3"/></pattern>' +
      '<pattern id="bricks" width="80" height="40" patternUnits="userSpaceOnUse"><rect width="80" height="40" fill="#eef1f7"/><path d="M0 20H80M0 40H80M40 0V20M0 20V40M80 20V40" stroke="#dde3ee" stroke-width="2"/></pattern>' +
      '<pattern id="concrete" width="120" height="120" patternUnits="userSpaceOnUse"><rect width="120" height="120" fill="#e4e8f0"/><circle cx="20" cy="30" r="2" fill="#d2d8e4"/><circle cx="80" cy="70" r="3" fill="#d2d8e4"/><circle cx="60" cy="15" r="1.5" fill="#cfd6e2"/><circle cx="100" cy="105" r="2" fill="#d2d8e4"/></pattern>' +
      '<linearGradient id="earth" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9d2e3"/><stop offset=".55" stop-color="#8d9cba"/><stop offset="1" stop-color="#2a3d6b"/></linearGradient>' +
      '<linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fd3c6"/><stop offset="1" stop-color="#2f5fe0"/></linearGradient>' +
      '<radialGradient id="glow"><stop offset="0" stop-color="#ffb07a" stop-opacity=".9"/><stop offset="1" stop-color="#f26a2d" stop-opacity="0"/></radialGradient>' +
      '</defs>');

    // --- Fonds de chaque étape ---
    out.push('<rect x="0" y="0" width="' + W + '" height="' + y(0.22) + '" fill="url(#tiles)"/>');
    out.push('<rect x="0" y="' + y(0.12) + '" width="' + W + '" height="' + (y(0.22) - y(0.12)) + '" fill="url(#tiles-blue)" opacity=".8"/>');
    // plinthe et sol de la salle de bain
    out.push('<rect x="0" y="' + (y(0.22) - 26) + '" width="' + W + '" height="26" fill="#cfd8ea"/>');
    out.push('<rect x="0" y="' + y(0.22) + '" width="' + W + '" height="' + (y(0.46) - y(0.22)) + '" fill="url(#bricks)"/>');
    out.push('<rect x="0" y="' + y(0.22) + '" width="' + W + '" height="34" fill="#c3cde0"/>'); // dalle
    out.push('<rect x="0" y="' + y(0.46) + '" width="' + W + '" height="' + (y(0.66) - y(0.46)) + '" fill="url(#concrete)"/>');
    out.push('<rect x="0" y="' + y(0.46) + '" width="' + W + '" height="30" fill="#b9c3d8"/>');
    out.push('<rect x="0" y="' + y(0.66) + '" width="' + W + '" height="' + (H - y(0.66)) + '" fill="url(#earth)"/>');
    // herbe / niveau du sol au début du sous-sol : une ligne de terre ondulée
    var g = "M0 " + y(0.66);
    for (var gx = 0; gx <= W + 40; gx += 40) g += " Q" + (gx + 20) + " " + (y(0.66) + (gx / 40 % 2 ? 10 : -6)) + " " + (gx + 40) + " " + y(0.66);
    out.push('<path d="' + g + ' V' + (y(0.66) - 30) + ' H0Z" fill="#b9c3d8"/>');
    // cailloux dans la terre
    for (var k = 0; k < (narrow ? 26 : 60); k++) {
      var sx = rnd() * W, sy = y(0.68) + rnd() * (H - y(0.68) - 40), sr = 4 + rnd() * 14;
      out.push('<ellipse cx="' + sx.toFixed(0) + '" cy="' + sy.toFixed(0) + '" rx="' + sr.toFixed(1) + '" ry="' + (sr * 0.65).toFixed(1) + '" fill="rgba(255,255,255,' + (0.1 + rnd() * 0.15).toFixed(2) + ')"/>');
    }

    // --- Étape 1 : la salle de bain ---
    // Douche à droite : tuyau qui descend du plafond, pommeau, gouttes
    var sx2 = R - 6;
    out.push(pipe("M" + sx2 + " 0 V" + (VH * 0.32) + " H" + (sx2 - 70), "hot", 12));
    out.push('<g class="shower" transform="translate(' + (sx2 - 92) + ' ' + (VH * 0.32) + ')"><rect x="-34" y="-8" width="68" height="16" rx="8" fill="#9aa8c4"/><rect x="-28" y="6" width="56" height="8" rx="4" fill="#c9d3e6"/></g>');
    for (var d = 0; d < 9; d++) {
      out.push('<line class="rain" x1="' + (sx2 - 116 + d * 6) + '" y1="' + (VH * 0.32 + 18) + '" x2="' + (sx2 - 118 + d * 6) + '" y2="' + (VH * 0.32 + 34) + '" data-delay="' + (d * 0.13).toFixed(2) + '"/>');
    }
    // Baignoire à gauche, avec l'eau qui ondule et la bonde
    var tubW = narrow ? 150 : Math.min(360, W * 0.26), tubX = L - 30, tubY = y(0.17);
    out.push('<g class="tub"><path d="M' + tubX + ' ' + tubY + ' H' + (tubX + tubW) + ' V' + (tubY + 30) + ' Q' + (tubX + tubW) + ' ' + (tubY + 92) + ' ' + (tubX + tubW - 60) + ' ' + (tubY + 92) + ' H' + (tubX + 40) + ' Q' + tubX + ' ' + (tubY + 92) + ' ' + tubX + ' ' + (tubY + 40) + 'Z" fill="#fff" stroke="#c9d3e6" stroke-width="4"/>' +
      '<path class="tub__water" d="M' + (tubX + 6) + ' ' + (tubY + 16) + ' q20 -8 40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0" fill="none" stroke="#5fd3c6" stroke-width="5" stroke-linecap="round"/>' +
      '<rect x="' + (tubX + 30) + '" y="' + (tubY + 92) + '" width="10" height="26" fill="#9aa8c4"/><rect x="' + (tubX + tubW - 50) + '" y="' + (tubY + 92) + '" width="10" height="26" fill="#9aa8c4"/></g>');
    // Robinet au-dessus de la baignoire
    out.push('<path d="M' + (tubX + tubW - 40) + ' ' + (tubY - 70) + ' h-34 v22" fill="none" stroke="#9aa8c4" stroke-width="10" stroke-linecap="round"/>');
    out.push('<circle class="faucet-drop" cx="' + (tubX + tubW - 74) + '" cy="' + (tubY - 40) + '" r="5" fill="#2f5fe0"/>');

    // --- Le tuyau principal : de la bonde de la baignoire jusqu'à l'égout ---
    var drainX = Math.max(L, tubX + 58);
    var p = "M" + drainX + " " + (tubY + 92);
    var turns = [
      [y(0.3), R], [y(0.42), L], [y(0.56), R], [y(0.7), L]
    ];
    var cx = drainX;
    turns.forEach(function (t) {
      var ty = t[0], nx = t[1], dir = nx > cx ? 1 : -1;
      p += " V" + (ty - r) + " Q" + cx + " " + ty + " " + (cx + dir * r) + " " + ty;
      p += " H" + (nx - dir * r) + " Q" + nx + " " + ty + " " + nx + " " + (ty + r);
      cx = nx;
    });
    var sewerY = y(0.9);
    p += " V" + (sewerY - 40);
    out.push(pipe(p, "main", narrow ? 14 : 20));

    // Eau chaude (orange) et eau froide (turquoise) qui montent à travers les murs
    var hotX = narrow ? W * 0.5 : W * 0.5 + 300, coldX = narrow ? W * 0.62 : W * 0.5 - 300;
    if (!narrow) {
      out.push(pipe("M" + hotX + " " + y(0.5) + " V" + (y(0.22) + 80) + " H" + (R - 40) + " V" + (VH * 0.6), "hot", 10));
      out.push(pipe("M" + coldX + " " + y(0.7) + " V" + (y(0.22) + 120) + " H" + (L + 60) + " V" + (tubY - 90) + " H" + (tubX + tubW - 40), "cold", 10));
      out.push(valve(hotX, y(0.36), "#f26a2d"));
      out.push(valve(coldX, y(0.4), "#13a89a"));
      out.push(valve(coldX, y(0.6), "#13a89a"));
    }

    // --- Étape 2 : dans les murs, un radiateur qui chauffe ---
    var radX = narrow ? W - 120 : W * 0.5 - 170, radY = y(0.33);
    var fins = "";
    for (var f2 = 0; f2 < 9; f2++) fins += '<rect x="' + (radX + f2 * 26) + '" y="' + radY + '" width="18" height="110" rx="9" fill="#fff" stroke="#d2d9e8" stroke-width="3"/>';
    out.push('<g class="radiator">' + fins + '</g>');
    for (var hw = 0; hw < 3; hw++) {
      out.push('<path class="heat" d="M' + (radX + 50 + hw * 70) + ' ' + (radY - 12) + ' q-12 -18 0 -36 t0 -36" fill="none" stroke="#f26a2d" stroke-width="4" stroke-linecap="round" data-delay="' + hw * 0.8 + '"/>');
    }

    // --- Étape 3 : la chaufferie, une chaudière avec sa flamme ---
    var bx = narrow ? W * 0.5 - 60 : W * 0.5 + 220, by = y(0.5);
    out.push('<g class="boiler"><rect x="' + bx + '" y="' + by + '" width="150" height="230" rx="22" fill="#fff" stroke="#c9d3e6" stroke-width="4"/>' +
      '<rect x="' + (bx + 20) + '" y="' + (by + 24) + '" width="110" height="36" rx="8" fill="#13254f"/>' +
      '<text x="' + (bx + 75) + '" y="' + (by + 48) + '" text-anchor="middle" fill="#5fd3c6" font-size="16" font-family="sans-serif" font-weight="700">55 °C</text>' +
      '<circle cx="' + (bx + 75) + '" cy="' + (by + 140) + '" r="56" fill="url(#glow)" class="boiler__glow"/>' +
      '<rect x="' + (bx + 40) + '" y="' + (by + 105) + '" width="70" height="70" rx="35" fill="#13254f"/>' +
      '<path class="flame" d="M' + (bx + 75) + ' ' + (by + 118) + ' c10 14 18 22 18 34 a18 18 0 0 1 -36 0 c0 -12 8 -20 18 -34z" fill="#f26a2d"/>' +
      '<path class="flame flame--in" d="M' + (bx + 75) + ' ' + (by + 136) + ' c5 8 9 12 9 18 a9 9 0 0 1 -18 0 c0 -6 4 -10 9 -18z" fill="#ffd27a"/></g>');
    // compteur d'eau
    if (!narrow) {
      out.push('<g class="meter" transform="translate(' + coldX + ' ' + y(0.64) + ')"><circle r="30" fill="#fff" stroke="#13a89a" stroke-width="5"/><circle r="22" fill="#eaf6f4"/><path class="meter__needle" d="M0 0 L0 -18" stroke="#13254f" stroke-width="3" stroke-linecap="round"/><circle r="4" fill="#13254f"/></g>');
    }

    // --- Étape 4 : le sous-sol, une citerne d'eau de pluie ---
    var cw = narrow ? 170 : 300, cxx = narrow ? W - cw - 20 : W * 0.5 + 180, cyy = y(0.73);
    out.push('<g class="cistern"><rect x="' + cxx + '" y="' + cyy + '" width="' + cw + '" height="170" rx="40" fill="rgba(255,255,255,.85)" stroke="#fff" stroke-width="5"/>' +
      '<clipPath id="cis"><rect x="' + (cxx + 6) + '" y="' + (cyy + 6) + '" width="' + (cw - 12) + '" height="158" rx="34"/></clipPath>' +
      '<g clip-path="url(#cis)"><path class="cistern__water" d="M' + (cxx - 60) + ' ' + (cyy + 70) + ' q30 -12 60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 V' + (cyy + 200) + ' H' + (cxx - 60) + 'Z" fill="url(#water)" opacity=".8"/></g>' +
      '<text x="' + (cxx + cw / 2) + '" y="' + (cyy + 40) + '" text-anchor="middle" fill="#13254f" font-size="15" font-family="sans-serif" font-weight="600">Citerne</text></g>');

    // --- Étape 5 : l'égout, un grand tuyau Ø 400 vu en coupe, avec l'eau qui coule ---
    var sh = narrow ? 70 : 110;
    out.push('<g class="sewer"><rect x="-20" y="' + (sewerY - sh / 2) + '" width="' + (W + 40) + '" height="' + sh + '" rx="' + sh / 2 + '" fill="#13254f" stroke="#5b6d96" stroke-width="10"/>' +
      '<path class="sewer__water" d="M-80 ' + (sewerY + sh * 0.12) + ' q40 -10 80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 V' + (sewerY + sh / 2 - 6) + ' H-80Z" fill="url(#water)" opacity=".75"/>' +
      '<text x="' + (W - 30) + '" y="' + (sewerY - sh / 2 - 14) + '" text-anchor="end" fill="#fff" font-size="14" font-family="sans-serif" font-weight="600" opacity=".8">Égout Ø 400</text></g>');
    // bulles dans l'égout
    for (var b = 0; b < 12; b++) {
      out.push('<circle class="s-bubble" cx="' + (rnd() * W).toFixed(0) + '" cy="' + (sewerY + sh * 0.3) + '" r="' + (2 + rnd() * 4).toFixed(1) + '" fill="rgba(255,255,255,.6)" data-delay="' + (rnd() * 4).toFixed(2) + '"/>');
    }

    // La goutte qui voyage dans le tuyau principal
    out.push('<g class="traveler"><circle r="22" fill="url(#glow)" opacity=".0" class="traveler__halo"/><path d="M0 -16 C6 -6 11 0 11 6 a11 11 0 0 1 -22 0 C-11 0 -6 -6 0 -16z" fill="#2f5fe0" stroke="#fff" stroke-width="3"/></g>');

    scene.innerHTML = '<svg class="scene__svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '">' + out.join("") + '</svg>';
    svg = scene.firstChild;
    // décalages d'animation posés en JS (la politique de sécurité refuse les styles écrits dans le HTML)
    svg.querySelectorAll("[data-delay]").forEach(function (el) { el.style.animationDelay = "-" + el.getAttribute("data-delay") + "s"; });
    mainPipe = svg.querySelector(".p-flow.main");
    mainLen = mainPipe.getTotalLength();
    drop = svg.querySelector(".traveler");
    update();
  };

  // Trouve sur le tuyau le point dont la hauteur correspond à une hauteur donnée
  var pointAtY = function (ty) {
    var lo = 0, hi = mainLen;
    for (var i = 0; i < 22; i++) {
      var mid = (lo + hi) / 2;
      if (mainPipe.getPointAtLength(mid).y < ty) lo = mid; else hi = mid;
    }
    return mainPipe.getPointAtLength(lo);
  };

  var marks, fill, label, lastStage = -1, labelTimer;
  var update = function () {
    if (!svg) return;
    var doc = document.documentElement;
    // le voyage commence sous la photo d'accueil : la salle de bain apparaît juste après
    var hero = document.querySelector(".hero, .page-hero");
    var start = hero ? Math.max(0, hero.offsetTop + hero.offsetHeight - VH * 0.9) : 0;
    var max = doc.scrollHeight - VH - start;
    var prog = max > 0 ? Math.min(1, Math.max(0, (window.scrollY - start) / max)) : 0;
    var shift = prog * (H - VH);
    svg.style.transform = "translate3d(0," + (-shift).toFixed(1) + "px,0)";
    // la goutte reste à hauteur du milieu de l'écran, dans le tuyau
    var pt = pointAtY(shift + VH * 0.55);
    drop.setAttribute("transform", "translate(" + pt.x.toFixed(1) + " " + pt.y.toFixed(1) + ")");
    // jauge de profondeur
    var at = (shift + VH * 0.5) / H, stage = 0;
    for (var i = 0; i < STAGES.length; i++) if (at >= STAGES[i][0]) stage = i;
    if (!marks) { marks = gauge.querySelectorAll(".depth__mark"); fill = gauge.querySelector(".depth__fill"); label = gauge.querySelector(".depth__label"); }
    fill.style.transform = "scaleY(" + prog.toFixed(3) + ")";
    if (stage !== lastStage) {
      lastStage = stage;
      marks.forEach(function (m, k) { m.classList.toggle("is-past", k <= stage); });
      label.textContent = STAGES[stage][1];
      label.style.top = (stage / (STAGES.length - 1) * 100) + "%";
      gauge.classList.add("is-talking");
      clearTimeout(labelTimer);
      labelTimer = setTimeout(function () { gauge.classList.remove("is-talking"); }, 1800);
    }
  };

  var ticking = false;
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; raf(function () { ticking = false; update(); }); } }, { passive: true });
  var rt, lastW = 0;
  window.addEventListener("resize", function () {
    clearTimeout(rt);
    rt = setTimeout(function () {
      // sur téléphone, la barre d'adresse change la hauteur : on ne redessine que si la largeur change
      if (document.documentElement.clientWidth !== lastW) { lastW = document.documentElement.clientWidth; draw(); } else { VH = window.innerHeight; update(); }
    }, 150);
  });
  lastW = document.documentElement.clientWidth;
  draw();
  window.addEventListener("load", update);
  if (reduce) document.documentElement.classList.add("scene-still");
})();
