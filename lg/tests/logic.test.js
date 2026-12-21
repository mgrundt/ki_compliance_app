import test from "node:test";
import assert from "node:assert/strict";
import {
  answersMatch,
  enoughMaterial,
  fitToMaterial,
  hintWithoutSolution,
  looksLikeBookPage,
} from "../public/js/logic.js";

test("leerer Stoff reicht nicht", () => {
  assert.equal(enoughMaterial(""), false);
  assert.equal(enoughMaterial("zu kurz"), false);
  assert.equal(
    enoughMaterial("Brüche haben einen Zähler und einen Nenner im Heft."),
    true,
  );
});

test("Buchseite wird erkannt, Hefttext nicht", () => {
  assert.equal(looksLikeBookPage("ISBN 123", false), true);
  assert.equal(looksLikeBookPage("Hefttext zu Brüchen", true), true);
  assert.equal(looksLikeBookPage("Zähler und Nenner im Heft", false), false);
});

test("Passung bleibt am Heft, ohne neuen Stoff", () => {
  const heft = "Brüche haben einen Zähler und einen Nenner.";
  assert.equal(fitToMaterial("Was ist der Nenner bei Brüchen?", heft), true);
  assert.equal(fitToMaterial("Photosynthese in der Regenwaldkunde", heft), false);
});

test("Antwortprüfung und Englisch-Strenge", () => {
  assert.equal(answersMatch("Nenner", "nenner", { subject: "Mathematik" }), true);
  assert.equal(
    answersMatch("nener", "nenner", { subject: "Englisch", strictness: 0 }),
    true,
  );
});

test("Hinweis enthält keine fertige Lösungspflicht", () => {
  const hint = hintWithoutSolution("Was ist der Nenner?", "Zähler und Nenner im Heft");
  assert.match(hint, /Stoff/);
  assert.doesNotMatch(hint, /fertige Lösung: Nenner/);
});
