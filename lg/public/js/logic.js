export function uid(prefix = "id") {
  return `${prefix}-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
}

export function todayIso() {
  return new Date().toISOString().slice(0, 10);
}

export function normalizeText(value) {
  return String(value || "")
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s]/gu, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function tokens(value) {
  return normalizeText(value).split(" ").filter((part) => part.length > 2);
}

export function enoughMaterial(text) {
  return tokens(text).length >= 8;
}

export function looksLikeBookPage(text, flag) {
  if (flag) return true;
  const raw = String(text || "").toLowerCase();
  return /\bisbn\b/.test(raw) || /schulbuchseite/.test(raw);
}

function tokenFits(token, source) {
  if (source.has(token)) return true;
  for (const item of source) {
    if (token.startsWith(item) || item.startsWith(token)) return true;
  }
  return false;
}

export function fitToMaterial(exerciseText, materialText) {
  const source = new Set(tokens(materialText));
  const used = tokens(exerciseText);
  if (!used.length || !source.size) return false;
  const overlap = used.filter((token) => tokenFits(token, source)).length;
  return overlap / used.length >= 0.25;
}

export function levenshtein(a, b) {
  const s = String(a);
  const t = String(b);
  const rows = Array.from({ length: s.length + 1 }, (_, i) => [i]);
  for (let j = 1; j <= t.length; j += 1) rows[0][j] = j;
  for (let i = 1; i <= s.length; i += 1) {
    for (let j = 1; j <= t.length; j += 1) {
      const cost = s[i - 1] === t[j - 1] ? 0 : 1;
      rows[i][j] = Math.min(rows[i - 1][j] + 1, rows[i][j - 1] + 1, rows[i - 1][j - 1] + cost);
    }
  }
  return rows[s.length][t.length];
}

export function answersMatch(given, expected, { subject, strictness } = {}) {
  const a = normalizeText(given);
  const b = normalizeText(expected);
  if (!a || !b) return false;
  if (a === b) return true;
  if (subject === "Englisch") {
    const level = Number(strictness);
    const tolerance = Number.isFinite(level) ? Math.max(0, 3 - Math.round(level)) : 1;
    return levenshtein(a, b) <= tolerance;
  }
  return a === b || levenshtein(a, b) <= 1;
}

export function hintWithoutSolution(question, material) {
  const words = tokens(material).slice(0, 6).join(", ");
  return `Schau noch einmal in den Stoff. Achte auf: ${words || "die Wörter aus deinem Heft"}. Die Frage war: ${question}`;
}

export function isOffLearningTopic(text) {
  const raw = normalizeText(text);
  return /(freundin|traurig|angst|streit zuhause|geheimnis)/.test(raw);
}

export function publicExercise(exercise) {
  return exercise && !exercise.discarded;
}
