const grid = document.getElementById("grid");
const statusEl = document.getElementById("status");
const toastEl = document.getElementById("toast");
const retryBtn = document.getElementById("retry");

let items = [];       // always filled from server responses only
let toastTimer = null;
const pending = {};   // id -> number of in-flight vote requests

function showToast(msg, type) {
  toastEl.textContent = msg;
  toastEl.className = "toast show " + type;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toastEl.className = "toast"; }, 2500);
}

function sortItems() {
  items.sort((a, b) => b.votes - a.votes || a.id - b.id);
}

function render() {
  sortItems();
  const top = items.length ? items[0].votes : 0;
  grid.innerHTML = "";
  items.forEach((item, i) => {
    const isLeader = top > 0 && item.votes === top && i === 0;
    const card = document.createElement("div");
    card.className = "card" + (isLeader ? " leader" : "");

    if (isLeader) {
      const badge = document.createElement("div");
      badge.className = "badge";
      badge.textContent = "\u{1F451} Leader";
      card.appendChild(badge);
    }
    const rank = document.createElement("div");
    rank.className = "rank";
    rank.textContent = "#" + (i + 1);

    const icon = document.createElement("div");
    icon.className = "icon";
    icon.textContent = "\u2615";

    const name = document.createElement("div");
    name.className = "name";
    name.textContent = item.name;           // textContent = safe from XSS

    const votes = document.createElement("div");
    votes.className = "votes";
    votes.textContent = item.votes;
    const small = document.createElement("small");
    small.textContent = item.votes === 1 ? " vote" : " votes";
    votes.appendChild(small);

    const btn = document.createElement("button");
    btn.className = "vote-btn";
    btn.type = "button";
    btn.dataset.id = item.id;
    if (pending[item.id] > 0) {
      btn.classList.add("pending");
      btn.textContent = "Voting...";
    } else {
      btn.textContent = "Vote";
    }
    btn.addEventListener("click", () => vote(item.id, item.name));

    card.append(rank, icon, name, votes, btn);
    grid.appendChild(card);
  });
}

async function loadItems() {
  statusEl.textContent = "Loading coffees...";
  statusEl.className = "status";
  statusEl.hidden = false;
  retryBtn.hidden = true;
  try {
    const res = await fetch("/items");
    if (!res.ok) throw new Error("Server error " + res.status);
    items = await res.json();
    statusEl.hidden = true;
    render();
  } catch (err) {
    statusEl.textContent = "Could not load coffees: " + err.message;
    statusEl.className = "status error";
    retryBtn.hidden = false;
  }
}

async function vote(id, name) {
  pending[id] = (pending[id] || 0) + 1;
  render();
  try {
    const res = await fetch("/items/" + id + "/vote", { method: "POST" });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || "Server error " + res.status);
    // Use the count returned by the server, never a locally invented one.
    const idx = items.findIndex((it) => it.id === data.id);
    if (idx >= 0) {
      // Responses may arrive out of order; keep the highest server count.
      items[idx].votes = Math.max(items[idx].votes, data.votes);
    } else {
      items.push(data);
    }
    showToast("Voted for " + data.name + "!", "success");
  } catch (err) {
    showToast("Vote failed: " + err.message, "error");
  } finally {
    pending[id] -= 1;
    render();
  }
}

retryBtn.addEventListener("click", loadItems);
loadItems();
