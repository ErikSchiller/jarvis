# ADR 0005 — Voice with the browser's Web Speech API

**Status:** Accepted (Increment 4)

## Context
Users want to talk to Jarvis and hear the answer (PB-11, PB-12). Jarvis runs in a browser on the user's machine. Budget: zero extra cost and no new keys.

## Options
1. **Browser Web Speech API** — `SpeechRecognition` for listening, `speechSynthesis` for speaking.
2. Cloud speech APIs (speech-to-text + text-to-speech services). Better voices, but paid, another key, audio sent to another company.
3. Local models (e.g. Whisper + a local TTS) on the server. Private, but hundreds of MB more and slow on a laptop CPU.

## Decision
We will use the Web Speech API from a small `voice.js` module, with the pure parts (language choice, cleaning Markdown before speaking, choosing the best installed voice) separated and unit-tested in Node.

## Consequences
- + No cost, no key, no server code; works on phones too.
- + Replies are cleaned before speaking (no "asterisk asterisk", no links or source tags read aloud).
- − Listening isn't available in Firefox. Action: the mic button is disabled with an explanation; reading aloud still works.
- − In Chrome, recognition sends audio to Google's speech service. Action: stated in the user guide (privacy note) and NFR-10.
- − Voice quality depends on voices installed on the device. Action: `pickVoice` prefers natural/online voices for the chosen language.
- − Browser speech can't run in CI. Action: helpers are unit-tested; listening and speaking are covered by the system test (Brick 7 test plan).
