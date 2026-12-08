# Gamification Hooks — Wiring Project Activity to the Town/Dock World

The world is a live mirror of the project: real events move the character,
light the lamps, launch the boat, and refill the HUD bars. No hardcoded
numbers, no fake activity.

## Event → World Mapping

| Project event | World reaction | Landmark |
|---|---|---|
| Task started / agent run begins | Hero walks to the work tile; reticle appears under hero | Well / crates |
| Task completed | Crate stack gains a crate; XP bar fills; hero idle-bounces | Crates |
| Build succeeds | Streetlamp flames steady & brighten; boat bobs at dock | Streetlamp |
| Build fails | Lamp flickers red/smokes; HP (stability) drops | Streetlamp |
| Tests pass / fail | XP up & green sparkle at well / HP down, torch sputters | Well, wall torch |
| Commit landed | Flag on the small table raises; milestone chime (if audio exists) | Flag table |
| Release / deploy ready | Rowboat launches from the dock and sails off-edge | **Dock** |
| Logs / long output produced | Well bucket lowers/raises; log crates appear | Well |
| Idle / no activity | Hero idle animation only; lamps dim to ambient | — |

Swap the emblem/mechanic set as a whole (flag skull → guild banner, etc.) and
update the manifest `tags` (`landmark:dock`, `landmark:well`, …) to match.

## HUD (Top-Left, Minimalist Pixel)

- **Red bar — health/stability:** test health, build status, error budget.
  Full when everything is green; drains on failures; refills on recovery.
- **Blue bar — XP/progress:** tasks completed, current sprint/milestone
  progress, or session activity toward a goal.
- Bars are state-driven: render from the same game-state object the event
  hooks mutate. Draw them as chunky pixel bars (segmented blocks) so they
  read at 1×, and keep them in screen space — never depth-sorted.

## Game State Model (Stack-Agnostic)

```ts
type GameEvent =
  | { type: "task_started";  id: string }
  | { type: "task_completed"; id: string; xp: number }
  | { type: "build_failed";  message: string }
  | { type: "build_passed" }
  | { type: "tests_passed";  count: number }
  | { type: "tests_failed";  count: number }
  | { type: "commit";        subject: string }
  | { type: "release";       version: string };

interface WorldState {
  hp: number;            // 0..100 stability
  xp: number;            // 0..maxXp progress toward next milestone
  hero: { x: number; y: number; state: "idle" | "walk"; frame: number };
  selectedTile: [number, number] | null;   // drives the white corner reticle
  boat: "moored" | "launched";
  lampState: "dim" | "lit" | "fault";
  crates: number;        // visual counter for completed tasks
  flagRaised: boolean;   // set by commits/milestones
}

function applyEvent(state: WorldState, ev: GameEvent): WorldState {
  switch (ev.type) {
    case "task_completed": return { ...state, xp: state.xp + ev.xp, crates: state.crates + 1 };
    case "tests_failed":   return { ...state, hp: clamp(state.hp - 10, 0, 100), lampState: "fault" };
    case "build_passed":   return { ...state, hp: clamp(state.hp + 5, 0, 100), lampState: "lit" };
    case "commit":         return { ...state, flagRaised: true };
    case "release":        return { ...state, boat: "launched" };
    // ...
  }
}
```

Adapters translate real signals into `GameEvent`s: CI/webhook payloads, a
dev-server endpoint the agent posts to, git hooks, or a manual dispatch
function exposed in the app. Keep the translation layer thin and testable —
the world renderer only ever sees `WorldState`.

## Rendering Rules

1. **Painter's algorithm:** terrain → objects/entities sorted ascending by
   `depthKey = worldX + worldY` (footprint tile, see `isometric-math.md`).
2. **Bottom-center anchors** from the manifest on every sprite.
3. **Integer scaling only** (1×, 2×, 3×…) and nearest-neighbour filtering;
   disable smoothing (Canvas: `imageSmoothingEnabled = false`).
4. **Selection reticle:** white corner brackets drawn on the ground diamond
   of the selected tile, under the hero's feet when the hero is selected.
5. **Animation:** idle/walk frames from manifest `state` tags; walk only
   while the hero's world position is actually changing.
6. **HUD in screen space**, after the world pass.

## Stack Integration Notes

| Stack | Approach |
|---|---|
| HTML5 Canvas | Single `<canvas>`, requestAnimationFrame loop, atlas drawn via `drawImage` sub-rects from the manifest. Simplest to debug. |
| PixiJS | One `Spritesheet`/`Texture` per manifest sheet, container per depth layer or sortable children with `zIndex = depthKey`. |
| React | Canvas/PixiJS owns the loop imperatively; React state mirrors only HUD + settings. Never store per-frame hero position in React state. |
| Terminal / dashboard | Same `WorldState` + manifest; render tiles/props with the host's primitives (Slack blocks, TUI cells, web components). Keep event hooks identical. |

Detect the target stack from the project (existing `package.json`, framework
config, entry HTML). Ask only when greenfield or genuinely ambiguous:
*"Would you like to target a specific UI or game stack (such as HTML5 Canvas,
React, PixiJS, or a terminal/web dashboard)?"*

## Acceptance Checks

- [ ] Killing/failing a test visibly drains the red bar and faults a lamp
- [ ] Completing a task adds XP and a crate; the hero idles elsewhere
- [ ] A release event launches the boat from the dock
- [ ] Hero walks behind north walls and in front of south walls correctly
- [ ] Reticle tracks the selected tile/hero ground diamond at all zooms
- [ ] Pausing events freezes the world (no fake animation-driven progress)
