export async function callService(state, payload) {
  if (!state.apiKey) {
    const error = new Error("NO_KEY");
    error.code = "NO_KEY";
    throw error;
  }
  if (!state.serviceAllowsDeletion || !state.processingReady) {
    const error = new Error("NO_SERVICE");
    error.code = "NO_SERVICE";
    throw error;
  }
  if (!state.serviceUrl) {
    const error = new Error("NO_SERVICE");
    error.code = "NO_SERVICE";
    throw error;
  }

  const response = await fetch(state.serviceUrl, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${state.apiKey}`,
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const error = new Error("SERVICE_FAIL");
    error.code = "SERVICE_FAIL";
    throw error;
  }
  return response.json();
}

export function blobToBase64(blob) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = String(reader.result || "");
      resolve(result.split(",")[1] || "");
    };
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(blob);
  });
}
