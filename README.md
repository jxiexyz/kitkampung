# Kampung Senja Kit

A local **native 9:16** animation kit for illustrated village stories: mauve and copper dusk, muted materials, readable faces and clothes, rooted rice plants in field plots, and stable cameras with real depth layering. This is an independent project; it does not need ShadowKit or a network connection to render.

In the original demo, **Lonceng di Pematang** (*Bell on the Field Path*), Sari catches up to Bayu on a raised path. Bayu hears something, and an insert separates a moving bell from a stationary ribbon. The story, characters, art and example audio were made for this kit. Reference footage is not bundled; see the [reference breakdown](docs/reference-breakdown.md).

For delegated short films, start with [Lean Studio](docs/studio-lean.md): three real workers and one final phone-size playback check.

## Run locally

Requires Python 3.10+, FFmpeg and ffprobe, with the libx264 encoder on your PATH.

```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

python main.py demo --episode lonceng
python main.py plan --episode lonceng
python main.py review --episode lonceng
python main.py stills --episode lonceng
python main.py render --episode lonceng --proxy
```

Watch `episodes/lonceng/final/preview.mp4` and check warnings and stills in `build/`. Revise the source as needed, then rerun the plan, review, and proxy. Use the actual reviewer's name and an accurate note before exporting the master:

```sh
python main.py approve --episode lonceng --by "Actual reviewer" --note "Watched the preview and checked continuity."
python main.py render --episode lonceng
python main.py validate --episode lonceng --decode
python -m unittest discover -s tests -v
```

The master, `final/episode.mp4`, is H.264/yuv420p with square pixels at **1080×1920**, not upscaled. Projects accept 24 or 30 fps. The 450×800 proxy is for review only. Master approval is tied to a hash of the actual sources, not a name; editing story, cast, world, shots, or audio invalidates the previous approval. Local approval is neither publication nor owner approval.

Use `python main.py init --episode new_story --living` for a new narrative production. Use plain `init` for a minimal practice project.

| Location | Purpose |
|---|---|
| `AGENTS.md`, `docs/` | Production and QA workflows, art direction, authoring, and reference analysis |
| `configs/`, `schemas/`, `templates/` | Local palettes, starter files, and version 1 schemas |
| `episodes/<id>/story.md`, `treatment.json` | Story and shot intent, time, camera, action, cuts, captions, and audio mix |
| `episodes/<id>/cast.json`, `worlds.json`, `audio/` | Character design, world geometry, and audio you are authorized to use |
| `kampung/` | Camera projection, validation, actor and environment animation, rendering, captions, and export |
| `examples/`, `tests/` | Original data-driven demos and tests |

The runtime includes eye/look/lens keyframes, depth layering, assembled paths/fields/plants/houses/props, front/rear/profile staging, blinks and gestures, wind in foliage, color grading, clean SRT captions, and imported music/effects/VO. It does **not** provide TTS, automatic phoneme alignment, video tracking, reference assets, automatic networking, or full 3D generation. Illustrative walk cycles, contacts, and visual references still need to be watched. See [authoring](docs/authoring.md) and [review](docs/review.md).

## Story, performance, and editing

- **Story and screenplay.** [Draft brief and dialogue](docs/storytelling-workbench.md) before shot blocking, then bind actual evidence, choices, reveals, narration, and clean captions to the cut. Two independent rehearsal episodes use the same tools. [Editorial workbench](docs/editorial-workbench.md) covers hooks, escalation, payoff, `brief`, `storyboard`, `review`, and reusing verified lessons with `learn`. It includes custom prop examples.
- **Narrative production gate.** [The narrative guide](docs/cinematic-narrative-gate.md) checks story and read-through before preview and render. Choose picture, reaction, dialogue/offscreen voice, sound, silence, or narrator according to the beat. Use [causality](docs/kausalitas-cerita.md) to connect decisions, triggers and outcomes, not to force a formula. [First experience](docs/voice-first-experience.md) protects real reveals, effects and lines from spoilers and recaps.
- **Openings and concurrent action.** [Place-to-character openings](docs/pembuka-tempat-dan-tokoh.md) keep location reveals, optional titles and place narration before cutting to already-moving characters. [Living scenes](docs/adegan-hidup.md) verify action and cue timing without counting camera motion as acting. Ordinary titles remain serif; horror overlays can explicitly select bundled Creepster. Old workflows remain compatible.
- **Local performances and sound.** Export clean words per performer and keep directions separate. Record voice externally and import the resulting local media. [Dialogue and NPCs](docs/dialog-dan-npc.md) support manually authored visemes, closed mouths during pauses, and episode-local character blueprints. [Cross-cut sound and prop continuity](docs/kontinuitas-suara-dan-prop.md) keeps one take across picture cuts and one world-space prop with real grip/contact. Useful for a mistaken sound source, reaction, hand-off, or reveal without recap.
- **Character staging.** The optional illustrated rig improves the face, hands, hair, shoes, and clothing on the same motion system. Inspect the real cast with `python main.py design --episode NAME --character ID`. [Character design](docs/character-design.md) and [body heading and gaze](docs/arah-dan-lirikan-karakter.md) cover facing and turns. [The movement library](docs/movement-library.md) covers sit/stand, bed transitions, crouch, low reaches and startles; chairs, beds and benches provide actual support marks. Try `python main.py motion-demo --episode jeda`.
- **Camera direction.** [Long optical zoom](docs/zoom-optik.md) goes from a wide to a focused close view in one stable setup, with a real actor or prop target. [Cinematic direction and POV](docs/cinematic-direction.md) covers authored angle and movement, phone/flashlight inserts, and continuity.
- **Apparitions.** [Ghost design and motion](docs/kit-hantu.md) supports episode-local creatures: a shrouded *pocong* with short hops or a floating/still long-haired silhouette. Set face geometry, eyes, jaw, cloth, color, and expression. Use `ghost` for blueprints/sheets or `design` for imported cast. [Apparition staging](docs/hantu-samar-dan-reveal.md) supports hidden, brief partial, and full climax appearances and measures teaser exposure across cuts. Ordinary human episodes and ungated old projects are unchanged.

## Sets, atmosphere, and finishing

- **Rimba.** Choose `rimba_night` or `rimba_day` for layered canopy, cool lamp-lit nights or warmer daylight, and stilt-house stairs and interiors. See [style and footing](docs/rimba-style.md) and the [Rimba reference notes](docs/rimba-reference-breakdown.md). Existing palettes remain available.
- **Readable geography.** Choose one clear landmark, a real action route, and up to three contextual cues in one world. `setting` supports ridges and slope edges across angles; `outcrop` is a grounded rock, not a backdrop card. [Setting foundations](docs/fondasi-latar.md) covers paths, stairs, framing and checks. [Contextual dressing](docs/dressing-konteks.md) adds a few grounded details in a room, porch or forest without blocking the route. Both are opt-in.
- **Houses and doors.** [Bilik houses](docs/rumah-bilik.md) have opaque woven bamboo walls, wooden frames, steps, porch supports and explicit door/window openings. Interior lamps can tint the weave without making it transparent. [Timber, graded yards and mounted lights](docs/fondasi-rumah-kayu.md) cover an original approach or entrance. [Packed earth, hinged doors and handles](docs/tanah-dan-pintu.md) covers warm earth, real open/close motions, clear thresholds, and a matching door state after a cut.
- **Clean finishing.** The kit does not add digital grain or rely on a sharpen filter. Gradients, lighting, weave and actor edges come from the render; see [clean finishing](docs/finishing-jernih.md). [Ground cover](docs/ground-cover.md) and [weather](docs/weather.md) are authored, opt-in layers.

Repository instructions and starter guidance are in English. Example stories may use Indonesian or another language for cultural authenticity; author your own dialogue, captions and VO in the language of your production. Existing episode content and machine field names do not need translation.
