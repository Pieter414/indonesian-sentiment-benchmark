# Resume a research session

Open OpenCode at the root of this repository and type **`/status`**. The
briefing gives one recommendation, the work the agent can handle and what
needs your judgment. You can respond in ordinary language. For example:
“We have a writer for half the estimated hours. Compare feasible options,
but leave the design open.”

| View | Use it when you want to… |
| --- | --- |
| `/status` | Recover the question, evidence, bottleneck and next step. |
| `/status deep` | Reconsider what the study can show and what would change the plan. |
| `/status decisions` | Compare choices and trade-offs, then use the prioritised checklist. |
| `/status experiments` | Review recorded outcomes, uncertainty and blockers. |
| `/status week` | See milestones over the last seven local calendar days, including today. |

All views use the same [reviewed checkpoint](../research/current.md). The
[OpenCode command](../.opencode/commands/status.md) asks the agent to run a
[local reader](../scripts/research_status.py). It does not submit work or
contact the GPU server. Job state is limited to what the records say. For
the same briefing outside OpenCode, run from the repository root:

```sh
uv run --offline --no-project python -B scripts/research_status.py
```

Append `deep`, `decisions`, `experiments` or `week` to select a view. NLP's
reader takes precedence over the global briefing. It checks the whole
checkpoint before showing any view. A stale record withholds the briefing.
The weekly view groups dated milestones by local day. An empty week reports
the gap without carrying an old task into the week's results.

### Write a decision for the checklist

In `Open decisions`, put constraints, deferred work and pending evidence
in plain text first. Give each actionable choice its own heading and a
short explanation. For example, this fictional choice has two alternatives:

```markdown
### P1 · Do first · Choose how to review the draft

**Which review comes first?** A claims review catches unsupported conclusions.
A copy edit is faster. I recommend checking the claims before polishing the text.
```

Use a unique `P` number for a briefing choice or an existing `D` number
for a recorded open decision. Use `Do first` for blockers, `Do next` for
upcoming work and `Can wait` for optional choices. For multiple choices
the reader shows a summary table in priority order. Within each priority,
list prerequisites first. Each heading produces one unchecked item below
the details. `Agent` supplies a separate offer of help. Say what choice
or permission it depends on. The reader rejects saved checkboxes.
Context alone creates no tasks. If records are incomplete, say what is
missing. If all decisions are resolved, say so explicitly.

Reply with the ID and your choice. Ticks and suggested replies never change
the records or authorise a run. During an authorised handoff, record an
actual decision in the decision log before removing it from the checklist.

## Choose how much to delegate

You can ask in plain language. “Where were we?” requests the local briefing.
“Does this change work?” requests local verification. “Prepare the experiment”
requests a preview. “How did the run go?” checks recorded jobs first. OpenCode
can select the matching skill; the commands below select it explicitly. This
repository keeps its own briefing. Deep and experiment views can add a local
task or job receipt when available.

| Example | What to expect |
| --- | --- |
| `/learn quiz me on linked threads` | Practice one skill with a clear stopping point. Other modes: `brainstorm`, `debate`, `challenge` and `teach-back`. |
| `/verify` | Check the Git diff, checkpoint, synthetic checkpoint tests, lint and formatting. The agent should also test the specific change. |
| `/run` | List trusted recipes. `/run null-screen` previews the synthetic four-family check locally. No submission until explicit approval of that plan. |
| `/collect` | Recover an existing run by its receipt. A validated result contains approved aggregates only. |
| `/wheel Build an offline guide to the sampling options using synthetic examples` | Delegate a bounded engineering task. Review the result, or use `/wheel pause`, `/wheel resume` and `/wheel close`. |

Ask “Why do linked threads matter?” for a direct answer. Say “Teach me how
to choose a sampling unit” for a lesson. It starts with one goal, a test of
understanding and a scope limit. You get one question at a time, up to three.
The lesson closes earlier if you demonstrate the goal, repeat a misconception
without progress, go off topic or ask to stop. The verdict explains what you
demonstrated and whether that is enough for the original task.

The agent saves learning notes only with your consent. `/learn progress`
shows recent notes, `/learn history TOPIC` shows saved levels, and
`/learn forget TOPIC` removes the topic and its history. `/learn clear`
removes all learning notes for this checkout.

The agent offers wheel mode for end-to-end delegation and waits for consent.
Wheel uses project-local task history stored outside Git. It works during the
conversation, with a limit of eight checkpoints or two consecutive retries.
Pausing work does not terminate a remote job.

Only the CPU-only synthetic enumeration in `scripts/check_stage5_null.py`
has a launch recipe here. It uses `configs/simulations/stage5-v0.yaml`.
It does not advance F3 or authorize a repeat of previously spent research.
The launch gate requires a clean checked revision, a matching clean remote,
the pinned SSH helper and host, sufficient resources and an approved plan.
Keep local changes intact if verification says `working-copy-only`.
The agent must observe the [remote safeguards](../CLAUDE.md#remote) and
ask for any missing scientific or operational authorization.

## What survives a new conversation

- [Roadmap](roadmap.md) and [protocol](research/protocol.md): scope and rules.
- [Decisions](../research/decisions.md): who approved a change, why and on
  what evidence. Only record approvals actually given.
- [Experiment log](../research/experiment_log.md): predictions and plans
  before execution, then outcomes, uncertainty, failures and deviations.
  Keep protocol and result revisions separate.
- [Checkpoint](../research/current.md): a short summary with evidence links,
  one next step and its owner. [Lessons](../research/lessons.md) holds
  reusable corrections. Keep private material out of all these records.

## Agent handoff procedure

The agent maintains the checkpoint during authorized work. `/status` itself
only reads. After a decision, result, blocker or stage change:

1. Update the authoritative record first. Compare the decision and experiment
   logs, current stage page, permission record, documentation index, roadmap
   and protocol. Preserve historical entries. Resolve factual discrepancies
   from dated evidence. Flag unresolved conflicts to the researcher; never
   infer consent from silence or mark a proposed run complete.
2. Edit `research/current.md` in place. Keep its headings, set `Reviewed:`
   to the local review date, and aim for 150 to 250 words in the default view.
   Write the finding and its limits in plain language. Use `Reflection` to
   explain an alternative and what would change the plan. Separate
   observed results from planning estimates. Include any recorded running,
   failed, blocked or proposed experiments. Add dated `- YYYY-MM-DD · …`
   lines under Milestones. Retain at least the current week, pruning older
   lines when summarizing. Keep the full history in the logs.
3. After review, run the following and replace only the checkpoint's
   `<!-- Evidence … -->` comment with the output:

   ```sh
   uv run --offline --no-project python -B scripts/research_status.py --evidence
   ```

4. Run the default view and the relevant detail view. Confirm the next
   action follows from the evidence and the approval boundary remains clear.
   If a source changes during handoff, review it again.

The reader compares short SHA-256 fingerprints of the Markdown files in
`RECORDS`, including local edits, and checks checkpoint section names, dates
and links to those files. When the study moves on, review this allowlist
alongside the checkpoint. A changed record, even a formatting edit, can
withhold the briefing. Reconcile it in an editing session. Never update the
marker automatically. Matching fingerprints show that the reviewed files
are unchanged; they cannot judge scientific validity or detect events that
were never recorded. Milestones are curated, not inferred from Git activity.
