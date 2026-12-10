# Lean Studio: three people, two creative checks

Start here for an agent-assisted vertical film up to roughly four minutes.
Use exactly three real named workers, reusing their host sessions. An
11.5-second local sample works the same way. Do not spin up separate critics,
auditors, or sound reviewers just because the engine can schedule them.
Solo is valid without independent review; opt into Core or Full only when
the crew really needs the extra divisions.

| One real worker | Owns | Checks |
| --- | --- | --- |
| Researcher and Writer | Research ledger, story and screenplay with playable channel choices | The other desks' finished picture and sound in **one** phone-size playback review, not the script they wrote |
| Voice and Sound Director | External takes or explicit no-VO, acting direction separate from speech, cue offsets, Foley, ambience and intentional silence | Notes practical timing on the saved animatic and hands over the measured mix. Does not approve their own sound or get a separate final audit ticket |
| Filmmaker and Editor | Sets/cast, blocking, camera, rough animatic, visemes, final cut and local render | **One** script check of the writer's work before production, not approval of their later picture |

## Start and dispatch

```sh
python main.py init --episode film --living
python main.py studio --episode film --action init --by filmmaker --writer writer --sound sound_director
python main.py studio --episode film --action request --by filmmaker
```

Names map to real host sessions or three verified human contributors. This file
adapter doesn't call an agent provider, enforce a model/token budget, or launch
three personas. Keep the canonical checkout with the director and use the
[existing packet and proposal workflow](studio.md) to submit and apply.
`templates/studio.example.json` is the Lean equivalent for explicit configs;
existing Solo/Core/Full configs still load unchanged.

### 1. Research and screenplay in one writer package

The `story` ticket can update `story.md`, `screenplay.json`, and
`lean-research.json` together. The last is a small ledger, not a fact-checker:

```json
{"schema_version":1,"mode":"original","references":[],"invented":["This scene and its characters are original fiction."]}
```

For an urban legend choose `folklore`; include public HTTPS
`references: [{title,url,supports}]` with the precise folklore/source claim and
list which character, incident, or ending was invented. Verify source support
yourself; do not cite a legend as a factual event. Follow the existing screenplay
and narrative direction files: visual action or original sound first for a
reveal, dialogue for decisions, useful interior narration, and deliberate silence.
The filmmaker submits `script_doctor` from the one real read-through and records
the same read-through in the ordinary cinematic review; the CLI paperwork is
not another reviewer. A writer may submit a draft with stable scene, beat and cue IDs; the filmmaker owns their shot/evidence/playback bindings, not the words.

### 2. Rough picture and sound planning overlap

After the script check, run `request` once. It issues the `direction` and
`sound_plan` packets against the same episode snapshot. Merge disjoint
proposals together with two `--job` flags when practical. One applied change
invalidates open packets based on its old digest: reissue instead of pasting a
stale plan. The filmmaker needn't wait on sound design to build and archive the
rough, but avoid changing canonical inputs midway through a render.

The sound plan is `lean-sound.json`:

```json
{"schema_version":1,"voice":"none","approach":"Rain under the scrape; leave room for the drop.","takes":[]}
```

For external VO use `voice:"external"` and put each performed screenplay cue
ID in `takes` with `mode:"record"` or `"silent"` and a short `direction`.
A cue marked sound-only cannot be silent. `studio --action sound-sheet`
returns clean `spoken_text`, separate `direction`, and speaker/shot timing.
Use externally made local recordings only; there is no synthesis, account,
credential, ElevenLabs API or automatic upload. A silent scene needs no VO
placeholder.

```sh
python main.py plan --episode film
python main.py render --episode film --proxy
python main.py studio --episode film --action check-animatic --by filmmaker
```

The checked rough remains in `build/studio/animatic.mp4` when a later preview
replaces `final/preview.mp4`. The sound desk uses that actual cut and returns
its digest as `observed_animatic`. It proposes `treatment.audio` (and the
existing continuity sound events if needed), then adds `audio_cue` indexes to
the recorded rows in its plan. Put authorized local takes under the episode
before submitting references. Start, trim and duration refer to the actual
file and edit clocks. Previs can use shot-local `timing_only` caption cues
and manual visemes. For finished VO match the screenplay audio index and
optionally authored `dialogue.json` viseme binding to the actual take; for a
spoken bridge across cuts the existing real-recording rule still applies.

### 3. One short final review

The `editor` packet receives the measured local clip durations and offsets
against the rough, plus the same animatic digest. This desk owns conform,
camera, staging, cuts and the dialogue/viseme binding; it cannot rewrite
the original writer's spoken words or the sound desk's source mix. If the
rough reveals a specific upstream issue, use e.g.:

```sh
python main.py studio --episode film --action request-revision --by filmmaker \
  --role sound --file treatment.json --pointer /audio \
  --note "Shorten the extra scrape before the lid closes; listen again at 7.7 seconds."
```

A scene rewrite goes back to `--role story`. A minor timing-only conform keeps
script authorship and uses the existing script fingerprint/read-through update
if the screenplay schedule changes. Script and sound are not overwritten as
shortcuts. One targeted retry per owner is the default; the next unresolved
request escalates rather than quietly cycling through more reviews.

After actual plan/storyboard/review and the new proxy, run `check-picture`.
It enforces the ordinary technical gates and also checks measured audio
boundaries, cue offsets, and the same spoken audio/viseme binding where authored.
It does not transcribe dialogue or judge acting. The sole final `critic` ticket
routes to the existing writer. Watch the exact proxy normally at phone size:
is the action legible, is the prop grounded, do positions match across cuts,
and do speech/caption/mouth, effects and silence line up? Record both in the same result as `final_checks: {picture, sound_sync}`,
using the attached measured report. No separate critic or
audio review job. A rejection names the actual picture or audio owner, the
scene and change that would fix it. It cannot certify the writer's own script.
After the creative pass, ordinary final approval and source-digest checks
still apply. Do not manufacture owner approval or use fixtures to release.
