# featherweight-pc-control

A local language model uses the PC by itself. It gets one plain goal, the words on the screen, and general controls: click, type, press,
scroll, wait, done. No task is scripted.

**Experimental, and not yet working reliably.** In its two real runs (Gemma 4 E4B, "open YouTube and play a song") it opened Chrome by
itself but did not finish the task. In one of them a click landed in another program. That hole has been closed and is covered by a
test, but the fix has not been tried in a real run.

A separate add-on: it is not part of [Featherweight](https://github.com/Akira-official/featherweight). It needs
[featherweight-eye](https://github.com/Akira-official/featherweight-eye) to read the screen, and any llama.cpp server.

## Use (Windows 10/11)

    git clone https://github.com/Akira-official/featherweight-eye
    git clone https://github.com/Akira-official/featherweight-pc-control
    pip install -r featherweight-eye/requirements.txt -r featherweight-pc-control/requirements.txt
    cd featherweight-pc-control
    python pilot.py --llm http://127.0.0.1:8080 --dry "Open Chrome and go to YouTube."

`--dry` decides without touching anything; leave it out to let it act. `--rounds 25 --seconds 300` limit the run.

**To stop it: hold Esc, or push the mouse into the top left corner.**

## Safety

It moves your real mouse and keyboard. Stay at the PC while it runs. Whatever the model decides, the code allows only:

- Chrome, and the Start menu to open it
- a short list of keys (no Win+R, Alt+F4 or Delete)
- clicks on words that do not look risky: Buy, Subscribe, Sign in, Delete, Send, Accept and similar are refused

The last rule matches words, so it lowers the risk but is not a guarantee. Chrome may be signed in to your accounts.
`run.json` records the words that were on the screen. Keep it private.

## Tests

    python -m unittest test_pilot

## License

[MIT](LICENSE)
