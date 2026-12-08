// timespace-units (JavaScript port): durations in Bitcoin blocks first, regular units second.
// 1 block ~ 10 minutes. Everything is an estimate and is worded as one.
// Zero dependencies. Node 18+ or any modern browser.

export const BLOCK_SECONDS = 600;
export const BLOCKS_PER_DAY = 144;
export const BLOCKS_PER_WEEK = 1008;
export const DEFAULT_API = "https://mempool.space/api";

export const blocksFor = (seconds) => Math.abs(seconds) / BLOCK_SECONDS;

export function roundBlocks(n) {
  n = Math.abs(n);
  if (n <= BLOCKS_PER_DAY + 0.5) return Math.round(n);
  if (n < BLOCKS_PER_WEEK) return Math.round(n / 10) * 10;
  return Math.round(n / 100) * 100;
}

const num = (x) => {
  const s = x.toFixed(1);
  return s.endsWith(".0") ? s.slice(0, -2) : s;
};
const plural = (x, unit) => `${num(x)} ${unit}${num(x) === "1" ? "" : "s"}`;

export function humanUnit(seconds) {
  const s = Math.abs(seconds);
  if (s < 3600) return plural(s / 60, "minute");
  if (s < 86400) return plural(s / 3600, "hour");
  const days = s / 86400;
  if (days < 14) return plural(days, "day");
  if (days < 56) return plural(days / 7, "week");
  if (days < 365) return plural(days / 30.44, "month");
  return plural(days / 365.25, "year");
}

const blocksWord = (n) => `${n.toLocaleString("en-US")} block${n === 1 ? "" : "s"}`;

export const formatDuration = (seconds) =>
  `about ${blocksWord(roundBlocks(blocksFor(seconds)))} (${humanUnit(seconds)})`;
export const formatAgo = (seconds) =>
  `about ${blocksWord(roundBlocks(blocksFor(seconds)))} ago (${humanUnit(seconds)})`;
export const formatIn = (seconds) =>
  `in about ${blocksWord(roundBlocks(blocksFor(seconds)))} (${humanUnit(seconds)})`;

export const targetHeight = (currentHeight, secondsUntil) =>
  Math.round(currentHeight + secondsUntil / BLOCK_SECONDS);

const UNITS = { s: 1, m: 60, min: 60, h: 3600, d: 86400, w: 604800, mo: 30.44 * 86400, y: 365.25 * 86400, b: BLOCK_SECONDS };

/** Parse '90m', '6h', '3d', '2w', '1mo', '1y', '36b' into seconds. */
export function parseDuration(text) {
  const m = /^\s*([0-9]*\.?[0-9]+)\s*([a-zA-Z]+)\s*$/.exec(text);
  const unit = m && UNITS[m[2].toLowerCase()];
  if (!unit) throw new Error(`cannot parse duration "${text}" (try 90m, 6h, 3d, 2w, 1mo, 1y, 36b)`);
  return parseFloat(m[1]) * unit;
}

/** Current tip height from a mempool.space-style API (GET {api}/blocks/tip/height). */
export async function getTipHeight(api = (globalThis.process?.env?.TIMESPACE_API || DEFAULT_API)) {
  const res = await fetch(`${api.replace(/\/+$/, "")}/blocks/tip/height`);
  if (!res.ok) throw new Error(`tip height request failed: HTTP ${res.status}`);
  return parseInt((await res.text()).trim(), 10);
}
