const API = "http://localhost:8000";
const output = document.getElementById("output");
const input = document.getElementById("cmd");
const cwd = document.getElementById("cwd");
const promptEl = document.getElementById("prompt");
const helpBtn = document.getElementById("helpBtn");
const statsBtn = document.getElementById("statsBtn");
const clearBtn = document.getElementById("clearBtn");

let history = [];
let histIdx = -1;
const builtins = ["ls","pwd","cd","mkdir","rm","cpu","mem","ps","history","help","exit"];

function addLine(text, cls="line") {
  const div = document.createElement("div");
  div.className = cls;
  div.textContent = text;
  output.appendChild(div);
  output.scrollTop = output.scrollHeight;
}

async function backend(path, opts={}) {
  const res = await fetch(`${API}${path}`, opts);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function refreshPrompt() {
  try {
    const s = await backend("/stats");
    cwd.textContent = `cwd: ${s.cwd}`;
    promptEl.textContent = `[${s.cwd}] $`;
  } catch(e) {
    promptEl.textContent = `[$ backend offline $]`;
  }
}

async function execCommand(text) {
  if (!text.trim()) return;
  addLine(`${promptEl.textContent} ${text}`, "line");
  try {
    const res = await backend("/execute", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ input: text })
    });
    if (res.interpreted && res.interpreted !== text) {
      addLine(`→ interpreted: ${res.interpreted}`, "line");
    }
    if (res.output) addLine(res.output, "line");
    await refreshPrompt();
  } catch (e) {
    addLine(`Error: ${e.message}`, "line");
  }
}

helpBtn.onclick = async () => {
  const h = await backend("/help");
  addLine(h.help, "line");
};
statsBtn.onclick = async () => {
  const s = await backend("/stats");
  addLine(`CPU: ${s.cpu_percent}%`, "line");
  addLine(`MEM: ${s.memory.percent}% (${s.memory.used_mb}MB/${s.memory.total_mb}MB)`, "line");
  addLine(`Processes (showing up to 100):`, "line");
  s.processes.forEach(p => addLine(`PID ${p.pid} - ${p.name}`, "line"));
};
clearBtn.onclick = () => { output.innerHTML = ""; };

input.addEventListener("keydown", async (e) => {
  // history nav
  if (e.key === "ArrowUp") {
    if (history.length) {
      histIdx = Math.max(histIdx - 1, 0);
      input.value = history[histIdx] || "";
      e.preventDefault();
    }
  } else if (e.key === "ArrowDown") {
    if (history.length) {
      histIdx = Math.min(histIdx + 1, history.length);
      input.value = history[histIdx] || "";
      e.preventDefault();
    }
  } else if (e.key === "Tab") {
    e.preventDefault();
    // simple autocomplete: prefer builtins, then history
    const val = input.value.trim();
    if (!val) return;
    const candidates = [
      ...builtins.filter(c => c.startsWith(val)),
      ...[...new Set(history)].filter(h => h.startsWith(val))
    ];
    if (candidates.length) input.value = candidates[0] + (val === candidates[0] ? " " : "");
  } else if (e.key === "Enter") {
    const text = input.value;
    history.push(text);
    histIdx = history.length;
    input.value = "";
    await execCommand(text);
  }
});

(async function init(){
  addLine("Welcome to the AI-Driven Python Terminal (web UI)");
  await refreshPrompt();
  const h = await backend("/help");
  addLine(h.help);
  input.focus();
})();
