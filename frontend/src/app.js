const payload = {
  LIMIT_BAL: 20000,
  SEX: 2,
  EDUCATION: 2,
  MARRIAGE: 1,
  AGE: 24,
  PAY_0: -1,
  PAY_2: -1,
  PAY_3: 0,
  PAY_4: 0,
  PAY_5: 0,
  PAY_6: 0,
  BILL_AMT1: 3913,
  BILL_AMT2: 3102,
  BILL_AMT3: 689,
  BILL_AMT4: 0,
  BILL_AMT5: 0,
  BILL_AMT6: 0,
  PAY_AMT1: 0,
  PAY_AMT2: 689,
  PAY_AMT3: 0,
  PAY_AMT4: 0,
  PAY_AMT5: 0,
  PAY_AMT6: 0
};

const apiUrl = (window.APP_CONFIG && window.APP_CONFIG.API_URL) || "http://localhost:8000";

const textarea = document.getElementById("payload");
const responseEl = document.getElementById("response");
const statusEl = document.getElementById("status");
const button = document.getElementById("send");

textarea.value = JSON.stringify(payload, null, 2);

const setStatus = (text) => {
  statusEl.textContent = text;
};

button.addEventListener("click", async () => {
  setStatus("Running...");
  responseEl.textContent = "{}";
  let body;
  try {
    body = JSON.parse(textarea.value);
  } catch (err) {
    setStatus("Invalid JSON");
    return;
  }

  try {
    const res = await fetch(`${apiUrl}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });

    const data = await res.json();
    responseEl.textContent = JSON.stringify(data, null, 2);
    setStatus(res.ok ? "OK" : `Error ${res.status}`);
  } catch (err) {
    setStatus("Request failed");
  }
});
