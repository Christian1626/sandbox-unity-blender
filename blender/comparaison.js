"use strict";

const $ = (selector, parent = document) => parent.querySelector(selector);
const stage = $("#stage");
const views = document.querySelectorAll("[data-view]");
const smallScreen = matchMedia("(max-width: 700px)");
const number = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 5 });
const price = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "USD" });
const letters = ["A", "B", "C"];
const selected = [0, 1, 2];
let shown = 2;
let view = "front";
let content = "models";
let move = "walk";
const FPS = 30;

function duration(seconds) {
  const total = Math.round(seconds);
  return `${Math.floor(total / 60)} min ${String(total % 60).padStart(2, "0")} s`;
}

function measurements() {
  const moves = content === "moves";
  const rows = [["Modèle", "Effort", "Durée", "Tokens", "Coût estimé", moves ? "État" : "Triangles"]];
  const usage = [["Modèle", "Entrée", "Dont cache lu", "Sortie", "Crédits Copilot"]];
  const notes = $("#notes");
  notes.replaceChildren();
  for (const index of selected.slice(0, shown)) {
    const essai = essais[index];
    const m = moves ? { ...essai.animations, modele: essai.modele } : essai;
    const total = Number.isFinite(m.tokensEntree) && Number.isFinite(m.tokensSortie)
      ? m.tokensEntree + m.tokensSortie : null;
    const dollars = Number.isFinite(m.creditsCopilot) ? m.creditsCopilot / 100 : m.coutUSD;
    rows.push([m.modele, m.effort, Number.isFinite(m.dureeSecondes) ? duration(m.dureeSecondes) : null,
      total, Number.isFinite(dollars) ? price.format(dollars) : null, moves ? m.etat : m.triangles]);
    usage.push([m.modele, m.tokensEntree, m.tokensCacheLus, m.tokensSortie, m.creditsCopilot]);
    if (m.note) {
      const p = document.createElement("p");
      p.textContent = `${m.modele} : ${m.note}`;
      notes.append(p);
    }
  }
  table($("#summary"), rows, moves ? "Mesures des animations par modèle" : "Mesures par modèle");
  table($("#usage"), usage, "Consommation par modèle");
}

function table(container, rows, title) {
  const table = document.createElement("table");
  table.setAttribute("aria-label", title);
  // Sur téléphone, une colonne par essai garde chaque paire de valeurs sur la même ligne.
  const narrow = smallScreen.matches;
  const data = narrow ? rows[0].map((_, col) => rows.map(row => row[col])) : rows;
  for (const [i, row] of data.entries()) {
    const tr = table.insertRow();
    for (const [j, value] of row.entries()) {
      const cell = document.createElement(i && j ? "td" : "th");
      if (!i || !j) cell.scope = i ? "row" : "col";
      const col = narrow ? i : j;
      const model = narrow ? j : i;
      if (col === 0 && model) {
        const badge = document.createElement("span");
        badge.className = `badge ${letters[model - 1]}`;
        badge.textContent = letters[model - 1];
        cell.append(badge);
      }
      if (value == null) cell.title = "Non renseigné";
      cell.append(Number.isFinite(value) ? number.format(value) : value ?? "—");
      tr.append(cell);
    }
  }
  container.replaceChildren(table);
}

function showImage(panel, model) {
  const crop = $(".crop", panel);
  const img = $("img", crop);
  const error = $(".missing", panel);
  const angle = $(`[data-view="${view}"]`);
  const bounds = model.cadrages?.[view];
  const file = `${model.dossier}/${view}.png`;
  error.hidden = true;
  crop.hidden = true;
  img.alt = `${model.modele} · ${angle.ariaLabel || angle.textContent}`;
  img.onload = () => {
    const [x, y, width, height] = bounds || [0, 0, img.naturalWidth, img.naturalHeight];
    crop.style.setProperty("--ratio", width / height);
    img.style.width = `${100 * img.naturalWidth / width}%`;
    img.style.left = `${-100 * x / width}%`;
    img.style.top = `${-100 * y / height}%`;
    crop.hidden = false;
  };
  img.onerror = () => {
    error.textContent = `Rendu introuvable : ${file}. Vérifiez le chemin dans catalogue.js.`;
    error.hidden = false;
  };
  img.src = file;
}

function showMove(panel, model) {
  const crop = $(".crop", panel);
  const video = $("video", crop);
  const error = $(".missing", panel);
  const name = $(`[data-move="${move}"]`);
  const file = `${model.animations?.dossier}/${move}.mp4`;
  crop.hidden = true;
  error.hidden = Boolean(model.animations);
  error.textContent = "Pas encore d’animation pour cet essai.";
  video.removeAttribute("src");
  if (!model.animations) return;
  video.setAttribute("aria-label", `${model.modele} · ${name.ariaLabel || name.textContent}`);
  video.onloadedmetadata = () => {
    crop.style.setProperty("--ratio", video.videoWidth / video.videoHeight);
    crop.hidden = false;
    restart();
  };
  video.onerror = () => {
    if (!video.hasAttribute("src")) return;
    error.textContent = `Animation introuvable : ${file}. Vérifiez le chemin dans catalogue.js.`;
    error.hidden = false;
  };
  video.src = file;
}

function show(panel, model) {
  const moves = content === "moves";
  $("img", panel).hidden = moves;
  $("video", panel).hidden = !moves;
  if (moves) {
    showMove(panel, model);
  } else {
    $("video", panel).removeAttribute("src");
    showImage(panel, model);
  }
}

function makePanel(letter, side) {
  const panel = $(".panel", $("#panel").content).cloneNode(true);
  panel.classList.add(letter);
  $(".badge", panel).textContent = letter;
  const select = $("select", panel);
  select.setAttribute("aria-label", `Modèle ${letter}`);
  essais.forEach((m, index) => {
    const repeated = essais.some(other => other !== m && other.modele === m.modele);
    const name = repeated ? `${m.modele} · ${m.effort ?? "—"} · #${index + 1}` : m.modele;
    select.add(new Option(name, index));
  });
  select.onchange = () => {
    const next = select.selectedIndex;
    // Un essai déjà affiché ailleurs échange sa place avec celui-ci.
    const other = selected.indexOf(next);
    if (other !== -1) selected[other] = selected[side];
    selected[side] = next;
    refresh();
  };
  stage.append(panel);
  return panel;
}

function refresh() {
  panels.forEach((panel, side) => {
    const model = essais[selected[side]];
    $("select", panel).selectedIndex = selected[side];
    const link = $(".blend", panel);
    const blend = content === "moves" ? model.animations?.blend : model.blend;
    link.hidden = !blend;
    if (blend) {
      link.href = blend;
      link.title = `Télécharger le fichier Blender · ${model.modele}`;
      link.setAttribute("aria-label", link.title);
    }
    show(panel, model);
  });
  measurements();
}

// Lecture commune : toutes les vidéos affichées partagent le temps, la vitesse et la pause.
// Une animation plus courte attend la plus longue sur sa dernière image.
let playing = !matchMedia("(prefers-reduced-motion: reduce)").matches;
let speed = 1;
const seek = $("#seek");
const videos = () => panels.filter(p => !p.hidden).map(p => $("video", p)).filter(v => v.src && v.duration);
const longest = () => Math.max(0, ...videos().map(v => v.duration));

function goTo(time) {
  const list = videos();
  // Durées égales : la boucle du navigateur évite le gel d'un retour au début par script.
  const sameLength = list.every(v => Math.abs(v.duration - longest()) < .5 / FPS);
  for (const v of list) {
    v.loop = sameLength;
    v.playbackRate = speed;
    v.currentTime = Math.min(time, v.duration - .5 / FPS);
    if (playing && time < v.duration) v.play().catch(() => {});
    else v.pause();
  }
}
function restart() {
  goTo(0);
}
function setPlaying(value) {
  playing = value;
  $("#play").classList.toggle("playing", playing);
  $("#play").setAttribute("aria-label", playing ? "Pause" : "Lecture");
  const time = Math.max(0, ...videos().map(v => v.currentTime));
  goTo(playing && time >= longest() - 1 / FPS ? 0 : time);
}
function tick() {
  if (content !== "moves") return;
  const list = videos();
  if (playing && list.length && list.every(v => v.ended)) restart();
  const frames = Math.round(longest() * FPS);
  const now = Math.min(frames - 1, Math.floor(Math.max(0, ...list.map(v => v.currentTime)) * FPS + .01));
  seek.max = Math.max(1, frames - 1);
  if (playing) seek.value = Math.max(0, now);
  seek.disabled = $("#play").disabled = !list.length;
  $("#clock").textContent = list.length ? `${Number(seek.value) + 1} / ${frames}` : "—";
  requestAnimationFrame(tick);
}
seek.oninput = () => {
  const frame = Number(seek.value);
  if (playing) setPlaying(false);
  seek.value = frame;
  goTo((frame + .5) / FPS);
};
$("#play").onclick = () => setPlaying(!playing);
for (const button of document.querySelectorAll("[data-speed]")) {
  button.onclick = () => {
    speed = Number(button.dataset.speed);
    for (const other of document.querySelectorAll("[data-speed]")) other.setAttribute("aria-pressed", other === button);
    for (const v of videos()) v.playbackRate = speed;
  };
}
for (const button of document.querySelectorAll("[data-move]")) {
  button.onclick = () => {
    move = button.dataset.move;
    for (const other of document.querySelectorAll("[data-move]")) other.setAttribute("aria-pressed", other === button);
    panels.forEach((panel, i) => show(panel, essais[selected[i]]));
    resetZoom();
  };
}
for (const button of document.querySelectorAll("[data-content]")) {
  button.onclick = () => {
    if (content === button.dataset.content) return;
    content = button.dataset.content;
    for (const other of document.querySelectorAll("[data-content]")) other.setAttribute("aria-pressed", other === button);
    const moves = content === "moves";
    $(".angles:not(.moves)").hidden = moves;
    $(".moves").hidden = $(".transport").hidden = !moves;
    stage.classList.toggle("film", moves);
    refresh();
    resetZoom();
    setPlaying(playing);
    if (moves) requestAnimationFrame(tick);
  };
}

const panels = [];
if (typeof essais === "undefined" || !Array.isArray(essais) || essais.length < 2 ||
    essais.some(m => !m?.modele || !m.dossier)) {
  $("#problem").textContent = "Vérifiez catalogue.js : il faut au moins deux essais avec un modèle et un dossier de rendus.";
  $("#problem").hidden = false;
  $("#comparaison").hidden = $("#mesures").hidden = true;
} else {
  panels.push(...letters.slice(0, essais.length).map(makePanel));
  $("#trio").hidden = panels.length < 3;
  layout(panels.length > 2 && !smallScreen.matches ? "trio" : "pair");
  refresh();
  smallScreen.addEventListener("change", measurements);
}

$("#swap").onclick = () => {
  [selected[0], selected[1]] = [selected[1], selected[0]];
  refresh();
};
for (const button of views) {
  button.onclick = () => {
    view = button.dataset.view;
    for (const tab of views) tab.setAttribute("aria-pressed", tab === button);
    panels.forEach((panel, i) => show(panel, essais[selected[i]]));
    resetZoom();
  };
}

function layout(mode) {
  for (const button of document.querySelectorAll(".modes button")) {
    button.setAttribute("aria-pressed", button.id === mode);
    stage.classList.toggle(button.id, button.id === mode);
  }
  shown = mode === "trio" ? 3 : 2;
  if (panels[2]) panels[2].hidden = shown < 3;
  $("#swap").hidden = mode !== "pair";
  $("#wipe").hidden = mode !== "overlay";
  measurements();
  if (content === "moves") restart();
}
for (const button of document.querySelectorAll(".modes button")) {
  button.onclick = () => layout(button.id);
}
$("#wipe input").oninput = event => stage.style.setProperty("--split", `${event.target.value}%`);

let zoom = 100;
let panX = 0;
let panY = 0;
function frame(scale, x, y) {
  zoom = scale;
  const limit = (zoom - 100) / 2;
  panX = Math.max(-limit, Math.min(x, limit));
  panY = Math.max(-limit, Math.min(y, limit));
  stage.style.setProperty("--transform", `translate(${panX}%, ${panY}%) scale(${zoom / 100})`);
  stage.classList.toggle("zoomed", zoom > 100);
  $("#minus").disabled = zoom <= 100;
  $("#plus").disabled = zoom >= 300;
  $("#reset").textContent = `${zoom} %`;
}
function resetZoom() {
  frame(100, 0, 0);
}
$("#minus").onclick = () => frame(zoom - 25, panX, panY);
$("#plus").onclick = () => frame(zoom + 25, panX, panY);
$("#reset").onclick = resetZoom;

stage.onpointerdown = event => {
  const field = event.target.closest(".viewport")?.querySelector(".field");
  if (!field || zoom === 100 || !event.isPrimary || event.button !== 0) return;
  stage.setPointerCapture(event.pointerId);
  const startX = panX;
  const startY = panY;
  stage.onpointermove = move => {
    frame(zoom, startX + (move.clientX - event.clientX) * 100 / field.clientWidth,
      startY + (move.clientY - event.clientY) * 100 / field.clientHeight);
  };
};
stage.onlostpointercapture = () => { stage.onpointermove = null; };

const focusButton = $("#focus");
function focusMode(enabled) {
  document.body.classList.toggle("focus", enabled);
  focusButton.setAttribute("aria-pressed", enabled);
  focusButton.title = enabled ? "Quitter la vue agrandie (Échap)" : "Agrandir les rendus";
  focusButton.setAttribute("aria-label", focusButton.title);
  $("use", focusButton).setAttribute("href", enabled ? "#collapse" : "#expand");
  focusButton.focus({ preventScroll: true });
}
focusButton.onclick = () => focusMode(!document.body.classList.contains("focus"));
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && document.body.classList.contains("focus")) focusMode(false);
});

$("#details").onclick = () => {
  const detail = $("#breakdown");
  detail.hidden = !detail.hidden;
  $("#details").setAttribute("aria-expanded", !detail.hidden);
};
const dialog = $("dialog");
const source = $("#prompt-source");
const text = $("#prompt-text");
const statusMessage = $("#copy-status");
if (typeof essais !== "undefined" && Array.isArray(essais)) {
  essais.forEach((m, index) => {
    if (m?.prompt) source.add(new Option(`Original · ${m.modele} · #${index + 1}`, index));
  });
}

function updatePrompt() {
  text.value = source.value === "" ? text.defaultValue : essais[source.value].prompt;
  text.scrollTop = 0;
  statusMessage.textContent = "";
}

function showResource(promptVisible) {
  if (!dialog.open) {
    source.selectedIndex = 0;
    updatePrompt();
  }
  $("#art").hidden = $("a", dialog).hidden = promptVisible;
  $("#prompts").hidden = !promptVisible;
  $("#show-art").setAttribute("aria-pressed", !promptVisible);
  $("#show-prompt").setAttribute("aria-pressed", promptVisible);
  if (!dialog.open) dialog.showModal();
}

source.onchange = updatePrompt;
$("#reference").onclick = $("#show-art").onclick = () => showResource(false);
$("#open-prompt").onclick = $("#show-prompt").onclick = () => showResource(true);
$("#copy-prompt").onclick = async () => {
  const prompt = text.value;
  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(prompt);
      if (text.value === prompt) statusMessage.textContent = "Prompt copié.";
      return;
    } catch (error) {
      console.warn("Copie automatique impossible :", error);
    }
  }
  if (text.value !== prompt || !dialog.open) return;
  text.focus();
  text.select();
  statusMessage.textContent = "Copie automatique indisponible. Utilisez la commande Copier sur le texte sélectionné.";
};
$("#close").onclick = () => dialog.close();
dialog.onclick = event => { if (event.target === dialog) dialog.close(); };
