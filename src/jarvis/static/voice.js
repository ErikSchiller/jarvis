// Voice for Jarvis: speech-to-text (microphone) and text-to-speech (read replies aloud).
// Uses only the browser's built-in Web Speech API — no extra server, no API key, no cost.
// The pure helpers at the top are unit-tested with Node (tests/js/voice.test.mjs).
(function (root) {
  "use strict";

  const LANGS = { en: "en-US", es: "es-ES" };

  /** Pick "en" or "es" from a browser language like "es-ES" or "en-GB". */
  function pickLang(browserLang) {
    const short = String(browserLang || "").slice(0, 2).toLowerCase();
    return short in LANGS ? short : "en";
  }

  /** Turn a chat reply into something pleasant to hear: no markdown, links or source tags. */
  function cleanForSpeech(text) {
    return String(text || "")
      .replace(/```[\s\S]*?```/g, " ")          // code blocks
      .replace(/https?:\/\/\S+/g, " ")           // links
      .replace(/\[(S\d+|\d+)\]/g, " ")           // source tags like [S1]
      .replace(/[*_#`>~|]/g, " ")                // markdown symbols
      .replace(/^\s*[-•]\s+/gm, "")              // list bullets
      .replace(/\s+/g, " ")
      .trim();
  }

  /** Choose the best installed voice for a language, preferring natural/online voices. */
  function pickVoice(voices, lang) {
    const want = LANGS[lang] || lang;
    const prefix = want.slice(0, 2);
    const same = (voices || []).filter((v) => (v.lang || "").toLowerCase().startsWith(prefix));
    if (!same.length) return null;
    const score = (v) =>
      (v.lang === want ? 4 : 0) +
      (/natural|neural|online|google/i.test(v.name) ? 2 : 0) +
      (v.localService === false ? 1 : 0);
    return same.slice().sort((a, b) => score(b) - score(a))[0];
  }

  // ---------------------------------------------------------------- browser only
  function createVoice(opts) {
    const w = root;
    const Recognition = w.SpeechRecognition || w.webkitSpeechRecognition;
    const synth = w.speechSynthesis;
    let lang = opts.lang || "en";
    let rec = null;
    let listening = false;

    const voice = {
      canListen: !!Recognition,
      canSpeak: !!synth,
      get lang() { return lang; },
      set lang(v) { lang = v in LANGS ? v : "en"; },
      get listening() { return listening; },

      /** Start the microphone. onPartial(text) while speaking, onFinal(text) when done. */
      listen(onPartial, onFinal, onError) {
        if (!Recognition || listening) return;
        voice.stopSpeaking();
        rec = new Recognition();
        rec.lang = LANGS[lang];
        rec.interimResults = true;
        rec.continuous = false;
        let finalText = "";
        rec.onresult = (e) => {
          let interim = "";
          for (let i = e.resultIndex; i < e.results.length; i++) {
            const r = e.results[i];
            if (r.isFinal) finalText += r[0].transcript;
            else interim += r[0].transcript;
          }
          onPartial((finalText + interim).trim());
        };
        rec.onerror = (e) => { if (onError && e.error !== "no-speech" && e.error !== "aborted") onError(e.error); };
        rec.onend = () => {
          listening = false;
          opts.onState && opts.onState();
          if (finalText.trim()) onFinal(finalText.trim());
        };
        listening = true;
        opts.onState && opts.onState();
        rec.start();
      },

      stopListening() { if (rec && listening) rec.stop(); },

      speak(text) {
        if (!synth) return;
        const clean = cleanForSpeech(text);
        if (!clean) return;
        synth.cancel();
        const u = new SpeechSynthesisUtterance(clean);
        u.lang = LANGS[lang];
        const v = pickVoice(synth.getVoices(), lang);
        if (v) u.voice = v;
        u.rate = 1.05;
        synth.speak(u);
      },

      stopSpeaking() { if (synth) synth.cancel(); },
    };
    return voice;
  }

  const api = { LANGS, pickLang, cleanForSpeech, pickVoice, createVoice };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.JarvisVoice = api;
})(typeof window !== "undefined" ? window : globalThis);
