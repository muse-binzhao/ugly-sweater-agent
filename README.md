# Grandma's Revenge 🧶 — Ugly Sweater Agent

A Fly.io Hack-mas **Ugliest Sweater** entry. The agent lives on a Fly.io
Sprite and knits a procedurally generated, aggressively ugly Christmas
sweater on every visit: clashing palettes, zigzags/dots/diamonds, blinking
lights, a random motif, a verdict, and an ugliness score.

Before knitting, it fetches current animation docs through a **Context7
Sprites connector** — the API key never enters the Sprite.

- Demo: https://bounty-deadline-agent-sweater-catqk.sprites.app
- Run: `python3 agent.py --serve 8080` (Python 3 stdlib only, zero deps)
- Zero cost: Fly welcome credit + Context7 free tier, no card anywhere.
