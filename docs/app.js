(() => {
  "use strict";

  // ---------- Monte Carlo simulation (Master hands batches to Workers) ----------
  const plot = document.getElementById("plot");
  const ctx = plot.getContext("2d");
  const conv = document.getElementById("conv");
  const cctx = conv.getContext("2d");

  const $ = (id) => document.getElementById(id);
  const el = {
    pi: $("piValue"), n: $("nTotal"), inside: $("nInside"), err: $("errValue"),
    run: $("btnRun"), reset: $("btnReset"),
    workers: $("workers"), workersLabel: $("workersLabel"),
    speed: $("speed"), speedLabel: $("speedLabel"),
    slow: $("slow"), bars: $("workerBars"),
  };

  const COLORS = ["#5eead4", "#818cf8", "#fbbf24", "#f472b6", "#60a5fa", "#a3e635"];
  const OUTSIDE = "rgba(152,162,200,.35)";
  const S = plot.width;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  let running = false;
  let total = 0, inside = 0;
  let history = [];            // [{n, est}]
  let batches = [];            // batches per worker
  let raf = 0;

  function drawFrame() {
    ctx.clearRect(0, 0, S, S);
    ctx.fillStyle = "#0a0f23";
    ctx.fillRect(0, 0, S, S);
    ctx.strokeStyle = "rgba(232,236,250,.55)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(0, S, S, -Math.PI / 2, 0);
    ctx.stroke();
    ctx.strokeStyle = "rgba(232,236,250,.2)";
    ctx.strokeRect(1, 1, S - 2, S - 2);
  }

  function workerCount() { return +el.workers.value; }

  function buildBars() {
    const w = workerCount();
    el.bars.innerHTML = "";
    for (let i = 0; i < w; i++) {
      const row = document.createElement("div");
      row.className = "wb";
      row.innerHTML =
        `<span>Worker ${i + 1}</span><div class="wb-track"><div class="wb-fill" style="background:${COLORS[i]}"></div></div><b>0</b>`;
      el.bars.appendChild(row);
    }
  }

  function updateBars() {
    const rows = el.bars.children;
    const max = Math.max(1, ...batches);
    for (let i = 0; i < rows.length; i++) {
      rows[i].querySelector(".wb-fill").style.width = (batches[i] / max) * 100 + "%";
      rows[i].querySelector("b").textContent = batches[i];
    }
  }

  // Pick the worker that "finishes first". A slow worker finishes ~10x less often.
  function pickWorker() {
    const w = workerCount();
    const weights = [];
    let sum = 0;
    for (let i = 0; i < w; i++) {
      const wt = el.slow.checked && w > 1 && i === w - 1 ? 0.1 : 1;
      weights.push(wt);
      sum += wt;
    }
    let r = Math.random() * sum;
    for (let i = 0; i < w; i++) {
      r -= weights[i];
      if (r <= 0) return i;
    }
    return w - 1;
  }

  function runBatch(size) {
    const wi = pickWorker();
    batches[wi]++;
    const color = COLORS[wi];
    for (let k = 0; k < size; k++) {
      const x = Math.random(), y = Math.random();
      const hit = x * x + y * y <= 1;
      if (hit) inside++;
      total++;
      ctx.fillStyle = hit ? color : OUTSIDE;
      // y is flipped so the quarter circle sits in the bottom-left corner
      ctx.fillRect(x * S, (1 - y) * S, 2, 2);
    }
  }

  function render() {
    const est = total ? (4 * inside) / total : 0;
    el.pi.textContent = total ? est.toFixed(6) : "—";
    el.n.textContent = total.toLocaleString("en-US");
    el.inside.textContent = inside.toLocaleString("en-US");
    el.err.textContent = total ? Math.abs(est - Math.PI).toFixed(6) : "—";
    updateBars();
    drawConv();
  }

  function drawConv() {
    const W = conv.width, H = conv.height;
    cctx.clearRect(0, 0, W, H);
    cctx.fillStyle = "#0a0f23";
    cctx.fillRect(0, 0, W, H);
    const lo = 2.9, hi = 3.4;
    const yOf = (v) => H - ((Math.min(hi, Math.max(lo, v)) - lo) / (hi - lo)) * H;

    cctx.setLineDash([5, 5]);
    cctx.strokeStyle = "rgba(251,191,36,.8)";
    cctx.lineWidth = 1;
    cctx.beginPath();
    cctx.moveTo(0, yOf(Math.PI));
    cctx.lineTo(W, yOf(Math.PI));
    cctx.stroke();
    cctx.setLineDash([]);

    if (history.length < 2) return;
    const maxN = history[history.length - 1].n;
    const logMax = Math.log10(Math.max(10, maxN));
    cctx.strokeStyle = "#5eead4";
    cctx.lineWidth = 2;
    cctx.beginPath();
    history.forEach((p, i) => {
      const x = (Math.log10(Math.max(1, p.n)) / logMax) * (W - 4) + 2;
      const y = yOf(p.est);
      i ? cctx.lineTo(x, y) : cctx.moveTo(x, y);
    });
    cctx.stroke();
  }

  function tick() {
    if (!running) return;
    const size = +el.speed.value;
    const perFrame = reduceMotion ? 1 : 3;
    for (let i = 0; i < perFrame; i++) runBatch(size);
    history.push({ n: total, est: (4 * inside) / total });
    if (history.length > 1500) history = history.filter((_, i) => i % 2 === 0);
    render();
    raf = requestAnimationFrame(tick);
  }

  function setRunning(v) {
    running = v;
    el.run.textContent = v ? "Pause" : total ? "Resume" : "Start";
    cancelAnimationFrame(raf);
    if (v) raf = requestAnimationFrame(tick);
  }

  function resetSim() {
    total = 0; inside = 0; history = [];
    batches = new Array(workerCount()).fill(0);
    buildBars();
    drawFrame();
    render();
    setRunning(false);
  }

  el.run.addEventListener("click", () => setRunning(!running));
  el.reset.addEventListener("click", resetSim);
  el.workers.addEventListener("input", () => {
    el.workersLabel.textContent = el.workers.value;
    resetSim();
  });
  el.speed.addEventListener("input", () => { el.speedLabel.textContent = el.speed.value; });

  el.workersLabel.textContent = el.workers.value;
  el.speedLabel.textContent = el.speed.value;
  resetSim();

  // Pause when the simulation is off-screen to save CPU.
  new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (!e.isIntersecting && running) setRunning(false); });
  }, { threshold: 0 }).observe(plot);

  // ---------- Animate bars when they scroll into view ----------
  const rows = document.querySelectorAll(".bar-row");
  const maxV = Math.max(...[...rows].map((r) => +r.dataset.v));
  const reveal = (root) => {
    root.querySelectorAll(".bar-row").forEach((r) => {
      r.querySelector(".bar-fill").style.width = (+r.dataset.v / maxV) * 100 + "%";
    });
    root.querySelectorAll(".vs-fill").forEach((f) => { f.style.width = getComputedStyle(f).getPropertyValue("--w"); });
  };
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting) { reveal(e.target); io.unobserve(e.target); }
    });
  }, { threshold: 0.25 });
  document.querySelectorAll("#results, #straggler").forEach((s) => io.observe(s));
})();
