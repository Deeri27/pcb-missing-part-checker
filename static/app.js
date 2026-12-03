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

// Dashboard statistics
let inspectedCount = 0;
let passedCount = 0;
let missingCount = 0;

function updateDashboardStats() {
    document.getElementById("statComponents").textContent = parts.length;
    document.getElementById("statInspected").textContent = inspectedCount;
    document.getElementById("statPassed").textContent = passedCount;
    document.getElementById("statMissing").textContent = missingCount;
}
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
  updateDashboardStats();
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
    unlockChecking(canvas.width, canvas.height);
  } catch (err) {
    saveMsg.className = "err";
    saveMsg.textContent = err.message;
  }
  saveBtn.disabled = parts.length === 0;
});

// ================= Step 2: check test photos =================
const lockMsg = document.getElementById("lockMsg");
const checkArea = document.getElementById("checkArea");
const testFiles = document.getElementById("testFiles");
const testDrop = document.getElementById("testDrop");
const results = document.getElementById("results");

let refW = 0, refH = 0;

function unlockChecking(w, h) {
  refW = w;
  refH = h;
  lockMsg.hidden = true;
  checkArea.hidden = false;
  results.innerHTML = "";
}

testFiles.addEventListener("change", () => runChecks(testFiles.files));
testDrop.addEventListener("dragover", e => { e.preventDefault(); testDrop.classList.add("over"); });
testDrop.addEventListener("dragleave", () => testDrop.classList.remove("over"));
testDrop.addEventListener("drop", e => {
  e.preventDefault();
  testDrop.classList.remove("over");
  runChecks(e.dataTransfer.files);
});

async function runChecks(fileList) {
  results.innerHTML = "";
  const files = Array.from(fileList).filter(f => f.type.startsWith("image/")).slice(0, 3);
  for (const file of files) {
    await checkOne(file);
  }
  testFiles.value = "";
}

async function checkOne(file) {
  const card = document.createElement("div");
  card.className = "result";

  const title = document.createElement("div");
  title.className = "name";
  title.textContent = file.name;

  const banner = document.createElement("div");
  banner.className = "banner wait";
  banner.textContent = "Checking...";

  card.append(title, banner);
  results.appendChild(card);

  try {
    const form = new FormData();
    form.append("image", file);
    const res = await fetch("/api/check", { method: "POST", body: form });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Check failed");
    // Update dashboard statistics after a successful inspection
inspectedCount++;

if (data.status === "OK") {
    passedCount++;
}

missingCount += data.missing.length;

updateDashboardStats();

        const total = data.results.length;
    if (data.status === "OK") {
      banner.className = "banner ok";
      banner.textContent = "OK \u2713  All " + total + " parts present";
    } else {
      banner.className = "banner bad";
      banner.textContent = data.missing.length + " of " + total + " parts missing";
    }
        card.appendChild(await drawResultOnPhoto(file, data));

    if (data.missing.length) {
      const ul = document.createElement("ul");
      ul.className = "missing-list";
      data.missing.forEach(m => {
        const li = document.createElement("li");
        li.textContent = m.name + " (score " + m.score + ")";
        ul.appendChild(li);
      });
      card.appendChild(ul);
    }
  } catch (err) {
    banner.className = "banner bad";
    banner.textContent = err.message;
  }
}

function drawResult(file, data) {
  return new Promise(resolve => {
    const img = new Image();
    img.onload = () => {
      const c = document.createElement("canvas");
      c.width = refW;
      c.height = refH;
      const g = c.getContext("2d");
      g.drawImage(img, 0, 0, refW, refH);

      const lw = Math.max(2, refW / 400);
      const fs = Math.max(14, refW / 60);
      g.font = "bold " + fs + "px Segoe UI, sans-serif";
      g.textBaseline = "bottom";

      data.results.forEach(p => {
        const bad = p.missing;
        g.lineWidth = bad ? lw * 2 : lw / 2;
        g.strokeStyle = bad ? "#dc2626" : "rgba(34,197,94,0.6)";
        g.strokeRect(p.x, p.y, p.w, p.h);
        if (bad) {
          const tw = g.measureText(p.name).width + 8;
          g.fillStyle = "#dc2626";
          g.fillRect(p.x, p.y - fs - 4, tw, fs + 4);
          g.fillStyle = "#fff";
          g.fillText(p.name, p.x + 4, p.y);
        }
      });
      resolve(c);
    };
    img.src = URL.createObjectURL(file);
  });
}
// ===== Restore the saved reference when the page loads =====
async function restoreReference() {
  try {
    const s = await (await fetch("/api/state")).json();
    if (!s.has_reference) return;

    const blob = await (await fetch("/api/reference-image?t=" + Date.now())).blob();
    refFileObj = new File([blob], "reference.png", { type: blob.type });

    const img = new Image();
    img.onload = () => {
      refImage = img;
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      parts = s.parts;
      updateDashboardStats();
      pending = null;
      nameForm.hidden = true;
      editor.hidden = false;
      dropText.textContent = "Saved reference loaded (click to choose a different photo)";
      render();
      updateList();
      saveMsg.className = "ok";
      saveMsg.textContent = "Saved reference loaded: " + parts.length + " parts.";
      unlockChecking(canvas.width, canvas.height);
    };
    img.src = URL.createObjectURL(blob);
  } catch (err) {
    console.log("No saved reference yet", err);
  }
}
restoreReference();
// ===== Rotate the reference photo 90 degrees clockwise =====
document.getElementById("rotateBtn").addEventListener("click", () => {
  if (!refImage) return;

  const tmp = document.createElement("canvas");
  tmp.width = refImage.naturalHeight;    // width and height swap
  tmp.height = refImage.naturalWidth;
  const g = tmp.getContext("2d");
  g.translate(tmp.width, 0);
  g.rotate(Math.PI / 2);
  g.drawImage(refImage, 0, 0);

  tmp.toBlob(blob => {
    refFileObj = new File([blob], "reference.png", { type: "image/png" });
    const img = new Image();
    img.onload = () => {
      refImage = img;
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      parts = [];            // old boxes no longer fit the rotated photo
      pending = null;
      nameForm.hidden = true;
      render();
      updateList();
      lockChecking();
    };
    img.src = URL.createObjectURL(blob);
  }, "image/png");
});
// ===== Draw results on the photo as it was uploaded =====
function drawResultOnPhoto(file, data) {
  return new Promise(resolve => {
    const img = new Image();
    img.onload = () => {
      const c = document.createElement("canvas");
      c.width = refW;
      c.height = refH;
      const g = c.getContext("2d");
      g.drawImage(img, 0, 0, refW, refH);

      const lw = Math.max(2, refW / 400);
      const fs = Math.max(14, refW / 60);
      g.font = "bold " + fs + "px Segoe UI, sans-serif";
      g.textBaseline = "bottom";

      data.results.forEach(p => {
        // corners of the part on THIS photo (turned/mirrored back by the server)
        const q = p.quad || [[p.x, p.y], [p.x + p.w, p.y], [p.x + p.w, p.y + p.h], [p.x, p.y + p.h]];
        g.beginPath();
        g.moveTo(q[0][0], q[0][1]);
        for (let i = 1; i < q.length; i++) g.lineTo(q[i][0], q[i][1]);
        g.closePath();
        g.lineWidth = p.missing ? lw * 2 : lw / 2;
        g.strokeStyle = p.missing ? "#dc2626" : "rgba(34,197,94,0.6)";
        g.stroke();

        if (p.missing) {
          const x0 = Math.min(...q.map(pt => pt[0]));
          const y0 = Math.max(Math.min(...q.map(pt => pt[1])), fs + 4);
          const tw = g.measureText(p.name).width + 8;
          g.fillStyle = "#dc2626";
          g.fillRect(x0, y0 - fs - 4, tw, fs + 4);
          g.fillStyle = "#fff";
          g.fillText(p.name, x0 + 4, y0);
        }
      });
      resolve(c);
    };
    img.src = URL.createObjectURL(file);
  });
}
// Splash screen
window.addEventListener("load", function () {

    setTimeout(function () {

        const splash =
            document.getElementById("splashScreen");

        splash.classList.add("hide");

    }, 3000);

});
