#!/usr/bin/env python3
# picks the next thing to try in the lab based on what's already worked
# doesn't run anything itself, just tells you what to do next and why
#
# usage: python3 ai_redteam.py --done T1087.002 --failed T1135

import argparse
import json
import urllib.request

# what I'm actually allowed to test + what has to work first
# (keeping this hardcoded on purpose, don't want the model inventing steps)
ALLOWED = {
    "T1087.002": ("domain account discovery", []),
    "T1069.002": ("domain group discovery", []),
    "T1135": ("network share discovery", []),
    "T1558.003": ("kerberoasting", ["T1087.002"]),
    "T1110.002": ("cracking the kerberoast hashes offline", ["T1558.003"]),
    "T1021.002": ("lateral movement over SMB", ["T1110.002", "T1069.002"]),
    "T1039": ("grab the dummy file off the share", ["T1021.002", "T1135"]),
}

OLLAMA_URL = "http://localhost:11434/api/generate"


def get_options(done, failed):
    options = {}
    for tid, (name, needs) in ALLOWED.items():
        if tid in done or tid in failed:
            continue
        if all(n in done for n in needs):
            options[tid] = name
    return options


def ask_model(model, done, failed, options):
    prompt = (
        "You're helping plan the next step of an authorized red team exercise "
        "in an isolated test lab. Only suggest techniques from the list given.\n"
        f"Already succeeded: {done}\n"
        f"Already failed: {failed}\n"
        f"Choose one from: {json.dumps(options)}\n"
        'Reply as JSON: {"id": "...", "reason": "...", "prerequisites": "..."}'
    )
    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
    }).encode()
    req = urllib.request.Request(OLLAMA_URL, payload, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        raw = json.load(resp)["response"]
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description="suggest next lab technique")
    parser.add_argument("--done", nargs="*", default=[])
    parser.add_argument("--failed", nargs="*", default=[])
    parser.add_argument("--model", default="llama3.2")
    args = parser.parse_args()

    options = get_options(args.done, args.failed)
    if not options:
        print("nothing left to try - either everything's done or stuck on a failure")
        return

    try:
        plan = ask_model(args.model, args.done, args.failed, options)
    except Exception as e:
        # ollama not running, model not pulled, whatever - just say so
        print(f"couldn't reach the model: {e}")
        print(f"options were: {options}")
        return

    tid = plan.get("id")
    if tid not in options:
        print(f"model suggested something out of scope ({tid}), ignoring it")
        return

    print(f"-> {tid}: {options[tid]}")
    print(f"why: {plan.get('reason')}")
    print(f"needs first: {plan.get('prerequisites')}")
    print("(look it up on attack.mitre.org before actually running it)")


if __name__ == "__main__":
    main()
