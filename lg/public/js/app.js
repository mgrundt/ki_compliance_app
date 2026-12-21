import {
  answersMatch,
  enoughMaterial,
  looksLikeBookPage,
  publicExercise,
  todayIso,
  uid,
} from "./logic.js";
import { blobToBase64, callService } from "./process.js";
import {
  defaultState,
  deletePhoto,
  getPhoto,
  hashSecret,
  loadState,
  putPhoto,
  saveState,
} from "./store.js";

const root = document.getElementById("app");

const ui = {
  screen: "boot",
  role: null,
  message: "",
  parentUnlocked: false,
  subjectId: null,
  photoUrl: null,
  currentExerciseId: null,
  playIndex: 0,
  answers: [],
  learnMode: false,
  gameTimer: false,
  matchLeft: null,
  setupDraft: {},
};

let state = defaultState();

function el(html) {
  root.innerHTML = html;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function header(extra = "") {
  return `
    <div class="top">
      <div class="brand">
        <img src="./icon.svg" alt="" />
        <h1>LG</h1>
      </div>
      ${extra}
    </div>
  `;
}

function subjectById(id) {
  return state.subjects.find((item) => item.id === id);
}

function materialById(id) {
  return state.materials.find((item) => item.id === id);
}

function exerciseById(id) {
  return state.exercises.find((item) => item.id === id);
}

function visibleExercises(subjectId) {
  return state.exercises.filter(
    (item) => item.subjectId === subjectId && publicExercise(item),
  );
}

async function persist() {
  await saveState(state);
}

function setMessage(text) {
  ui.message = text || "";
}

function messageBox() {
  return ui.message ? `<div class="notice">${escapeHtml(ui.message)}</div>` : "";
}

async function boot() {
  state = await loadState();
  ui.screen = state.setupComplete ? "start" : "setup";
  render();
}

function render() {
  const screens = {
    boot: renderBoot,
    setup: renderSetup,
    start: renderStart,
    childPin: renderChildPin,
    childHome: renderChildHome,
    subject: renderSubject,
    capture: renderCapture,
    review: renderReview,
    chooseType: renderChooseType,
    play: renderPlay,
    summary: renderSummary,
    parentGate: renderParentGate,
    parentHome: renderParentHome,
    parentExercise: renderParentExercise,
  };
  Promise.resolve((screens[ui.screen] || renderStart)()).catch(() => {
    setMessage("Etwas hat gerade nicht geklappt.");
  });
}

function renderBoot() {
  el(`${header()}<div class="card"><p>LG startet …</p></div>`);
}

function renderSetup() {
  el(`
    ${header()}
    <div class="card stack">
      <h2>LG einrichten</h2>
      <p>Die Eltern richten LG ein. Lea übt später mit ihrem eigenen Zugang.</p>
      <p class="small muted">LG ist ein privates Familienwerkzeug. Es gibt keine öffentlichen Profile.</p>
      <label>Eltern-Zugangswort
        <input id="parentSecret" type="password" autocomplete="new-password" value="${escapeHtml(ui.setupDraft.parentSecret || "")}" />
      </label>
      <label>Leas PIN
        <input id="childPin" type="password" inputmode="numeric" autocomplete="new-password" value="${escapeHtml(ui.setupDraft.childPin || "")}" />
      </label>
      <label class="row" style="font-weight:500">
        <input id="consent" type="checkbox" style="width:auto" ${ui.setupDraft.consent ? "checked" : ""} />
        Ich willige ein, dass Lea LG privat zum Üben nutzt.
      </label>
      <div class="notice small">
        Lea: LG ist zum Üben da. Einstellungen, Datenschutz und Löschen bleiben bei den Eltern.
      </div>
      <label>API-Schlüssel
        <input id="apiKey" type="password" autocomplete="off" value="${escapeHtml(ui.setupDraft.apiKey || "")}" />
      </label>
      <label>Adresse des Verarbeitungsdienstes
        <input id="serviceUrl" type="url" placeholder="https://" value="${escapeHtml(ui.setupDraft.serviceUrl || "")}" />
      </label>
      <div class="notice small">
        Foto und erkannter Text dürfen zur Verarbeitung das Smartphone verlassen.
        Speichern bleibt auf dem Smartphone.
        Fotos werden danach auf dem Smartphone gelöscht.
        Eine Kopie beim Anbieter muss nach der Verarbeitung gelöscht werden.
        Ein Dienst, der dieses Löschen nicht zulässt, wird nicht verwendet.
        Der Anbieter bleibt austauschbar und unbenannt.
      </div>
      <label class="row" style="font-weight:500">
        <input id="allowDelete" type="checkbox" style="width:auto" ${ui.setupDraft.allowDelete ? "checked" : ""} />
        Der genutzte Dienst lässt das Löschen der Kopie nach der Verarbeitung zu.
      </label>
      <label class="row" style="font-weight:500">
        <input id="ready" type="checkbox" style="width:auto" ${ui.setupDraft.ready ? "checked" : ""} />
        Zweck, Ort der Verarbeitung und Vertrag stehen fest. Kinderdaten werden nicht zum Training freigegeben, soweit das steuerbar ist.
      </label>
      ${messageBox()}
      <button id="saveSetup">Einrichten</button>
    </div>
  `);
  root.querySelector("#saveSetup").onclick = onSetup;
}

async function onSetup() {
  const parentSecret = root.querySelector("#parentSecret").value.trim();
  const childPin = root.querySelector("#childPin").value.trim();
  const consent = root.querySelector("#consent").checked;
  const apiKey = root.querySelector("#apiKey").value.trim();
  const serviceUrl = root.querySelector("#serviceUrl").value.trim();
  const allowDelete = root.querySelector("#allowDelete").checked;
  const ready = root.querySelector("#ready").checked;
  ui.setupDraft = { parentSecret, childPin, consent, apiKey, serviceUrl, allowDelete, ready };
  if (!parentSecret || !childPin) {
    setMessage("Bitte Eltern-Zugang und Leas PIN festlegen.");
    return render();
  }
  if (!consent) {
    setMessage("Ohne Einwilligung entstehen keine Übungen.");
    return render();
  }
  state.parentSecretHash = await hashSecret(parentSecret);
  state.childPinHash = await hashSecret(childPin);
  state.consent = true;
  state.apiKey = apiKey;
  state.serviceUrl = serviceUrl;
  state.serviceAllowsDeletion = allowDelete;
  state.processingReady = ready && allowDelete;
  state.setupComplete = true;
  await persist();
  setMessage(apiKey ? "" : "Ohne API-Schlüssel entstehen keine Übungen aus neuem Material.");
  ui.screen = "start";
  render();
}

function renderStart() {
  el(`
    ${header()}
    ${messageBox()}
    <div class="card stack">
      <h2>Hallo</h2>
      <p>Wer möchte LG öffnen?</p>
      <button id="goChild">Lea übt</button>
      <button id="goParent" class="secondary">Elternkonto</button>
    </div>
  `);
  root.querySelector("#goChild").onclick = () => {
    ui.screen = "childPin";
    setMessage("");
    render();
  };
  root.querySelector("#goParent").onclick = () => {
    ui.screen = "parentGate";
    setMessage("");
    render();
  };
}

function renderChildPin() {
  el(`
    ${header(`<button class="ghost" id="back">Zurück</button>`)}
    <div class="card stack">
      <h2>Dein Zugang</h2>
      <p>Gib deine PIN ein.</p>
      <input id="pin" type="password" inputmode="numeric" />
      ${messageBox()}
      <button id="openChild">Weiter</button>
    </div>
  `);
  root.querySelector("#back").onclick = () => {
    ui.screen = "start";
    render();
  };
  root.querySelector("#openChild").onclick = async () => {
    const pin = root.querySelector("#pin").value;
    const hash = await hashSecret(pin);
    if (hash !== state.childPinHash) {
      setMessage("Die PIN stimmt nicht. Versuch es noch einmal.");
      return render();
    }
    ui.role = "child";
    ui.screen = "childHome";
    setMessage("");
    render();
  };
}

function renderChildHome() {
  el(`
    ${header(`<button class="ghost" id="leave">Schließen</button>`)}
    ${messageBox()}
    <div class="card">
      <h2>Deine Fächer</h2>
      <p class="small muted">Wähle ein Fach. Danach fotografierst du dein Heft oder Arbeitsblatt.</p>
    </div>
    <div class="stack">
      ${state.subjects
        .map(
          (subject) => `
        <button class="subject" data-id="${subject.id}">
          <span>${escapeHtml(subject.name)}</span>
          <span class="muted">öffnen</span>
        </button>`,
        )
        .join("")}
    </div>
  `);
  root.querySelector("#leave").onclick = () => {
    ui.role = null;
    ui.screen = "start";
    render();
  };
  root.querySelectorAll(".subject").forEach((button) => {
    button.onclick = () => {
      ui.subjectId = button.dataset.id;
      ui.screen = "subject";
      setMessage("");
      render();
    };
  });
}

function renderSubject() {
  const subject = subjectById(ui.subjectId);
  const materials = state.materials.filter((item) => item.subjectId === ui.subjectId);
  const exercises = visibleExercises(ui.subjectId);
  el(`
    ${header(`<button class="ghost" id="back">Fächer</button>`)}
    ${messageBox()}
    <div class="card stack">
      <h2>${escapeHtml(subject?.name || "Fach")}</h2>
      <p>Fotografiere dein Heft oder Arbeitsblatt. Buchseiten kommen später.</p>
      <button id="newPhoto">Foto oder Bild</button>
    </div>
    <div class="card stack">
      <h3>Schon geübt</h3>
      ${
        exercises.length
          ? exercises
              .map(
                (exercise) => `
            <button class="secondary" data-ex="${exercise.id}">${escapeHtml(labelForType(exercise.type))} wiederholen</button>
            <button class="ghost" data-var="${exercise.materialId}">Neue Variante</button>`,
              )
              .join("")
          : `<p class="muted">${materials.length ? "Noch keine Übung." : "Noch kein Stoff. Ohne Heft gibt es keine Übung."}</p>`
      }
    </div>
  `);
  root.querySelector("#back").onclick = () => {
    ui.screen = "childHome";
    render();
  };
  root.querySelector("#newPhoto").onclick = () => {
    ui.screen = "capture";
    setMessage("");
    render();
  };
  root.querySelectorAll("[data-ex]").forEach((button) => {
    button.onclick = () => startPlay(button.dataset.ex, false);
  });
  root.querySelectorAll("[data-var]").forEach((button) => {
    button.onclick = () => createVariant(button.dataset.var);
  });
}

function labelForType(type) {
  return {
    quiz: "Quiz",
    lueckentext: "Lückentext",
    spiel: "Spiel",
    probeklausur: "Probeklausur",
  }[type] || "Übung";
}

function renderCapture() {
  el(`
    ${header(`<button class="ghost" id="abort">Abbrechen</button>`)}
    <div class="card stack">
      <h2>Heft oder Arbeitsblatt</h2>
      <div class="notice small">
        Fotografiere möglichst nur deinen eigenen Stoff.
        Keine Mitschülerinnen und Mitschüler, keine Klassenlisten, keine fremden Gesichter.
      </div>
      <video id="cam" class="photo hidden" autoplay playsinline></video>
      <canvas id="shot" class="hidden"></canvas>
      <input id="file" type="file" accept="image/*" capture="environment" />
      ${messageBox()}
      <div class="footer-actions">
        <button id="openCam" class="secondary">Kamera öffnen</button>
        <button id="take">Foto verwenden</button>
      </div>
    </div>
  `);
  const video = root.querySelector("#cam");
  root.querySelector("#abort").onclick = abortFlow;
  root.querySelector("#openCam").onclick = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
      video.srcObject = stream;
      video.classList.remove("hidden");
    } catch {
      setMessage("Die Kamera ist gerade nicht verfügbar. Du kannst ein Bild wählen.");
      render();
    }
  };
  root.querySelector("#take").onclick = async () => {
    const file = root.querySelector("#file").files[0];
    if (file) {
      await beginRecognition(file, file.name);
      return;
    }
    if (video.srcObject) {
      const canvas = root.querySelector("#shot");
      canvas.width = video.videoWidth || 640;
      canvas.height = video.videoHeight || 480;
      canvas.getContext("2d").drawImage(video, 0, 0);
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.9));
      await beginRecognition(blob, "kamera.jpg");
      return;
    }
    setMessage("Bitte zuerst ein Foto machen oder ein Bild wählen.");
    render();
  };
}

async function beginRecognition(blob, fileName) {
  if (!state.consent || !state.apiKey) {
    setMessage("Übungen aus neuem Material brauchen den API-Schlüssel der Eltern.");
    ui.screen = "subject";
    return render();
  }
  if (!state.serviceAllowsDeletion || !state.processingReady) {
    setMessage("Dieser Dienst wird nicht verwendet, weil das Löschen der Kopie nicht feststeht.");
    ui.screen = "subject";
    return render();
  }
  const photoId = uid("foto");
  await putPhoto(photoId, blob);
  state.pendingCapture = {
    photoId,
    subjectId: ui.subjectId,
    fileName,
    recognizedText: "",
    unreadable: [],
    uncertain: false,
    checked: false,
  };
  await persist();
  try {
    const imageBase64 = await blobToBase64(blob);
    const result = await callService(state, {
      auftrag: "erkennen",
      bildBase64: imageBase64,
      dateiname: fileName,
    });
    if (looksLikeBookPage(result.text, result.buchseite)) {
      state.pendingCapture = null;
      await persist();
      setMessage("Buchseiten kommen später. Bitte fotografiere ein Heft oder Arbeitsblatt.");
      ui.screen = "subject";
      return render();
    }
    state.pendingCapture.recognizedText = result.text || "";
    state.pendingCapture.unreadable = result.unleserlich || [];
    state.pendingCapture.uncertain = Boolean(result.unsicher);
    await persist();
    ui.screen = "review";
    setMessage(
      state.pendingCapture.unreadable.length || !enoughMaterial(state.pendingCapture.recognizedText)
        ? "Das Foto ist unscharf, unvollständig oder schlecht lesbar."
        : "",
    );
    render();
  } catch (error) {
    setMessage(error.code === "NO_KEY" ? "Übungen aus neuem Material brauchen den API-Schlüssel der Eltern." : "Die Erkennung hat gerade nicht geklappt.");
    ui.screen = "subject";
    render();
  }
}

async function renderReview() {
  const pending = state.pendingCapture;
  if (!pending) {
    ui.screen = "subject";
    return render();
  }
  const blob = await getPhoto(pending.photoId);
  if (ui.photoUrl) URL.revokeObjectURL(ui.photoUrl);
  ui.photoUrl = blob ? URL.createObjectURL(blob) : null;
  el(`
    ${header(`<button class="ghost" id="abort">Abbrechen</button>`)}
    <div class="card stack">
      <h2>Was LG gelesen hat</h2>
      <p class="small">Prüfe den Text, solange das Foto noch da ist. Das ist keine Freigabe der späteren Übung.</p>
      ${ui.photoUrl ? `<img class="photo" alt="Aufgenommenes Heft" src="${ui.photoUrl}" />` : ""}
      ${
        pending.unreadable.length
          ? `<div class="flag">Unleserlich: ${escapeHtml(pending.unreadable.join(" "))}</div>`
          : ""
      }
      <label>Erkannter Text
        <textarea id="text">${escapeHtml(pending.recognizedText)}</textarea>
      </label>
      ${messageBox()}
      <div class="footer-actions">
        <button id="again" class="secondary">Neu fotografieren</button>
        <button id="ok">Text ist geprüft</button>
      </div>
    </div>
  `);
  root.querySelector("#abort").onclick = abortFlow;
  root.querySelector("#again").onclick = async () => {
    ui.screen = "capture";
    render();
  };
  root.querySelector("#ok").onclick = confirmText;
}

async function confirmText() {
  const pending = state.pendingCapture;
  pending.recognizedText = root.querySelector("#text").value.trim();
  if (!enoughMaterial(pending.recognizedText)) {
    setMessage("Daraus entsteht keine Übung. Der Stoff ist leer oder zu kurz.");
    return renderReview();
  }
  const material = {
    id: uid("stoff"),
    subjectId: pending.subjectId,
    recognizedText: pending.recognizedText,
    date: todayIso(),
    photoId: pending.photoId,
  };
  state.materials.push(material);
  await deletePhoto(pending.photoId);
  material.photoId = null;
  state.pendingCapture = null;
  await persist();
  ui.materialId = material.id;
  ui.screen = "chooseType";
  setMessage("");
  render();
}

function renderChooseType() {
  el(`
    ${header(`<button class="ghost" id="abort">Abbrechen</button>`)}
    <div class="card stack">
      <h2>Was möchtest du üben?</h2>
      <button data-type="quiz">Quiz</button>
      <button data-type="lueckentext">Lückentext</button>
      <button data-type="spiel">Kleines Spiel</button>
      <button data-type="probeklausur">Probeklausur</button>
      ${messageBox()}
    </div>
  `);
  root.querySelector("#abort").onclick = abortFlow;
  root.querySelectorAll("[data-type]").forEach((button) => {
    button.onclick = () => createExercise(button.dataset.type, ui.materialId, false);
  });
}

async function createExercise(type, materialId, variant) {
  const material = materialById(materialId);
  if (!material || !enoughMaterial(material.recognizedText)) {
    setMessage("Zu diesem Fach gibt es noch keinen geprüften Stoff.");
    ui.screen = "subject";
    return render();
  }
  try {
    const result = await callService(state, {
      auftrag: variant ? "variante" : "uebung",
      art: type,
      stoff: material.recognizedText,
      fach: subjectById(material.subjectId)?.name,
    });
    if (!result.aufgaben?.length || result.passung === false) {
      setMessage(result.grund || "Daraus entsteht keine Übung. Lieber keine Übung als eine erfundene.");
      ui.screen = "subject";
      return render();
    }
    const exercise = {
      id: uid("uebung"),
      materialId: material.id,
      subjectId: material.subjectId,
      type,
      date: todayIso(),
      tasks: result.aufgaben,
      uncertain: Boolean(result.unsicher),
      discarded: false,
      reportedTaskIds: [],
      duration: result.dauerMinuten || null,
      instruction: result.anweisung || "Lies die Aufgabe und antworte selbst.",
      gameKind: result.spielart || null,
    };
    state.exercises.push(exercise);
    await persist();
    startPlay(exercise.id, type === "probeklausur");
  } catch {
    setMessage("Die Übung konnte gerade nicht entstehen.");
    ui.screen = "subject";
    render();
  }
}

async function createVariant(materialId) {
  await createExercise("quiz", materialId, true);
}

function startPlay(exerciseId, examMode) {
  ui.currentExerciseId = exerciseId;
  ui.playIndex = 0;
  ui.answers = [];
  ui.learnMode = false;
  ui.examMode = examMode;
  ui.screen = "play";
  setMessage("");
  render();
}

function currentTask() {
  const exercise = exerciseById(ui.currentExerciseId);
  return exercise?.tasks?.[ui.playIndex];
}

function renderPlay() {
  const exercise = exerciseById(ui.currentExerciseId);
  if (!exercise || exercise.discarded) {
    ui.screen = "subject";
    return render();
  }
  const task = currentTask();
  const isExam = exercise.type === "probeklausur";
  const showHelp = !isExam || ui.learnMode;
  el(`
    ${header(`<button class="ghost" id="abort">Abbrechen</button>`)}
    <div class="card stack">
      ${isExam ? `<div class="flag">Übung, keine echte Klassenarbeit</div>` : ""}
      ${exercise.uncertain ? `<div class="flag">Diese Übung ist unsicher gekennzeichnet.</div>` : ""}
      <h2>${escapeHtml(labelForType(exercise.type))}</h2>
      <p>${escapeHtml(exercise.instruction)}</p>
      ${isExam && exercise.duration ? `<p class="small muted">Geschätzte Dauer: ${exercise.duration} Minuten</p>` : ""}
      ${
        isExam
          ? `<label class="row" style="font-weight:500"><input id="learn" type="checkbox" style="width:auto" ${ui.learnMode ? "checked" : ""}/> Lernmodus</label>`
          : ""
      }
      ${exercise.type === "spiel" ? `<label class="row" style="font-weight:500"><input id="timer" type="checkbox" style="width:auto" ${ui.gameTimer ? "checked" : ""}/> Zeitdruck (abschaltbar)</label>` : ""}
      <div class="progress"><span style="width:${((ui.playIndex + 1) / exercise.tasks.length) * 100}%"></span></div>
      ${renderTask(task, exercise)}
      ${messageBox()}
      <div class="footer-actions">
        ${showHelp ? `<button id="hint" class="secondary">Hinweis</button>` : ""}
        <button id="report" class="ghost">Melden</button>
        <button id="submit">Antwort prüfen</button>
      </div>
    </div>
  `);
  root.querySelector("#abort").onclick = abortFlow;
  const learn = root.querySelector("#learn");
  if (learn) {
    learn.onchange = () => {
      ui.learnMode = learn.checked;
      render();
    };
  }
  const timer = root.querySelector("#timer");
  if (timer) timer.onchange = () => { ui.gameTimer = timer.checked; };
  const hint = root.querySelector("#hint");
  if (hint) hint.onclick = askHint;
  root.querySelector("#report").onclick = reportTask;
  root.querySelector("#submit").onclick = submitAnswer;
  bindChoices();
}

function renderTask(task, exercise) {
  if (!task) return "<p>Keine Aufgabe.</p>";
  if (task.art === "auswahl") {
    return `
      <p><strong>${escapeHtml(task.anweisung)}</strong></p>
      <p>${escapeHtml(task.frage)}</p>
      <div class="choices">
        ${task.auswahl.map((choice) => `<button class="choice" data-choice="${escapeHtml(choice)}">${escapeHtml(choice)}</button>`).join("")}
      </div>
    `;
  }
  if (task.art === "luecke") {
    return `
      <p><strong>${escapeHtml(task.anweisung)}</strong></p>
      <p>${escapeHtml(task.satz)}</p>
      <input id="answer" />
    `;
  }
  if (task.art === "zuordnen") {
    return `
      <p><strong>${escapeHtml(task.anweisung)}</strong></p>
      <div class="memory">
        ${exercise.tasks
          .map(
            (item) => `
          <button class="tile" data-match="${escapeHtml(item.begriff)}">${escapeHtml(item.begriff)}</button>
          <button class="tile" data-match="${escapeHtml(item.loesung)}">${escapeHtml(item.erklaerung)}</button>`,
          )
          .join("")}
      </div>
    `;
  }
  return `
    <p><strong>${escapeHtml(task.anweisung)}</strong></p>
    <p>${escapeHtml(task.frage || "")}</p>
    <input id="answer" />
  `;
}

function bindChoices() {
  root.querySelectorAll("[data-choice]").forEach((button) => {
    button.onclick = () => {
      root.querySelectorAll("[data-choice]").forEach((item) => item.classList.remove("selected"));
      button.classList.add("selected");
      ui.pendingChoice = button.dataset.choice;
    };
  });
  root.querySelectorAll("[data-match]").forEach((button) => {
    button.onclick = () => {
      if (!ui.matchLeft) {
        ui.matchLeft = button.dataset.match;
        button.classList.add("selected");
        return;
      }
      ui.pendingChoice = button.dataset.match;
      ui.matchLeft = null;
    };
  });
}

function readAnswer() {
  const input = root.querySelector("#answer");
  if (input) return input.value;
  return ui.pendingChoice || "";
}

async function submitAnswer() {
  const exercise = exerciseById(ui.currentExerciseId);
  const task = currentTask();
  const given = readAnswer();
  if (!given) {
    setMessage("Bitte antworte zuerst selbst.");
    return render();
  }
  const subject = subjectById(exercise.subjectId)?.name;
  const ok = answersMatch(given, task.loesung, { subject, strictness: state.englishStrictness });
  ui.answers.push({ taskId: task.id, given, ok, uncertain: exercise.uncertain });
  const examHide = exercise.type === "probeklausur" && !ui.learnMode;
  if (!examHide) {
    setMessage(`${ok ? "Das passt." : "Das passt noch nicht."} ${task.erklaerung || ""}`);
  } else {
    setMessage("Antwort gespeichert.");
  }
  if (ui.playIndex + 1 >= exercise.tasks.length) {
    ui.screen = "summary";
    render();
    return;
  }
  ui.playIndex += 1;
  ui.pendingChoice = "";
  render();
}

async function askHint() {
  const exercise = exerciseById(ui.currentExerciseId);
  const material = materialById(exercise.materialId);
  const task = currentTask();
  const question = task?.frage || task?.satz || "Hilfe zum Stoff";
  try {
    const result = await callService(state, {
      auftrag: "hinweis",
      frage: question,
      stoff: material?.recognizedText || "",
    });
    setMessage(result.text || "Schau noch einmal in den Stoff.");
  } catch {
    setMessage("Schau noch einmal in den Stoff. Eine fertige Lösung gibt es hier nicht.");
  }
  render();
}

async function reportTask() {
  const exercise = exerciseById(ui.currentExerciseId);
  const task = currentTask();
  state.reports.push({
    id: uid("meldung"),
    exerciseId: exercise.id,
    taskId: task.id,
    date: todayIso(),
  });
  exercise.reportedTaskIds = [...new Set([...(exercise.reportedTaskIds || []), task.id])];
  await persist();
  setMessage("Danke. Die Aufgabe ist gemeldet.");
  render();
}

function renderSummary() {
  const exercise = exerciseById(ui.currentExerciseId);
  const right = ui.answers.filter((item) => item.ok).length;
  const unsure = ui.answers.filter((item) => item.uncertain || !item.ok).length;
  el(`
    ${header()}
    <div class="card stack">
      <h2>Kurzer Überblick</h2>
      ${exercise?.type === "probeklausur" ? `<div class="flag">Übung, keine echte Klassenarbeit</div>` : ""}
      <p>Richtig: ${right}</p>
      <p>Unsicher oder nochmal anschauen: ${unsure}</p>
      <p class="small muted">Das ist keine Schulnote.</p>
      <button id="again">Nochmal üben</button>
      <button id="home" class="secondary">Zurück zum Fach</button>
    </div>
  `);
  root.querySelector("#again").onclick = () => startPlay(exercise.id, exercise.type === "probeklausur");
  root.querySelector("#home").onclick = () => {
    setMessage("");
    ui.screen = "subject";
    render();
  };
}

async function abortFlow() {
  setMessage("Der Vorgang wurde abgebrochen.");
  ui.screen = ui.role === "child" ? "subject" : "start";
  render();
}

function renderParentGate() {
  el(`
    ${header(`<button class="ghost" id="back">Zurück</button>`)}
    <div class="card stack">
      <h2>Elternkonto</h2>
      <input id="secret" type="password" />
      ${messageBox()}
      <button id="open">Öffnen</button>
    </div>
  `);
  root.querySelector("#back").onclick = () => {
    ui.screen = "start";
    render();
  };
  root.querySelector("#open").onclick = async () => {
    const hash = await hashSecret(root.querySelector("#secret").value);
    if (hash !== state.parentSecretHash) {
      setMessage("Das Elternkonto bleibt geschlossen.");
      return render();
    }
    ui.parentUnlocked = true;
    ui.role = "parent";
    ui.screen = "parentHome";
    setMessage("");
    render();
  };
}

function originText(exercise) {
  const material = materialById(exercise.materialId);
  const subject = subjectById(exercise.subjectId);
  if (!material) return "Herkunft nicht mehr vorhanden.";
  return `${material.recognizedText} · ${subject?.name || ""} · ${material.date}`;
}

function renderParentHome() {
  el(`
    ${header(`<button class="ghost" id="leave">Schließen</button>`)}
    ${messageBox()}
    <div class="card stack">
      <h2>Elternkonto</h2>
      <p class="small">Eine Stichprobe reicht. Lea muss nicht auf eine Freigabe warten.</p>
      <label>API-Schlüssel
        <input id="apiKey" type="password" value="${state.apiKey ? "********" : ""}" />
      </label>
      <label>Adresse des Verarbeitungsdienstes
        <input id="serviceUrl" value="${escapeHtml(state.serviceUrl)}" />
      </label>
      <label>Strenge bei Englisch
        <input id="strict" type="number" value="${escapeHtml(state.englishStrictness)}" />
      </label>
      <p class="small muted">${state.apiKey ? "Ein Schlüssel ist eingetragen." : "Es ist kein API-Schlüssel eingetragen. Ohne Schlüssel entstehen keine Übungen aus neuem Material."}</p>
      <p class="small">${state.serviceAllowsDeletion ? "Der Dienst darf verwendet werden, weil das Löschen der Kopie zugelassen ist." : "Es wird kein Dienst verwendet, weil das Löschen der Kopie nicht feststeht."}</p>
      <button id="saveParent">Einstellungen speichern</button>
    </div>
    <div class="card stack">
      <h3>Fächer</h3>
      ${state.subjects.map((subject) => `<label>${escapeHtml(subject.name)}<input data-rename="${subject.id}" value="${escapeHtml(subject.name)}" /></label>`).join("")}
      <label>Neues Fach
        <input id="newSubject" />
      </label>
      <button id="addSubject" class="secondary">Fach anlegen</button>
    </div>
    <div class="card stack">
      <h3>Gemeldete Aufgaben</h3>
      ${
        state.reports.length
          ? state.reports.map((report) => `<p class="small">Meldung zu Übung ${escapeHtml(report.exerciseId)}</p>`).join("")
          : `<p class="muted">Keine Meldungen.</p>`
      }
    </div>
    <div class="card stack">
      <h3>Übungen und Herkunft</h3>
      ${
        state.exercises.length
          ? state.exercises
              .map(
                (exercise) => `
            <button class="secondary" data-open="${exercise.id}">
              ${escapeHtml(labelForType(exercise.type))} · ${exercise.uncertain ? "unsicher" : "Stichprobe"}
            </button>`,
              )
              .join("")
          : `<p class="muted">Noch keine Übungen.</p>`
      }
    </div>
    <div class="card stack">
      <h3>Erkannter Text</h3>
      ${
        state.materials.length
          ? state.materials
              .map(
                (material) => `
            <p class="small">${escapeHtml(material.recognizedText)}</p>
            <button class="ghost" data-del-mat="${material.id}">Text löschen</button>`,
              )
              .join("")
          : `<p class="muted">Kein erkannter Text gespeichert.</p>`
      }
    </div>
  `);
  root.querySelector("#leave").onclick = () => {
    ui.parentUnlocked = false;
    ui.role = null;
    ui.screen = "start";
    render();
  };
  root.querySelector("#saveParent").onclick = async () => {
    const key = root.querySelector("#apiKey").value.trim();
    if (key && key !== "********") state.apiKey = key;
    state.serviceUrl = root.querySelector("#serviceUrl").value.trim();
    state.englishStrictness = Number(root.querySelector("#strict").value);
    await persist();
    setMessage("Gespeichert.");
    render();
  };
  root.querySelector("#addSubject").onclick = async () => {
    const name = root.querySelector("#newSubject").value.trim();
    if (!name) return;
    state.subjects.push({ id: uid("fach"), name });
    await persist();
    render();
  };
  root.querySelectorAll("[data-rename]").forEach((input) => {
    input.onchange = async () => {
      const subject = subjectById(input.dataset.rename);
      if (subject) subject.name = input.value.trim() || subject.name;
      await persist();
    };
  });
  root.querySelectorAll("[data-open]").forEach((button) => {
    button.onclick = () => {
      ui.currentExerciseId = button.dataset.open;
      ui.screen = "parentExercise";
      render();
    };
  });
  root.querySelectorAll("[data-del-mat]").forEach((button) => {
    button.onclick = async () => {
      const id = button.dataset.delMat;
      state.materials = state.materials.filter((item) => item.id !== id);
      await persist();
      render();
    };
  });
}

function renderParentExercise() {
  const exercise = exerciseById(ui.currentExerciseId);
  if (!exercise) {
    ui.screen = "parentHome";
    return render();
  }
  el(`
    ${header(`<button class="ghost" id="back">Elternkonto</button>`)}
    <div class="card stack">
      <h2>Stichprobe</h2>
      ${exercise.uncertain ? `<div class="flag">Unsicher gekennzeichnet</div>` : ""}
      ${exercise.type === "probeklausur" ? `<div class="flag">Übung, keine echte Klassenarbeit</div>` : ""}
      <p><strong>Herkunft:</strong> ${escapeHtml(originText(exercise))}</p>
      <p class="small muted">Nach dem Löschen des Fotos bleibt erkannter Text plus Fach und Datum. Ein Fotoarchiv gibt es nicht.</p>
      ${exercise.tasks
        .map(
          (task, index) => `
        <label>Aufgabe ${index + 1}
          <textarea data-task="${task.id}">${escapeHtml(task.frage || task.satz || task.begriff || "")}</textarea>
        </label>`,
        )
        .join("")}
      <div class="footer-actions">
        <button id="saveEx">Änderung speichern</button>
        <button id="dropEx" class="secondary">Verwerfen</button>
        <button id="delEx" class="ghost">Übung löschen</button>
      </div>
    </div>
  `);
  root.querySelector("#back").onclick = () => {
    ui.screen = "parentHome";
    render();
  };
  root.querySelector("#saveEx").onclick = async () => {
    root.querySelectorAll("[data-task]").forEach((area) => {
      const task = exercise.tasks.find((item) => item.id === area.dataset.task);
      if (!task) return;
      if (task.frage) task.frage = area.value;
      else if (task.satz) task.satz = area.value;
      else task.begriff = area.value;
    });
    await persist();
    setMessage("Änderung gespeichert. Bei Abweichung gilt das Heft.");
    ui.screen = "parentHome";
    render();
  };
  root.querySelector("#dropEx").onclick = async () => {
    exercise.discarded = true;
    await persist();
    ui.screen = "parentHome";
    render();
  };
  root.querySelector("#delEx").onclick = async () => {
    state.exercises = state.exercises.filter((item) => item.id !== exercise.id);
    await persist();
    ui.screen = "parentHome";
    render();
  };
}

boot();
