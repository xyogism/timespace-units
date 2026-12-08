import test from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import {
  formatDuration, formatAgo, formatIn, roundBlocks, humanUnit,
  parseDuration, targetHeight, getTipHeight,
} from "./timespace-units.mjs";

const H = 3600, D = 86400;

test("spec example", () => assert.equal(formatDuration(6 * H), "about 36 blocks (6 hours)"));
test("one block", () => assert.equal(formatDuration(600), "about 1 block (10 minutes)"));
test("day and week", () => {
  assert.equal(formatDuration(D), "about 144 blocks (1 day)");
  assert.equal(formatDuration(7 * D), "about 1,000 blocks (7 days)");
});
test("ago / in", () => {
  assert.equal(formatAgo(3 * D), "about 430 blocks ago (3 days)");
  assert.equal(formatIn(D), "in about 144 blocks (1 day)");
});
test("rounding bands", () => {
  assert.equal(roundBlocks(35.6), 36);
  assert.equal(roundBlocks(432), 430);
  assert.equal(roundBlocks(4383), 4400);
});
test("human units", () => {
  assert.equal(humanUnit(90), "1.5 minutes");
  assert.equal(humanUnit(21 * D), "3 weeks");
  assert.equal(humanUnit(90 * D), "3 months");
});
test("parse", () => {
  assert.equal(parseDuration("6h"), 6 * H);
  assert.equal(parseDuration("36b"), 6 * H);
  assert.throws(() => parseDuration("soon"));
});
test("target height", () => {
  assert.equal(targetHeight(1000, H), 1006);
  assert.equal(targetHeight(1000, -H), 994);
});
test("tip height from a configurable API", async () => {
  const srv = http.createServer((req, res) => {
    res.statusCode = req.url === "/api/blocks/tip/height" ? 200 : 404;
    res.end("978652\n");
  });
  await new Promise((r) => srv.listen(0, "127.0.0.1", r));
  try {
    assert.equal(await getTipHeight(`http://127.0.0.1:${srv.address().port}/api`), 978652);
  } finally {
    srv.close();
  }
});
