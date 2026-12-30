import os, re, urllib.parse
from pathlib import Path
import chess, chess.svg

REPO = "Abdullah-PyDev/Abdullah-PyDev"
state, readme = Path("chess/game.txt"), Path("README.md")

board = chess.Board(state.read_text().strip()) if state.exists() else chess.Board()
title = os.environ.get("TITLE", "")
last, note = None, "New game. Make the first move!"

if title:
    m = re.fullmatch(r"chess\|([a-h][1-8][a-h][1-8][qrbn]?)", title.strip())
    move = chess.Move.from_uci(m.group(1)) if m else None
    if move not in board.legal_moves:
        print("Illegal or outdated move")
        raise SystemExit(0)
    san = board.san(move)
    board.push(move)
    last, note = move, f"Last move: **{san}** by @{os.environ.get('PLAYER', 'someone')}"
    if board.is_game_over():
        note += f". Game over ({board.result()}), so a new game has started."
        board, last = chess.Board(), None

state.write_text(board.fen())
Path("chess/board.svg").write_text(chess.svg.board(board, lastmove=last, size=400))

moves = {}
for mv in board.legal_moves:
    q = urllib.parse.urlencode({"title": f"chess|{mv.uci()}", "body": "Just press Create to play this move."})
    moves.setdefault(chess.square_name(mv.from_square), []).append(
        f"[{chess.square_name(mv.to_square)}{'=' + chess.piece_symbol(mv.promotion).upper() if mv.promotion else ''}](https://github.com/{REPO}/issues/new?{q})")
rows = "\n".join(
    f"| {chess.piece_name(board.piece_type_at(chess.parse_square(s))).title()} {s} | {' '.join(v)} |"
    for s, v in sorted(moves.items()))
turn = "White" if board.turn else "Black"
block = f"""<!--CHESS:START-->
<div align="center">

<img src="chess/board.svg?v={board.ply()}" alt="Current chess board" width="400">

{note}

**{turn} to move.** Pick a move, then press **Create** on the page that opens.

</div>

<details>
<summary><b>Show legal moves</b></summary>

| Piece | Move to |
|---|---|
{rows}

</details>
<!--CHESS:END-->"""
text = readme.read_text()
readme.write_text(re.sub(r"<!--CHESS:START-->.*?<!--CHESS:END-->", lambda _: block, text, flags=re.S))
