function esc(s) {
  return String(s ?? "");
}

function prettyLabel(variant) {
  const key = String(variant?.key ?? "");
  if (key === "async_norm_off") return "AsyncAI (normalization off)";
  if (key === "async_norm_on") return "AsyncAI (normalization on)";
  if (key === "elevenlabs") return "ElevenLabs";
  return String(variant?.label ?? variant?.key ?? "");
}

function joinUrlPath(base, rel) {
  const baseUrl = new URL(base, window.location.href);
  // Encode each segment to handle spaces safely.
  const parts = String(rel).split("/").map(encodeURIComponent).join("/");
  return new URL(parts, baseUrl).toString();
}

async function loadManifest() {
  const res = await fetch("./manifest.json", { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to load manifest.json: ${res.status}`);
  return await res.json();
}

function render(rows) {
  const table = document.getElementById("table");
  const rowTpl = document.getElementById("row-template");
  const variantTpl = document.getElementById("variant-template");
  table.innerHTML = "";

  for (const row of rows) {
    const node = rowTpl.content.cloneNode(true);
    node.querySelector(".row-title").textContent = esc(row.id);
    node.querySelector(".transcript-text").textContent = esc(row.transcript);

    const list = node.querySelector(".variant-list");
    for (const v of row.variants ?? []) {
      const vNode = variantTpl.content.cloneNode(true);
      vNode.querySelector(".variant-label").textContent = esc(prettyLabel(v));
      vNode.querySelector(".variant-path").textContent = esc(v.path);
      const audio = vNode.querySelector(".variant-audio");
      audio.src = joinUrlPath("./", v.path);
      list.appendChild(vNode);
    }

    table.appendChild(node);
  }
}

async function main() {
  const status = document.getElementById("status");
  let allRows = [];
  try {
    allRows = await loadManifest();
  } catch (e) {
    status.textContent = `Error: ${e?.message ?? e}`;
    return;
  }

  status.textContent = `${allRows.length} examples`;
  render(allRows);
}

main();

