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

Open a terminal (macOS: Terminal · Windows: PowerShell) and run:

```bash
git clone https://github.com/ErikSchiller/jarvis.git
cd jarvis
python -m venv .venv
```

Activate the environment (you do this every time you open a new terminal):

```bash
source .venv/bin/activate      # macOS / Linux
.venv\Scripts\activate         # Windows
```

Install Jarvis:

```bash
pip install -e ".[dev]"
```

## 3. Add your key

Make your settings file from the example:

```bash
cp .env.example .env           # macOS / Linux
copy .env.example .env         # Windows
```

Open `.env` in any text editor and fill it in:

```
ANTHROPIC_API_KEY=sk-ant-your-key-here
JARVIS_USER_NAME=Erik
```

`.env` is ignored by Git, so your key never ends up on GitHub.

## 4. Start Jarvis

```bash
python -m jarvis
```

You'll see `Jarvis is running at http://127.0.0.1:8000`. Open that address in your browser. To stop Jarvis, press `Ctrl + C` in the terminal.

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

## 6. The side panel

On the right (or behind the **Panel** button on a phone) you see everything Jarvis keeps for you:

- **Tasks** — tick the box to complete a task, × to delete it. ⏰ shows when a reminder is set.
- **Notes** — your saved notes, newest first.
- **Memory** — what Jarvis knows about you. × makes it forget.

![Memory tab](img/jarvis-memory.png)

The small grey chips under a reply (e.g. ⚙ add task) show which actions Jarvis took — hover to see the details.

## 7. Your data

- Tasks, notes, memories and the chat history are stored in `~/.jarvis/jarvis.db` (a SQLite file in your home folder). Nothing is uploaded except the messages Jarvis sends to Claude to answer you.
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

## 9. Troubleshooting

| You see | Do this |
|---|---|
| "No API key — see README" at the top | `.env` is missing or the key line is empty. Check step 3 and restart Jarvis. |
| "Claude API error: … authentication" | The key is wrong or was deleted. Create a new one in the console. |
| "Claude API error: … credit" | Add credit in console.anthropic.com → Billing. |
| `python: command not found` | Use `python3` instead, or reinstall Python with "Add to PATH". |
| Reminders don't pop up | Allow notifications for `127.0.0.1` in your browser settings, and keep the Jarvis tab open. |
| Port already in use | Set `JARVIS_PORT=8001` in `.env`. |
