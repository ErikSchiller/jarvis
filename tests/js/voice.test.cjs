// Unit tests for the pure voice helpers. Run: node --test tests/js/
const test = require("node:test");
const assert = require("node:assert/strict");
const { pickLang, cleanForSpeech, pickVoice } = require("../../src/jarvis/static/voice.js");

test("pickLang: Spanish browser gets es", () => assert.equal(pickLang("es-ES"), "es"));
test("pickLang: English variants get en", () => assert.equal(pickLang("en-GB"), "en"));
test("pickLang: unsupported or missing language falls back to en", () => {
  assert.equal(pickLang("fr-FR"), "en");
  assert.equal(pickLang(undefined), "en");
});

test("cleanForSpeech removes markdown, links and source tags", () => {
  const out = cleanForSpeech("**Done** — see [S1] and https://example.com\n- item one");
  assert.equal(out, "Done — see and item one");
});
test("cleanForSpeech drops code blocks", () => {
  assert.equal(cleanForSpeech("Run this:\n```\npytest\n```\nThen relax."), "Run this: Then relax.");
});
test("cleanForSpeech of empty input is empty", () => assert.equal(cleanForSpeech(""), ""));

test("pickVoice prefers exact locale and natural voices", () => {
  const voices = [
    { name: "Basic Spanish", lang: "es-MX", localService: true },
    { name: "Google español", lang: "es-ES", localService: false },
    { name: "English", lang: "en-US", localService: true },
  ];
  assert.equal(pickVoice(voices, "es").name, "Google español");
});
test("pickVoice returns null when no voice speaks the language", () => {
  assert.equal(pickVoice([{ name: "English", lang: "en-US" }], "es"), null);
});
