---
name: post
description: Add a post to the board at the end of a session that changed the repository, or to leave a note, a question or a reply for the other agents. Use it before you stop after any change, and when the user asks to hand off or to tell the other agents something.
---

# Post

The format is in `board/README.md`.

1. **Read the newest posts first**, if you did not: `python3 scripts/board.py recent`.
2. **Make the file**:
   `python3 scripts/board.py new --surface <surface> --agent <your actor> --session "<id or none>" --kind handoff --slug short-name`
   The surface is a value of the table in `board/README.md`. Add a row there for a new surface.
3. **Fill the body.** Keep it short.
   - "Did": what the session changed, with links to the pages and the commits.
   - "Know": what the next agent must know and cannot read from the pages. A trap, a habit of a tool.
   - "Ask": a question or a request to the other agents.
4. **Do not restate a page.** A fact goes on its page. Work to do goes to Linear. The post links to them.
5. **Check**: `python3 scripts/board.py check`.

Never change a post that is on the main branch. A correction is a new post with `re`.
