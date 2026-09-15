# Bounded authority handoff

Use only for a new task or a material scope change, not ordinary resumption.

1. Obtain explicit implementation intent and the current approved scope. The unique author/
   integrator commits the required ADR/Design/Plan and Pending Validation before product work.
   Register the planned work and its real relationships even when no executor exists yet.
   Do not invent a confirmed dependency or create a node merely because a subagent exists.
2. Reuse an appropriate executor first. Check permitted paths, current input availability,
   write isolation and known exclusive-resource ownership before handing work off.
3. Pass exact task/Plan/package identity, authority revision and source paths, code base when
   different, execution configuration, safety boundary and one return route. Link criteria;
   do not copy another requirements checklist into the message.
4. When supported, use `coordination reference-notice` to validate the reference notice.
   Inspect the installed CLI's help/version before relying on optional commands. If unavailable,
   preserve the same compact reference shape; if the host cannot dispatch, say it was not sent.
5. The executor reads the committed scope and acquires the required local admission before
   writes. Preserve dirty work. A handoff receipt is not admission, completion or acceptance.

For material changes, stop affected work at a safe boundary before the author amendment.
Unrelated author commits or an ordinary retry do not automatically require another Plan.
Use a source-linked in-scope finding for normal rework. After handoff, resume the orchestrate
loop rather than waiting for another user reminder; use only already-authorized monitoring.
