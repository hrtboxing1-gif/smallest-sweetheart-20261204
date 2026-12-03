"""Smallest Sweetheart: a tiny warm companion.

Reads one case per run from /input/<id>.in and writes the answer to
/output/<id>.out (stdin/stdout fallback for local runs). One JSON line
in, one JSON line out: {"reply": ..., "remember": [...]}.
"""
import json
import os
import re
import sys

MOOD = {
    "happy": "yay", "sad": "sorry", "tired": "rest", "anxious": "breathe",
    "angry": "vent", "excited": "woohoo", "lonely": "beside", "bored": "game",
}
WORD = re.compile(r"[^\W_]+", re.UNICODE)


def words(s):
    return WORD.findall(s)


def is_name(w):
    return w != "I" and w[:1].isupper()


def names(s):
    return [w for w in words(s) if is_name(w)]


def solve(case):
    name = case["name"]
    mood = case["mood"]
    msg = case["message"]
    hist = case.get("history") or []
    user = [h[6:] for h in hist if h.startswith("user: ")]
    last_comp = None
    for h in hist:
        if h.startswith("companion: "):
            last_comp = h[11:]
    # Lines the message brings up: share a word of 3+ chars, ignoring case.
    msg_words = {w.lower() for w in words(msg) if len(w) >= 3}
    recalled = []
    for line in user:
        if any(len(w) >= 3 and w.lower() in msg_words for w in words(line)):
            for n in names(line):
                if n not in recalled:
                    recalled.append(n)
    # Reply: name + exactly one mood word, recalled names, plain filler
    # that holds no other mood-list word and no banned phrase.
    # .get() guards an unexpected mood value instead of crashing the run.
    reply = "%s, %s! I am here, and I am listening." % (name, MOOD.get(mood, "yay"))
    if recalled:
        reply += " I remember %s." % " and ".join(recalled)
    else:
        reply += " Tell me more, I am listening."
    # Rule 8: never repeat the last companion line word for word.
    if last_comp is not None and [w.lower() for w in words(reply)] == [
        w.lower() for w in words(last_comp)
    ]:
        reply += " I am listening."
    # Remember: every name in the message, packed into short entries.
    msg_names = []
    for n in names(msg):
        if n not in msg_names:
            msg_names.append(n)
    remember = []
    cur = ""
    for n in msg_names:
        nxt = (cur + " " + n).strip() if cur else n
        if len(nxt) > 90:
            remember.append(cur)
            cur = n
        else:
            cur = nxt
    if cur:
        remember.append(cur)
    return {"reply": reply, "remember": remember}


def run_case(text):
    case = json.loads(text)
    out = solve(case)
    return json.dumps(out, ensure_ascii=False) + "\n"


def main():
    inputs = []
    if len(sys.argv) > 1:
        inputs = [(a, None) for a in sys.argv[1:]]
    elif os.path.isdir("/input"):
        inputs = [
            (os.path.join("/input", f), f[:-3])
            for f in sorted(os.listdir("/input"))
            if f.endswith(".in")
        ]
    if inputs:
        for path, cid in inputs:
            with open(path, encoding="utf-8") as f:
                text = f.read()
            if cid is None:
                cid = os.path.splitext(os.path.basename(path))[0]
            os.makedirs("/output", exist_ok=True)
            with open("/output/%s.out" % cid, "w", encoding="utf-8") as f:
                f.write(run_case(text))
    else:
        sys.stdout.write(run_case(sys.stdin.read()))


main()
