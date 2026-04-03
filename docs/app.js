function esc(s) {
  return String(s ?? "");
}

function prettyLabel(variant) {
  const key = String(variant?.key ?? "");
  if (key === "async_norm_on") return "async_flash_v1.0";
  if (key === "elevenlabs") return "eleven_flash_v2_5";
  if (key === "google_tts") return "Google Cloud TTS";
  return String(variant?.label ?? variant?.key ?? "");
}

/** If the URL query includes google=1 or google=true, show Google Cloud TTS. Otherwise same as before: ElevenLabs + Async only. */
function includeGoogleFromQuery() {
  const raw = new URLSearchParams(window.location.search).get("google");
  if (raw === null) return false;
  const v = raw.trim().toLowerCase();
  if (v === "" || v === "1" || v === "true" || v === "yes") return true;
  return false;
}

function orderedVariants(variants, withGoogle) {
  const byKey = new Map();
  for (const v of variants ?? []) byKey.set(String(v?.key ?? ""), v);
  const eleven = byKey.get("elevenlabs");
  const google = byKey.get("google_tts");
  const asyncOn = byKey.get("async_norm_on");
  if (withGoogle) {
    return [eleven, google, asyncOn].filter(Boolean);
  }
  return [eleven, asyncOn].filter(Boolean);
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

function render(rows, withGoogle) {
  const table = document.getElementById("table");
  const rowTpl = document.getElementById("row-template");
  const variantTpl = document.getElementById("variant-template");
  table.innerHTML = "";

  for (const row of rows) {
    const node = rowTpl.content.cloneNode(true);
    node.querySelector(".row-title").textContent = esc(row.id);
    node.querySelector(".transcript-text").textContent = esc(row.transcript);

    const list = node.querySelector(".variant-list");
    for (const v of orderedVariants(row.variants, withGoogle)) {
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
  const withGoogle = includeGoogleFromQuery();
  let allRows = [];
  try {
    allRows = await loadManifest();
  } catch (e) {
    status.textContent = `Error: ${e?.message ?? e}`;
    return;
  }

  status.textContent = withGoogle
    ? `${allRows.length} examples · including Google Cloud TTS`
    : `${allRows.length} examples`;
  render(allRows, withGoogle);
}

main();

