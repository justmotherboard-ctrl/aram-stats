async function loadStats() {
  const res = await fetch("/api/stats");
  if (!res.ok) {
    document.getElementById("stats-content").innerHTML = "Fehler beim Laden der Statistiken.";
    return;
  }
  const data = await res.json();
  document.getElementById("stats-content").innerHTML = `
    Gesamtspiele: ${data.total_games}<br>
    Winrate: ${data.win_rate}%<br>
    Ø Spieldauer: ${data.avg_duration} Minuten
  `;
}

async function loadGames() {
  const res = await fetch("/api/games");
  if (!res.ok) {
    document.querySelector("#gamesTable tbody").innerHTML = "<tr><td colspan='6'>Fehler beim Laden</td></tr>";
    return;
  }
  const games = await res.json();
  const tbody = document.querySelector("#gamesTable tbody");
  tbody.innerHTML = "";
  games.forEach(g => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${g.id}</td>
      <td>${g.side}</td>
      <td>${g.result}</td>
      <td>${g.duration}</td>
      <td>${g.date}</td>
      <td><button onclick="deleteGame(${g.id})">🗑️</button></td>
    `;
    tbody.appendChild(tr);
  });
}

async function deleteGame(id) {
  if (!confirm("Spiel wirklich löschen?")) return;
  const res = await fetch(`/api/games/${id}`, { method: "DELETE" });
  if (res.ok) {
    loadGames();
    loadStats();
  } else {
    alert("Löschen fehlgeschlagen");
  }
}

document.getElementById("gameForm").onsubmit = async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target).entries());
  const res = await fetch("/api/games", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data)
  });
  if (res.ok) {
    e.target.reset();
    loadGames();
    loadStats();
  } else {
    const err = await res.json();
    alert("Fehler: " + (err.message || "Unbekannter Fehler"));
  }
};

(async function init() {
  // Try to get username by calling a protected endpoint to see if session active (quick hack)
  // We'll just display the configured username client-side.
  document.getElementById("username").textContent = "ruede";
  loadGames();
  loadStats();
})();
