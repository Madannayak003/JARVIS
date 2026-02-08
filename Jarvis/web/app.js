async function updateUI() {
  try {
    const res = await fetch("/state");
    const data = await res.json();

    const statusEl = document.getElementById("status");
    const textEl = document.getElementById("text");
    const wave = document.querySelectorAll(".wave span");

    statusEl.classList.remove("offline");

    statusEl.innerText = data.status.toUpperCase();
    textEl.innerText = data.text;

    if (data.status === "Listening") {
      wave.forEach(w => w.style.opacity = 1);
    } else {
      wave.forEach(w => w.style.opacity = 0);
    }

  } catch {
    const statusEl = document.getElementById("status");
    statusEl.innerText = "OFFLINE";
    statusEl.classList.add("offline");

    document.getElementById("text").innerText =
      "Waiting for Jarvis backend...";

    document.querySelectorAll(".wave span")
      .forEach(w => w.style.opacity = 0);
  }
}

setInterval(updateUI, 400);
