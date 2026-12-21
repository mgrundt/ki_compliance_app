const DB_NAME = "lg-local";
const DB_VERSION = 1;

function openDb() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains("kv")) db.createObjectStore("kv");
      if (!db.objectStoreNames.contains("photos")) db.createObjectStore("photos");
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function withStore(name, mode, fn) {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(name, mode);
    const store = tx.objectStore(name);
    const result = fn(store);
    tx.oncomplete = () => resolve(result?.result ?? result);
    tx.onerror = () => reject(tx.error);
  });
}

export async function getKv(key, fallback = null) {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction("kv", "readonly");
    const req = tx.objectStore("kv").get(key);
    req.onsuccess = () => resolve(req.result === undefined ? fallback : req.result);
    req.onerror = () => reject(req.error);
  });
}

export async function setKv(key, value) {
  await withStore("kv", "readwrite", (store) => store.put(value, key));
}

export async function putPhoto(id, blob) {
  await withStore("photos", "readwrite", (store) => store.put(blob, id));
}

export async function getPhoto(id) {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction("photos", "readonly");
    const req = tx.objectStore("photos").get(id);
    req.onsuccess = () => resolve(req.result || null);
    req.onerror = () => reject(req.error);
  });
}

export async function deletePhoto(id) {
  await withStore("photos", "readwrite", (store) => store.delete(id));
}

export async function listPhotoIds() {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction("photos", "readonly");
    const req = tx.objectStore("photos").getAllKeys();
    req.onsuccess = () => resolve(req.result || []);
    req.onerror = () => reject(req.error);
  });
}

export const defaultState = () => ({
  setupComplete: false,
  consent: false,
  parentSecretHash: "",
  childPinHash: "",
  apiKey: "",
  serviceUrl: "",
  serviceAllowsDeletion: false,
  processingReady: false,
  englishStrictness: 1,
  subjects: [
    { id: "mathe", name: "Mathematik" },
    { id: "englisch", name: "Englisch" },
  ],
  materials: [],
  exercises: [],
  reports: [],
  pendingCapture: null,
});

export async function loadState() {
  const saved = await getKv("state", null);
  return saved ? { ...defaultState(), ...saved } : defaultState();
}

export async function saveState(state) {
  const copy = { ...state };
  await setKv("state", copy);
}

export async function hashSecret(value) {
  const data = new TextEncoder().encode(String(value));
  const digest = await crypto.subtle.digest("SHA-256", data);
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
