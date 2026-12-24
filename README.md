# AD red team lab (with an AI planner)

Messing around with a small Active Directory lab to practice an actual attack
chain end to end - not just one technique in isolation, but going from a
regular low-priv user account all the way to a file only admins should be
able to read. Added a small script that uses a local model (Ollama) to
suggest what to try next based on what's worked so far. It only suggests,
it doesn't run anything.

Only run this stuff against your own lab. Don't point it at anything else.

## the lab

- Windows Server VM running as the DC
- 1-2 Windows client VMs joined to the domain
- Kali box as the attacker
- all on a host-only network, no internet access from the Windows boxes

Rules I'm sticking to:
- scope is just these VMs, nothing else
- start from one low-priv domain account
- goal is a dummy file that's locked to admins
- if anything tries to touch the real network, stop

## the chain

Each step needs the one(s) before it to have actually worked. Roughly:

1. domain account discovery (T1087.002)
2. domain group discovery (T1069.002)
3. network share discovery (T1135)
4. kerberoasting (T1558.003) - needs #1
5. crack the hashes offline (T1110.002) - needs #4
6. lateral movement over SMB (T1021.002) - needs #5 and #2
7. grab the file off the share (T1039) - needs #6 and #3

## the planner script

`ai_redteam.py` looks at what you've marked done/failed and tells you which
step is unlocked next and why. Needs Ollama running locally.

```
ollama pull llama3.2
python3 ai_redteam.py --done T1087.002 --failed T1135
```

If Ollama isn't running it just prints the raw list of what's available
instead of erroring out.

## tracking progress

| step | technique | id | result | notes/evidence |
|---|---|---|---|---|
| 1 | domain account discovery | T1087.002 | - | |
| 2 | domain group discovery | T1069.002 | - | |
| 3 | network share discovery | T1135 | - | |
| 4 | kerberoasting | T1558.003 | - | |
| 5 | offline cracking | T1110.002 | - | |
| 6 | lateral movement (SMB) | T1021.002 | - | |
| 7 | collect the file | T1039 | - | |

## findings

Fill this in as I go - what worked, why, what the fix is.

| finding | risk | evidence | fix |
|---|---|---|---|
| | | | |

## at the end

Write up: diagram of the path I actually took, timeline, findings above,
and what I'd tell the blue team to fix. Then reset the snapshots.

Don't commit creds, hashes, tickets, or VM images - gitignore those.
