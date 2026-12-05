# Jarvis — User guide

This guide takes you from zero to talking with Jarvis. No programming knowledge needed beyond copying commands.

## 1. What you need

| Thing | Where to get it | Cost |
|---|---|---|
| Python 3.11 or newer | [python.org/downloads](https://www.python.org/downloads/) — on Windows tick **"Add Python to PATH"** during install | Free |
| Git (optional) | [git-scm.com](https://git-scm.com/) — or download the repo as a ZIP from GitHub (green **Code** button → **Download ZIP**) | Free |
| A Claude API key | [console.anthropic.com](https://console.anthropic.com) → sign up → **API Keys** → **Create Key** | Pay per use. A normal day of personal use costs a few cents. |

Keep your API key secret — it's like a password linked to your billing.

## 2. Install

**Windows (easiest)**

1. On the GitHub page, click the green **Code** button → **Download ZIP**, and extract it (right-click → *Extract All*). Or `git clone https://github.com/ErikSchiller/jarvis.git`.
2. Open the folder and double-click **`install-windows.bat`**.
   - If Windows says *"Windows protected your PC"*, click **More info → Run anyway** (it's the script from this repo).
   - If Python is missing, the script opens the download page: install it, tick **Add python.exe to PATH**, and run the script again.
3. The script installs everything (a few minutes the first time), then asks for:
   - **your first name** — Jarvis will call you that;
   - **your API key** — paste it with a right-click. The script checks it with Anthropic and tells you if it's wrong.

**macOS / Linux:** in a terminal in the folder, run `./install.sh`.

## 3. Your API key

The installer saves your key in a file called `.env` in the Jarvis folder. `.env` is ignored by Git, so your key never ends up on GitHub. To change the key later, run the installer again or edit `.env` with any text editor.

## 4. Start Jarvis

Double-click **`start-jarvis.bat`** (macOS/Linux: `./start.sh`). A black window opens and your browser shows Jarvis at **http://127.0.0.1:8000**. Keep the black window open while you use Jarvis; close it to stop.

The first time you click on the page, your browser asks whether Jarvis may show notifications — say **Allow**, otherwise reminders only appear inside the chat.

## 5. Talking to Jarvis

Just write the way you'd text someone. Some things to try:

**Tasks and reminders**
- `Add buy protein to my list`
- `Remind me to call the bank tomorrow at 9`
- `Remind me in 20 minutes to take the laundry out`
- `What's on my list?`
- `I bought the protein` → Jarvis ticks it off
- `Move the bank reminder to Friday at 10`

**Routines (repeating reminders)**
- `Remind me every weekday at 8 to check my email`
- `Every Monday at 18:00 remind me to do the weekly review`
- `Remind me on the 1st of every month to pay rent`
- `I did the gym` → for a routine, Jarvis marks it done for now and moves it to the next time

Routines can repeat **daily**, on **weekdays** (Monday–Friday), **weekly** or **monthly**. They keep the same local time even when the clocks change, and a monthly one on the 31st becomes the last day of shorter months.

**Notes**
- `Save a note: gift ideas for mum — scarf, the green cookbook`
- `Add "candles" to my gift ideas note`
- `What notes do I have about gifts?`

**Memory**
- `Remember that I train on Mondays and Thursdays`
- `What do you know about me?`
- `Forget that I train on Thursdays`

Jarvis answers in the language you write in.

![Jarvis on a phone](img/jarvis-mobile.png)

### Your day at a glance

The first time you open Jarvis each day, it greets you with a short plan: reminders still to come **today**, anything **overdue**, and how many other tasks are on your list. It costs nothing (it doesn't call Claude). Ask `What's my day?` any time for a fresh one.

![Daily briefing](img/jarvis-briefing.png)

### Talk to Jarvis

Click the **microphone** next to the message box (or press **Ctrl + M** / **⌘ + M**), speak, and stop — Jarvis sends what you said and **reads the answer aloud**.

- The **EN / ES** button at the top chooses the language Jarvis listens and speaks in.
- **🔈 Voice off / 🔊 Voice on** makes Jarvis read *every* reply (and reminders) aloud, even when you type.
- The first time, the browser asks for the microphone — click **Allow**.
- Works in **Chrome, Edge and Safari**. Firefox can read replies aloud but can't listen yet.

Privacy: voice uses your browser's built-in speech features. In Chrome, what you say is turned into text by Google's speech service; Jarvis itself only receives the text.

### Ask about your documents

Give Jarvis your own material — class PDFs, lecture notes, a manual — and ask questions about it. Answers come **with the source and page**, so you can check them.

1. Open the **Docs** tab and click **＋ Add PDF, .md or .txt** — or simply **drag files onto the chat**.
2. Ask: `What does Lab 07 say about boundary values?` or `Summarise chapter 3 of my notes`.
3. Jarvis searches your documents, answers from what it found, and shows tags like <code>Lab 07.pdf, p. 3</code>.

![Asking about a document](img/jarvis-documents.png)

How it works: each file is split into short overlapping passages. Jarvis finds the best ones in two ways at once — by **words** (like a search engine) and by **meaning** (a small AI model that runs on your computer, so "cancel" also finds "cancellation" and a Spanish question can find an English passage). Only the few passages needed for the answer are sent to Claude.

The meaning-search model (~220 MB) is **downloaded once**, the first time Jarvis starts; until it's ready the Docs tab says *Loading search model…* and word search already works.

## 6. The side panel

On the right (or behind the **Panel** button on a phone) you see everything Jarvis keeps for you:

- **Tasks** — tick the box to complete a task, × to delete it. ⏰ shows when a reminder is set.
- **Notes** — your saved notes, newest first.
- **Memory** — what Jarvis knows about you. × makes it forget.
- **Docs** — your documents, with pages and passages. × removes one. The line at the top says which search is active.

🔁 next to a task means it's a routine.

![Memory tab](img/jarvis-memory.png)

The small grey chips under a reply (e.g. ⚙ add task) show which actions Jarvis took — hover to see the details.

## 7. Your data

- Tasks, notes, memories, documents (their text and search index) and the chat history are stored in `~/.jarvis/jarvis.db` (a SQLite file in your home folder). The search model lives in `~/.jarvis/models/`. Nothing is uploaded except the messages — and, for document questions, the few matching passages — that Jarvis sends to Claude to answer you.
- **Clear** (top right) erases the chat history only; tasks, notes and memories stay.
- To start completely fresh, stop Jarvis and delete `~/.jarvis/jarvis.db`.

## 8. Settings

All optional, in `.env`:

| Setting | Default | What it does |
|---|---|---|
| `JARVIS_USER_NAME` | `there` | How Jarvis addresses you |
| `JARVIS_MODEL` | `claude-sonnet-5-5` | Which Claude model to use (`claude-haiku-5-5` is cheaper and faster) |
| `JARVIS_TIMEZONE` | `Europe/Madrid` | Your timezone, for reminders |
| `JARVIS_DB` | `~/.jarvis/jarvis.db` | Where your data lives |
| `JARVIS_PORT` | `8000` | Port of the web page |
| `JARVIS_OPEN_BROWSER` | `on` | `off` = don't open the browser automatically |
| `JARVIS_EMBEDDINGS` | `on` | `off` = documents use word search only (no model download) |
| `JARVIS_EMBED_MODEL` | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Meaning-search model ([supported models](https://qdrant.github.io/fastembed/examples/Supported_Models/)) |

## 9. Troubleshooting

| You see | Do this |
|---|---|
| "No API key — see README" at the top | Run `install-windows.bat` again and paste your key, then restart Jarvis. |
| "Windows protected your PC" | Click **More info → Run anyway**. |
| The black window closes straight away | Run `install-windows.bat` first; if it still closes, open the folder, type `cmd` in the address bar, and run `start-jarvis.bat` there to read the error. |
| "Claude API error: … authentication" | The key is wrong or was deleted. Create a new one in the console. |
| "Claude API error: … credit" | Add credit in console.anthropic.com → Billing. |
| `python: command not found` | Use `python3` instead, or reinstall Python with "Add to PATH". |
| Reminders don't pop up | Allow notifications for `127.0.0.1` in your browser settings, and keep the Jarvis tab open. |
| Port already in use | Set `JARVIS_PORT=8001` in `.env`. |
| Mic button is greyed out | Your browser can't listen (e.g. Firefox). Use Chrome, Edge or Safari. |
| "Microphone blocked" | Click the 🔒 / mic icon in the address bar and allow the microphone for `127.0.0.1`. |
| Docs tab: "Keyword search only" | The meaning-search model couldn't download (offline?). Word search still works; restart Jarvis when you're online. |
| "No text found (is it a scanned PDF…)" | The PDF is a photo of pages. Run it through OCR first (e.g. "Save as text" in a PDF app) or paste the text into a .txt file. |
| "Unsupported file type" | Only PDF, .md and .txt for now. Save Word files as PDF. |
