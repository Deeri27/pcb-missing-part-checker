const refFile = document.getElementById("refFile");
const refDrop = document.getElementById("refDrop");
const dropText = document.getElementById("dropText");
const editor = document.getElementById("editor");
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
const nameForm = document.getElementById("nameForm");
const nameInput = document.getElementById("nameInput");
const cancelBtn = document.getElementById("cancelBtn");
const partList = document.getElementById("partList");
const saveBtn = document.getElementById("saveBtn");
const saveMsg = document.getElementById("saveMsg");

let refImage = null;     // the loaded <img>
let refFileObj = null;   // the original file, sent to the server
let parts = [];          // {name, x, y, w, h} in photo pixels
let drawing = null;      // box being dragged
let pending = null;      // box drawn, waiting for a name

// ---- load the reference photo ----
function loadReference(file) {
  if (!file || !file.type.startsWith("image/")) return;
  refFileObj = file;
  const img = new Image();
  img.onload = () => {
    refImage = img;
    canvas.width = img.naturalWidth;    // canvas pixels = photo pixels
    canvas.height = img.naturalHeight;
    parts = [];
    pending = null;
    nameForm.hidden = true;
    editor.hidden = false;
    dropText.textContent = "Selected: " + file.name + " (click to change)";
    render();
    updateList();
  };
  img.src = URL.createObjectURL(file);
}

refFile.addEventListener("change", () => loadReference(refFile.files[0]));
refDrop.addEventListener("dragover", e => { e.preventDefault(); refDrop.classList.add("over"); });
refDrop.addEventListener("dragleave", () => refDrop.classList.remove("over"));
refDrop.addEventListener("drop", e => {
  e.preventDefault();
  refDrop.classList.remove("over");
  loadReference(e.dataTransfer.files[0]);
});

// ---- mouse position in photo pixels ----
function toPhoto(e) {
  const r = canvas.getBoundingClientRect();
  return {
    x: (e.clientX - r.left) * canvas.width / r.width,
    y: (e.clientY - r.top) * canvas.height / r.height,
  };
}

function normalise(a, b) {
  const x = Math.max(0, Math.min(a.x, b.x));
  const y = Math.max(0, Math.min(a.y, b.y));
  const x2 = Math.min(canvas.width, Math.max(a.x, b.x));
  const y2 = Math.min(canvas.height, Math.max(a.y, b.y));
  return { x: Math.round(x), y: Math.round(y), w: Math.round(x2 - x), h: Math.round(y2 - y) };
}

canvas.addEventListener("mousedown", e => {
  if (pending) return;
  const p = toPhoto(e);
  drawing = { start: p, current: p };
});

canvas.addEventListener("mousemove", e => {
  if (!drawing) return;
  drawing.current = toPhoto(e);
  render();
});

window.addEventListener("mouseup", () => {
  if (!drawing) return;
  const box = normalise(drawing.start, drawing.current);
  drawing = null;
  if (box.w < 6 || box.h < 6) { render(); return; }   // ignore accidental clicks
  pending = box;
  nameForm.hidden = false;
  nameInput.value = "";
  nameInput.focus();
  render();
});

// ---- naming a box ----
nameForm.addEventListener("submit", e => {
  e.preventDefault();
  const name = nameInput.value.trim();
  if (!name || !pending) return;
  parts.push({ name, ...pending });
  pending = null;
  nameForm.hidden = true;
  render();
  updateList();
});

function cancelPending() {
  pending = null;
  nameForm.hidden = true;
  render();
}
cancelBtn.addEventListener("click", cancelPending);
nameInput.addEventListener("keydown", e => { if (e.key === "Escape") cancelPending(); });

// ---- drawing ----
function render() {
  if (!refImage) return;
  ctx.drawImage(refImage, 0, 0);
  const lw = Math.max(2, canvas.width / 400);
  const fs = Math.max(14, canvas.width / 60);
  ctx.lineWidth = lw;
  ctx.font = "bold " + fs + "px Segoe UI, sans-serif";
  ctx.textBaseline = "bottom";

  parts.forEach(p => {
    ctx.strokeStyle = "#22c55e";
    ctx.strokeRect(p.x, p.y, p.w, p.h);
    const tw = ctx.measureText(p.name).width + 8;
    ctx.fillStyle = "#22c55e";
    ctx.fillRect(p.x, p.y - fs - 4, tw, fs + 4);
    ctx.fillStyle = "#fff";
    ctx.fillText(p.name, p.x + 4, p.y);
  });

  const live = pending || (drawing && normalise(drawing.start, drawing.current));
  if (live) {
    ctx.strokeStyle = "#2563eb";
    ctx.setLineDash([lw * 3, lw * 2]);
    ctx.strokeRect(live.x, live.y, live.w, live.h);
    ctx.setLineDash([]);
  }
}

// ---- the list of named parts ----
function updateList() {
  partList.innerHTML = "";
  parts.forEach((p, i) => {
    const li = document.createElement("li");
    li.textContent = p.name;
    const del = document.createElement("button");
    del.textContent = "×";
    del.title = "Remove " + p.name;
    del.onclick = () => { parts.splice(i, 1); render(); updateList(); };
    li.appendChild(del);
    partList.appendChild(li);
  });
  saveBtn.disabled = parts.length === 0;
  saveMsg.textContent = "";
}

// ---- save to the server ----
saveBtn.addEventListener("click", async () => {
  saveBtn.disabled = true;
  saveMsg.className = "";
  saveMsg.textContent = "Saving...";
  const form = new FormData();
  form.append("image", refFileObj);
  form.append("parts", JSON.stringify(parts));
  try {
    const res = await fetch("/api/reference", { method: "POST", body: form });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Save failed");
    saveMsg.className = "ok";
    saveMsg.textContent = "Saved " + data.count + " parts. Ready for test photos.";
  } catch (err) {
    saveMsg.className = "err";
    saveMsg.textContent = err.message;
  }
  saveBtn.disabled = parts.length === 0;
});
