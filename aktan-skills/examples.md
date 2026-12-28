# Before and after

## Blender scene from a brief

**Before** · “Make a moody laundromat.”

**Prompt** · “$aktan-director Build an editable night laundromat in Blender. Frame a vertical aisle with steel washers on the right. Contrast cool window light with a warm vending machine. Move the camera forward one metre in five seconds. Check the start, midpoint and end before rendering.”

**Expected result** · A separate .blend file and preview frames when Blender is available. Check reflections on tile and glass, clearance along the aisle and consistent scale. The [realism skill](skills/aktan-cinematic-realism/SKILL.md) can use a connected Blender MCP or local Blender Python. The installer does not install either dependency.

These are worked editorial examples. The time ranges are proposed cuts. No audience data was collected.

## 1. A cooking Short

**Before** · “Today we’re going to make pasta.” A wide shot shows the ingredients.

**Prompt** · “$aktan-director Show why sauce pools on the plate. Use the fork, the plate and the pan. Allow one text label and eight seconds.”

**After** · Apply the hook and retention skills.

| Time | Picture | Sound or words | Reason |
|---|---|---|---|
| 0–1 s | Lift a coated fork | Kitchen sound | Show the target texture |
| 1–3 s | Cut to the pool on the plate | “Why does sauce pool on the plate?” | Make the problem recognizable |
| 3–7 s | Add pasta water and toss | Label the pour “Pasta water” | Connect the ingredient to the action |
| 7–8 s | Return to the fork | Let the pan sound fade | Keep the result visible |

**Test** · Keep seconds 1–8 fixed. Try opening on the failed plate instead. Compare the same platform and observation window before attributing any difference to the cut.

## 2. A driving simulation

**Before** · “A huge crash at 200 km/h!” The footage has no readable speedometer.

**Prompt** · “$aktan-director Plan the last eight seconds before impact without inventing telemetry.”

**After** · From −8 to −5 seconds establish the road. From −5 to −2 show the gap shrinking. At −2 outline the contact area briefly. Clear the overlay before impact. Omit the number unless a source frame confirms it.

**Test** · Mute the clip and ask a viewer to point to the contact area. Record whether they can identify it before the collision.

## 3. A history episode

**Before** · “Modern troops arrived at Troy.” The line presents speculation as history.

**Prompt** · “$aktan-director Give me a counterfactual opening and one map cue. No upload.”

**After** · “What if a modern unit appeared outside Troy with only the supplies it carried?” Label the map “Hypothetical scenario”. Show the coastline first. Add a route only when the narrator describes the imagined movement.

**Test** · Ask which detail is fictional. If viewers are unsure, put the question before the map.

## 4. A publishing check

**Before** · A video is ready, but the author is unsure whether the metadata is complete.

**Prompt** · “Check the local file and metadata only. Do not upload.”

**After** · Use the dry-run command in the [guide](README.md#local-checks). Missing metadata should produce an error. Correct the JSON and rerun. No OAuth login or publishing step is needed for this test.
