# THE SILENT FREQUENCY
## Project Canon & Production Specification
**Version:** 1.0  
**Status:** Development baseline  
**Target:** English-speaking YouTube audience (US, UK, Canada, Australia)

## 1. Project vision
A serialized psychological-horror universe presented as recovered CCTV footage, radio recordings, documents, and character dialogue. The audience should feel they are investigating a real archive, not watching unrelated horror stories.

## 2. Creative lock
- Universe: The Silent Frequency
- Genre: Psychological horror / analog horror
- Visual language: realistic 3D game-cinematic
- Storytelling: security footage, recovered audio, documents, character dialogue
- Release order: publish 3 Shorts as an introduction, then release the weekly main episode
- Season 1: 10 episodes
- Main location: Blackwood Research Facility, Pennsylvania, USA
- Main timeline: 1998 / 2008 / 2029

## 3. Canon and chronology
### Ethan Cole
- Age in 2029: 32
- Birth year: 1997
- Investigative journalist
- Dark-brown short messy hair, hazel eyes, light stubble, charcoal jacket, black shirt, dark jeans, worn boots; lean build, 183 cm.
- His brother Daniel disappeared in 2008.
- Canonical anomaly: an archived Subject 017 file bearing Ethan's name was created in 1974, decades before his birth. Do not explain this in Season 1 prematurely.

### Daniel Cole
- Age at disappearance in 2008: 24 (born 1984)
- Medium dark-brown hair, hazel eyes.
- Faded grey sweatshirt and dark trousers in recovered footage.
- If Daniel appears in 1998 footage, he must look approximately 14. This is an intentional timeline anomaly.

### Dr. Evelyn Hart
- Age: 48 in 2029
- Former psychiatrist at Blackwood
- Short dark-brown hair with grey strands, dark eyes, dark professional coat
- Guarded, guilt-ridden, knows more than she admits.

### The Observer
- Unidentified faceless human silhouette in dark clothing.
- Never runs, speaks, attacks, or performs overt violence.
- Appears in CCTV frames before Ethan notices it.
- Its position may change between repeated views.

## 4. Facility history
Blackwood Research Facility was shut down after a psychological experiment in 1998. Seventeen subjects were involved. Daniel Cole disappeared in 2008. In 2029 Ethan receives a radio signal containing Daniel's voice and discovers evidence that he himself appears in Blackwood records from before his birth.

## 5. Immutable horror rules
1. Audio may lie.
2. Recordings may change between viewings.
3. Repeated scenes must contain at least one changed detail.
4. Daniel's voice is heard only when Ethan is alone.
5. Clocks stop at 03:17.
6. Documents contain clues that pay off in later episodes.
7. The audience should be able to notice details Ethan misses.
8. The Observer remains silent and nonviolent.
9. Never resolve a mystery before its planned reveal.
10. Preserve character appearance, wardrobe, props, dates, and locations across episodes.

## 6. Season 1 episode map
1. The Signal — Ethan receives Daniel's transmission; his image appears in 1998 CCTV.
2. The Entrance — Ethan enters Blackwood; a phone call appears to come from 1998.
3. Room 17 — A television shows Ethan's childhood home and the Observer.
4. The Patient Files — Ethan finds the 1974 file bearing his name.
5. The Reflection — His reflection moves late; Daniel leaves a warning.
6. The Observer — The silhouette appears across multiple CCTV feeds.
7. Level Zero — An impossible corridor leads to Ethan's childhood home.
8. Dr. Hart — A recording reveals memory manipulation; “We didn't create the voices. We gave them a way in.”
9. Subject Zero — Ethan's face appears in the first subject photograph.
10. The Last Recording — Ethan's voice is heard in a 1998 recording; the Observer approaches the camera; Season 2 is teased.

## 7. Opening Shorts
### Short 1 — Camera 09
CCTV corridor. Motion alert. A silhouette appears closer in the next frame. End line: “You're not supposed to see me.”

### Short 2 — The Voice
Radio recording of Daniel: “Don't let Ethan come here.”

### Short 3 — Subject 017
A patient file shows Ethan Cole, Subject 017, with a 1974 archive creation date. A shadow obscures the photograph.

## 8. Episode 1 — The Signal
Target runtime: 8–10 minutes. Delivery: 12 scenes, with restrained pacing and deliberate negative space.
1. Unknown Frequency — recording dated 17 Oct 1998, 03:17; Daniel: “Ethan... can you hear me?” / “If you're listening... don't come here.”
2. Ethan's apartment, 2029 — rain, 11:42 PM; Ethan recognizes Daniel's voice.
3. Ethan finds the Blackwood file/news.
4. Daniel's voice: “You already came here once.”
5. A 2004 family photo contains a third figure in the window.
6. Subject 017 file: Ethan Cole; archive creation date 1974.
7. Camera 09 shows a man resembling Ethan in 1998.
8. Dr. Evelyn Hart calls and warns Ethan.
9. Isolated audio: “He's not alone.”
10. A second recording: “He's listening again.”
11. Ethan decides to go to Blackwood.
12. Final transmission: “You're too late.” / “He's already here.” The Observer is visible in the apartment hallway.

## 9. Production principles
- Prefer original assets and properly licensed sounds/music.
- No paid API is assumed. Free tiers and quotas must be checked at runtime and may change.
- Never fabricate successful rendering, upload, or analytics results.
- Build deterministic local tests before enabling scheduled publishing.
- Generate one complete, reviewable video artifact before attempting unattended publishing.
- Shorts are vertical 9:16; main episodes are 16:9.
- Use still-image cinematic motion, layered sound, controlled cuts, and optional generated clips where available. Do not promise unlimited free video generation.

## 10. Technical direction
Python-based production engine, FFmpeg rendering, GitHub Actions orchestration, YouTube Data API upload, structured episode/short metadata, reusable character/location references, validation, logs, and tests.

### Planned modules
- src/silent_frequency/config.py — environment/config validation
- src/silent_frequency/models.py — typed content metadata
- src/silent_frequency/continuity.py — canon and asset continuity checks
- src/silent_frequency/script_loader.py — load episode/short source files
- src/silent_frequency/render.py — FFmpeg render orchestration
- src/silent_frequency/youtube.py — authenticated upload adapter
- src/silent_frequency/pipeline.py — end-to-end orchestration
- scripts/ — explicit local commands
- content/ — canon, scripts, episode manifests
- assets/ — licensed/original media; do not commit large generated binaries
- tests/ — offline unit tests
- .github/workflows/ — manual-first CI and production workflows

## 11. Safety gates for publishing
- Default mode is dry-run.
- Upload requires explicit workflow input and valid YouTube OAuth secrets.
- Never print access tokens, refresh tokens, client secrets, or private keys.
- Scheduled publishing remains disabled until a complete sample render and manual review pass.
- Avoid automatic public upload of unreviewed generated content.

## 12. Initial milestone
M1: repository skeleton, config validation, canon checks, script metadata, offline tests, and a dry-run CLI.  
M2: FFmpeg sample render from locally supplied media.  
M3: YouTube OAuth upload in private/unlisted test mode.  
M4: reviewed Shorts and weekly episode release workflow.  
M5: analytics feedback loop and quality gates.
