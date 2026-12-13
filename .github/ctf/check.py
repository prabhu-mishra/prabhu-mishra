"""Judge for the profile CTF.

Players open an issue titled `proof: <sha256 of "flag:username">`.
The real flags live only in the FLAGS repository secret, and a proof is bound to the
submitter's username, so a public proof can't be reused by anyone else.
After a capture it redraws the board and scoreboard SVGs (desktop in assets/, phone in assets/m/).
"""
import hashlib, json, os, re, pathlib, datetime, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import render

challenges = json.loads((ROOT / "ctf" / "challenges.json").read_text())
secret = {f["id"]: f["flag"] for f in json.loads(os.environ["FLAGS"])}
title = os.environ.get("TITLE", "").strip()
login = os.environ["LOGIN"]
SOLVERS = ROOT / "ctf" / "solvers.json"
solvers = json.loads(SOLVERS.read_text()) if SOLVERS.exists() else {}


def proof(flag, user):
    return hashlib.sha256(f"{flag}:{user}".encode()).hexdigest()


m = re.fullmatch(r"proof:\s*([0-9a-fA-F]{64})", title)
hit = None
if m:
    p = m.group(1).lower()
    hit = next((c for c in challenges if c["id"] in secret
                and p in (proof(secret[c["id"]], login), proof(secret[c["id"]], login.lower()))), None)

if not m:
    msg = "That title isn't a proof. Use `proof: <64-character sha256>`, as the README shows."
elif not hit:
    msg = "Wrong proof. Either the flag is wrong, or you hashed a different username. Keep digging. 🔍"
elif hit["id"] in solvers.get(login, {}).get("flags", []):
    msg = f"You already captured **{hit['name']}**. Go find the others."
else:
    first = not any(hit["id"] in s["flags"] for s in solvers.values())
    me = solvers.setdefault(login, {"flags": [], "points": 0, "last": ""})
    me["flags"].append(hit["id"])
    me["points"] += hit["pts"]
    me["last"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    SOLVERS.write_text(json.dumps(solvers, indent=1))
    msg = f"🚩 Captured **{hit['name']}** (+{hit['pts']}). You're on the board, @{login}."
    if first:
        msg += " 🩸 **First blood!**"

ranked = sorted(solvers.items(), key=lambda kv: (-kv[1]["points"], kv[1]["last"]))
solves = {c["id"]: sum(c["id"] in s["flags"] for s in solvers.values()) for c in challenges}
for mobile, folder in ((False, ROOT / "assets"), (True, ROOT / "assets" / "m")):
    folder.mkdir(exist_ok=True)
    (folder / "ctf-board.svg").write_text(render.board(challenges, solves, mobile))
    (folder / "ctf-scoreboard.svg").write_text(render.scoreboard(ranked, len(challenges), mobile))
(ROOT / "comment.md").write_text(msg + "\n")
