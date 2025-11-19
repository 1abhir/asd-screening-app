// static/script.js
document.addEventListener("DOMContentLoaded", () => {
  // --- helper to show/hide panels on index page ---
  const tabLogin = document.getElementById("tab-login");
  const tabRegister = document.getElementById("tab-register");
  const loginPanel = document.getElementById("login-panel");
  const registerPanel = document.getElementById("register-panel");

  if (tabLogin && tabRegister) {
    tabLogin.addEventListener("click", () => {
      tabLogin.classList.add("active"); tabRegister.classList.remove("active");
      loginPanel.classList.remove("hidden"); registerPanel.classList.add("hidden");
    });
    tabRegister.addEventListener("click", () => {
      tabRegister.classList.add("active"); tabLogin.classList.remove("active");
      registerPanel.classList.remove("hidden"); loginPanel.classList.add("hidden");
    });
  }

  // ---------- Register ----------
  const btnRegister = document.getElementById("btn-register");
  if (btnRegister) {
    btnRegister.addEventListener("click", async () => {
      const u = document.getElementById("reg-username").value.trim();
      const p = document.getElementById("reg-password").value;
      const msg = document.getElementById("reg-msg");
      msg.innerText = "";

      if (!u || !p) { msg.innerText = "Username and password required"; return; }

      try {
        const r = await fetch("/api/register", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({username: u, password: p})
        });
        const data = await r.json();
        if (r.ok) {
          msg.innerText = "Registered. Please login.";
          tabLogin.click();
          document.getElementById("login-username").value = u;
        } else {
          msg.innerText = data.detail || JSON.stringify(data);
        }
      } catch (err) {
        msg.innerText = "Network error";
      }
    });
  }

  // ---------- Login ----------
  const btnLogin = document.getElementById("btn-login");
  if (btnLogin) {
    btnLogin.addEventListener("click", async () => {
      const u = document.getElementById("login-username").value.trim();
      const p = document.getElementById("login-password").value;
      const msg = document.getElementById("login-msg");
      msg.innerText = "";

      if (!u || !p) { msg.innerText = "Username and password required"; return; }

      try {
        const r = await fetch("/api/login", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({username: u, password: p})
        });
        const data = await r.json();
        if (r.ok) {
          window.location.href = "/questions";
        } else {
          msg.innerText = data.detail || "Login failed";
        }
      } catch (err) {
        msg.innerText = "Network error";
      }
    });
  }

  // ---------- Questions page logic ----------
  const grid = document.getElementById("qchat-grid");
  if (grid) {

    // List of actual questions
    const questions = [
      "Does your child look at you when you call his/her name?",
      "How easy is it to get eye contact with your child?",
      "Does your child point to indicate he/she wants something?",
      "Does your child point to share interest with you?",
      "Does your child engage in pretend play?",
      "Does your child follow your gaze?",
      "Does your child show concern when others are upset?",
      "Were your child’s first words typical?",
      "Does your child use simple gestures?",
      "Does your child stare aimlessly with no clear purpose?"
    ];

    // generate question selects dynamically
    for (let i = 0; i < questions.length; i++) {
      const div = document.createElement("div");
      div.className = "question-box";
      div.innerHTML = `
        <p><strong>Q${i+1}:</strong> ${questions[i]}</p>
        <select id="A${i+1}">
           <option value="0">No</option>
           <option value="1">Yes</option>
        </select>`;
      grid.appendChild(div);
    }

    // form events
    const form = document.getElementById("predictForm");
    const resultCard = document.getElementById("resultCard");
    const predText = document.getElementById("predText");
    const probText = document.getElementById("probText");
    const btnBack = document.getElementById("btn-back");

    if (btnBack) {
      btnBack.addEventListener("click", () => window.location.href = "/");
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {};
      for (let i = 1; i <= 10; i++) payload[`A${i}`] = parseInt(document.getElementById(`A${i}`).value || 0);

      payload["Age_Mons"] = parseInt(document.getElementById("Age_Mons").value || 0);

      // Correct Qchat-10-Score calculation
      payload["Qchat-10-Score"] = 0;
      for (let i = 1; i <= 10; i++) {
        payload["Qchat-10-Score"] += payload[`A${i}`];
      }

      payload["Sex"] = document.getElementById("Sex").value;
      payload["Ethnicity"] = document.getElementById("Ethnicity").value;
      payload["Jaundice"] = document.getElementById("Jaundice").value;
      payload["Family_mem_with_ASD"] = document.getElementById("Family_mem_with_ASD").value;

      try {
        const r = await fetch("/api/predict", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify(payload)
        });
        const data = await r.json();
        if (!r.ok) {
          alert("Error: " + (data.detail || JSON.stringify(data)));
          return;
        }
        resultCard.classList.remove("hidden");
        predText.innerText = `Prediction: ${data.prediction}`;
        probText.innerText = `Probability: ${data.probability}%`;
      } catch (err) {
        alert("Network error when calling prediction API");
        console.error(err);
      }
    });
  }
});
