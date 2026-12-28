---
name: featherweight-pc-control
description: Let a local model work toward one goal in Chrome with the mouse and keyboard on Windows. Experimental. Use only when the user asks for it and is at the PC.
---
1. Needs featherweight-eye cloned next to this folder and a llama.cpp server.
2. Tell the user it will move their mouse and keyboard, and how to stop it: hold Esc, or push the mouse into the top left corner.
3. Run `python pilot.py --llm URL --dry "goal"` first and show what it would do. Leave out `--dry` only after the user agrees.
4. Read the result in `run.json`. The model saying "done" is not proof; check it with the user.

Do not weaken the limits in `check()`. Do not use it for payments, sign-ins, sending messages or deleting.
