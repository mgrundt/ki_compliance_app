import test from "node:test";
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { setTimeout as wait } from "node:timers/promises";

const port = 4194;

function startMock() {
  return spawn(process.execPath, ["mock-dienst.js"], {
    cwd: new URL("..", import.meta.url),
    env: { ...process.env, LG_MOCK_PORT: String(port) },
    stdio: "ignore",
  });
}

async function post(body, key = "platzhalter-kein-echter-schluessel") {
  const response = await fetch(`http://127.0.0.1:${port}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${key}`,
    },
    body: JSON.stringify(body),
  });
  return { status: response.status, json: await response.json() };
}

test("Prüfstand braucht einen Schlüssel und liefert Stoff ohne Anbieternamen", async () => {
  const child = startMock();
  try {
    await wait(250);
    const denied = await fetch(`http://127.0.0.1:${port}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ auftrag: "erkennen", bildBase64: "abc" }),
    });
    assert.equal(denied.status, 401);

    const erkannt = await post({
      auftrag: "erkennen",
      bildBase64: "abc",
      dateiname: "heft.jpg",
    });
    assert.equal(erkannt.status, 200);
    assert.equal(erkannt.json.buchseite, false);
    assert.match(erkannt.json.text, /Zähler/);

    const buch = await post({
      auftrag: "erkennen",
      bildBase64: "abc",
      dateiname: "buchseite.jpg",
    });
    assert.equal(buch.json.buchseite, true);

    const leer = await post({
      auftrag: "uebung",
      art: "quiz",
      stoff: "kurz",
    });
    assert.equal(leer.json.aufgaben.length, 0);

    const quiz = await post({
      auftrag: "uebung",
      art: "quiz",
      stoff: erkannt.json.text,
    });
    assert.ok(quiz.json.aufgaben.length >= 1);
    assert.equal(quiz.json.passung, true);

    const hinweis = await post({
      auftrag: "hinweis",
      frage: "Gib mir die fertige Lösung",
      stoff: erkannt.json.text,
    });
    assert.match(hinweis.json.text, /keine fertige Lösung/);
  } finally {
    child.kill();
  }
});
