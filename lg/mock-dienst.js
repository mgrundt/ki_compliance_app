import http from "node:http";

const port = Number(process.env.LG_MOCK_PORT || 4174);

function tokens(text) {
  return String(text || "")
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s]/gu, " ")
    .split(/\s+/)
    .filter((part) => part.length > 2);
}

function sentences(text) {
  return String(text || "")
    .split(/[.!?\n]+/)
    .map((part) => part.trim())
    .filter((part) => part.length > 8);
}

function recognize(body) {
  const hint = String(body.hinweisText || body.dateiname || "").toLowerCase();
  if (hint.includes("buchseite") || hint.includes("isbn")) {
    return { buchseite: true, text: "", unleserlich: [], unsicher: false };
  }
  if (hint.includes("unscharf") || hint.includes("leer") || !body.bildBase64) {
    return {
      buchseite: false,
      text: hint.includes("leer") ? "" : "Ein Teil ist [unleserlich].",
      unleserlich: ["Ein Teil ist unleserlich."],
      unsicher: true,
    };
  }
  const text =
    body.erkannterTextVorschlag ||
    "Brüche haben einen Zähler und einen Nenner. Der Nenner sagt, in wie viele Teile geteilt wird. Ein Halb ist ein Teil von zwei. Beispiel: 1/2 plus 1/2 ergibt 1.";
  return { buchseite: false, text, unleserlich: [], unsicher: false };
}

function quizFrom(text, variant) {
  const parts = sentences(text);
  const first = parts[0] || text;
  const second = parts[1] || first;
  const swap = variant ? second : first;
  return {
    unsicher: false,
    aufgaben: [
      {
        id: "q1",
        art: "auswahl",
        anweisung: "Wähle die passende Antwort.",
        frage: variant ? `Was gehört zum Stoff: ${swap}` : `Was steht im Stoff: ${first}`,
        auswahl: [swap, "Ein Satz, der nicht im Heft steht.", "Eine erfundene Regel."],
        loesung: swap,
        erklaerung: "Die Antwort kommt aus dem geprüften Hefttext.",
      },
      {
        id: "q2",
        art: "frei",
        anweisung: "Antworte kurz mit eigenen Worten.",
        frage: variant ? "Nenne einen Begriff aus dem Stoff." : "Worum geht es in deinem Stoff?",
        loesung: tokens(text)[0] || "Stoff",
        erklaerung: "Wichtig ist der Begriff aus dem Heft, nicht eine neue Regel.",
      },
    ],
  };
}

function clozeFrom(text) {
  const words = tokens(text);
  const key = words[0] || "stoff";
  const sentence = sentences(text)[0] || text;
  const luecke = sentence.replace(new RegExp(key, "i"), "_____");
  return {
    unsicher: false,
    aufgaben: [
      {
        id: "l1",
        art: "luecke",
        anweisung: "Fülle die Lücke mit einem Wort aus dem Stoff.",
        satz: luecke.includes("_____") ? luecke : `${sentence} _____`,
        loesung: key,
        erklaerung: "Das Wort steht so in deinem Heft.",
      },
    ],
  };
}

function gameFrom(text) {
  const words = [...new Set(tokens(text))].slice(0, 4);
  if (words.length < 2) return { unsicher: true, aufgaben: [], grund: "Zu wenig Stoff für ein Spiel." };
  return {
    unsicher: false,
    spielart: "zuordnen",
    aufgaben: words.map((word, index) => ({
      id: `s${index + 1}`,
      art: "zuordnen",
      anweisung: "Ordne den Begriff der passenden Erklärung zu.",
      begriff: word,
      erklaerung: `Begriff aus dem Heft: ${word}`,
      loesung: word,
    })),
  };
}

function examFrom(text) {
  if (tokens(text).length < 8) {
    return { unsicher: true, aufgaben: [], grund: "Zu wenig Stoff für eine Probeklausur." };
  }
  const quiz = quizFrom(text, false);
  const cloze = clozeFrom(text);
  return {
    unsicher: false,
    dauerMinuten: 15,
    anweisung: "Bearbeite die Aufgaben ruhig. Das ist eine Übung, keine echte Klassenarbeit.",
    aufgaben: [...quiz.aufgaben, ...cloze.aufgaben],
  };
}

function fit(exerciseText, material) {
  const source = new Set(tokens(material));
  const used = tokens(exerciseText);
  const overlap = used.filter((token) => source.has(token)).length;
  return used.length > 0 && overlap / used.length >= 0.2;
}

const server = http.createServer(async (req, res) => {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization");
  res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
  if (req.method === "OPTIONS") {
    res.writeHead(204);
    res.end();
    return;
  }
  if (req.method !== "POST") {
    res.writeHead(405);
    res.end();
    return;
  }
  const auth = req.headers.authorization || "";
  if (!auth.startsWith("Bearer ") || auth.slice(7).trim() === "") {
    res.writeHead(401, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ fehler: "Schlüssel fehlt" }));
    return;
  }

  const chunks = [];
  for await (const chunk of req) chunks.push(chunk);
  const body = JSON.parse(Buffer.concat(chunks).toString("utf8") || "{}");
  let result = { loeschenKopieMoeglich: true };

  if (body.auftrag === "faehigkeit") {
    result = { loeschenKopieMoeglich: body.dienstOhneLoeschen ? false : true };
  } else if (body.auftrag === "erkennen") {
    result = { ...result, ...recognize(body) };
  } else if (body.auftrag === "uebung" || body.auftrag === "variante") {
    const text = body.stoff || "";
    const variant = body.auftrag === "variante";
    if (tokens(text).length < 8) {
      result = { ...result, unsicher: true, aufgaben: [], grund: "Zu wenig Stoff." };
    } else if (body.art === "lueckentext") result = { ...result, ...clozeFrom(text) };
    else if (body.art === "spiel") result = { ...result, ...gameFrom(text) };
    else if (body.art === "probeklausur") result = { ...result, ...examFrom(text) };
    else result = { ...result, ...quizFrom(text, variant) };
    const joined = JSON.stringify(result.aufgaben || []);
    result.passung = fit(joined, text);
    if (!result.passung) {
      result.aufgaben = [];
      result.grund = "Die Übung passt nicht zum Heft.";
    }
  } else if (body.auftrag === "hinweis") {
    const frage = String(body.frage || "");
    if (/(freundin|traurig|angst)/i.test(frage)) {
      result = { ...result, ausserhalb: true, text: "Das gehört nicht zum Lernen. Frag bitte deine Eltern." };
    } else if (/(lösung|loesung|ergebnis fertig)/i.test(frage)) {
      result = {
        ...result,
        text: "Ich gebe keine fertige Lösung. Schau auf die Wörter in deinem Heft und sag, was du schon weißt.",
      };
    } else {
      result = {
        ...result,
        text: "Lies den Satz noch einmal. Welches Wort aus dem Heft passt zur Frage?",
      };
    }
  } else {
    result = { ...result, fehler: "Unbekannter Auftrag" };
  }

  res.writeHead(200, { "Content-Type": "application/json" });
  res.end(JSON.stringify(result));
});

server.listen(port, "0.0.0.0", () => {
  console.log(`LG-Prüfstand läuft auf http://127.0.0.1:${port}`);
});
