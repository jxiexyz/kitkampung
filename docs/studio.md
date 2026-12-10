# Studio: delegated filmmaking without simulated departments

KitKampung is still the same local film engine. [Audit of the underlying pipeline](studio-audit.md) explains what is reused. Story and screenplay first, direction and departments second, edit and evidence third, independent Critic and normal release approval last. A single director owns the episode. Departments propose changes; they do not edit one canonical file at the same time.

## Choose a production profile

- **Lean (default recommendation for films around four minutes or shorter)**: three real workers: Story Researcher/Writer, Voice/Sound Director, and Filmmaker/Editor. Use the [short Lean workflow](studio-lean.md), with one consolidated script check and one consolidated phone-size picture and sound check. The orchestrator never hires another reviewer automatically.

- **Solo**: one named director. No independent badge, no pretend roles, no requirement to hire a critic. Existing story, script and picture checks and approvals still apply. Run a Solo dispatch if it helps structure a handoff to yourself.
- **Core**: story, screenplay, independent Script Doctor, direction, camera, animation, editor, a technical picture checkpoint and independent Film Critic. A smaller real crew can assign multiple contributor roles to one worker. Their identity is listed once for each relevant assignment, not presented as several different participants.
- **Full**: Core plus relevant departments based on features or explicitly selected roles. Options include character design, world/latar, performance/acting, external voice/manual visemes, sound, independent continuity, and finishing. A purely visual short usually should not request voice. Different actors and rooms do not automatically require every role.

A versioned local JSON config names the role assignments, cap and concurrency. This explicit **Core** example binds four identities, not the Lean default. It also lives in `templates/studio-core.example.json`. Alias them to real people or separately run agents on your host:

```json
{
  "schema_version": 1,
  "profile": "core",
  "adapter": "file",
  "director": "director",
  "workers": {
    "story": "writer",
    "screenplay": "writer",
    "script_doctor": "reader",
    "direction": "director",
    "camera": "camera",
    "animation": "director",
    "editor": "director",
    "critic": "reader"
  },
  "features": [],
  "max_parallel": 2,
  "max_revisions": 2
}
```

The adapter does not start inference or verify identities on its own. Run a genuine specialist via your host's native delegation, or invite a real assigned collaborator. Pass the specific request, a restricted snapshot directory and assigned file responsibilities; ask for a result, not permission to change the repo, run unknown commands or manufacture approvals. When the host supports them, `hints[ROLE].model/skill/budget` are suggestions in the packet; the host must explicitly implement them or disclose that it ignored them. The concurrency number limits open packet slots, not actual compute use. Provider credentials never enter packets. Import externally generated performances locally; this is not a voice engine and does not talk to ElevenLabs.

## Run it from an episode

```sh
python main.py init --episode rice --living
# Optional test fixture: seed the original illustrated rice-and-rain proof.
python -m examples.studio_rice --episode rice
python main.py studio --episode rice --action init --input crew.json
python main.py studio --episode rice --action status
python main.py studio --episode rice --action request --by director
# Hand the returned request to the named host agent; it writes a separate local result JSON.
python main.py studio --episode rice --action submit --by writer --input writer-result.json
python main.py studio --episode rice --action apply --by director --job job-0001-story
```

Requests in `build/studio/requests/JOB/` contain `request.json` and exact source file copies under `snapshot/`. Use their listed IDs, ownership templates, source fingerprint, dependency handoffs, guidance and any routed repair. Imported recorder media is not copied to packets; its bytes participate in the existing source fingerprint. Live output files are not overwritten by specialists. Compute absent-field `expected: null` or an existing value fingerprint using `studio --action expected --file treatment.json --pointer /shots/@runoff/camera`. Preserve IDs. An empty path replaces a complete specifically owned source. For objects in lists use `@ID`, not a position liable to change across revisions. These are controlled values, not shell commands. If a Core or Full production omits Character Design or World, Direction inherits just those source files; when a specialist is configured, the specialist retains ownership.

Example worker submission fields:

```json
{
  "schema_version": 1,
  "job": "job-0005-camera",
  "role": "camera",
  "worker": "camera",
  "source_hash": "<64 hex from its request>",
  "kind": "handoff",
  "summary": "Locked floor insert; the wet grains and edge remain on the same side of the edit.",
  "provenance": {
    "kind": "native_agent",
    "session": "your-host-stable-session-id",
    "receipt": "Reference to the actual host invocation of this assigned camera task."
  }
}
```

Use `kind: proposal` plus `changes: [{file,path,op,expected,value}]` to make a real edit; `op: remove` omits value and cannot delete a source or ID. Use a handoff only for genuine production notes when no edit is needed. Use a reviewer result `kind: review`, `decision: pass|revise`, `findings`; Film Critic must include the exact `evidence_sha` printed on the current request. A rejection names `route,file,path,problem,repair,verify` for each finding. In Core/Full, a Film Critic may not serve as conductor or contributor, and a contributor's session cannot be reused for review. In Lean, the same three sessions cross-review only the other departments' explicitly scoped output; the writer's picture/audio check never approves their own screenplay. This enforces declared identities and independent assignment; the operator still attests who really ran each packet. Use `test_fixture` only for synthetic tests; such histories cannot release a production.

`apply` can merge two ready disjoint proposals with repeated `--job`. All candidates must refer to the identical snapshot; overlapping JSON paths or stale source values reject the whole batch. The single coordinator locks its operations and writes a recovery journal before changing bytes. Other open tickets are superseded when work changes so the director can reissue them. Layout edits produce the usual stale plan/review proofs. Do not edit the episode concurrently in another editor. If the process crashes with its lock retained, confirm the old process has stopped, set aside the lock, then use `studio --action recover --by director` before touching sources. This is a collaborative production protocol, not an operating-system sandbox or remote transactional service.

Rejections route only to a real upstream owner and invalidate dependents. The director can inspect the history and reissue the relevant scope. Escalation stops at the configured revision cap rather than looping. A creative pass is not a fact-check or authorization to release. Do not use `fixture` for real results or call manual entries separate native agents.

## Picture, approval and retained lessons

Complete the actual engine read-through, including the [causal](kausalitas-cerita.md), [event-first](voice-first-experience.md), [living](adegan-hidup.md) and [all scene starts](scene-starts.md) gates. The pipeline prevents a naive stage declaration from bypassing them. Studio never writes `script-review.json` or an approval. If the legitimate script editor updates only that file after initializing a Studio, use `studio --action adopt-readthrough --by director` to check the real findings, invalidate pending picture work and record that exact source revision. Publish nothing from the coordinator.

The rice rehearsal uses [grounded water and matte grains](water-surface.md), with a visible wet timber joint, a fixed table runoff path, and one vertical roof drip.

Run normal `plan`, `review`, `storyboard`, and `render --proxy` after all picture authors finish. Run `studio --action check-picture --by director`. It checks named script review, evidence and actual decoded current proxy. Issue the Film Critic request; provide the actual authorized current preview. Only a verified result on the exact digest can clear the Studio gate. Then run the **existing** explicit `approve`, native `render` and `validate --decode`. If the project has authorization for the internal director to complete a preview, write that fact in the actual signed note; do not say the owner watched or approved it. Unmanaged or older episodes are unaffected. Editing/damaging the clip or misplacing a Studio journal does not remove a persistent Studio gate.

Only after a genuine rejected locator was repaired, the changed picture was verified again and the independent critic accepted the new exact preview, optionally run `studio --action lesson --by director --job ORIGINAL_REJECTION --note "specific transferable correction" --reuse`. Later requests see compatible local, opted-in, current-source lessons by existing `screenplay.brief.tags`; stale proofs disappear, and synthetic roleplay never appears as evidence. Existing storyboard feedback/learning still works independently.
