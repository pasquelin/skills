# What to test for each change

Still: one image for each view. Path: the sequence of the skill. Add each test of the lines that the change touches.

| Change | Tests | What a fixed image does not show |
|---|---|---|
| Shadows | path with a slow camera; light that turns; object that enters a cascade; limits between cascades | edges that tremble, steps between cascades, old shadow in a cache |
| Reflections | object that moves above a mirror; camera that turns; edge of the screen; rough and smooth surface | reflection late by one frame, trails, holes at the edge |
| Temporal filter, upscaling | thin lines; fast object on a plain background; object that uncovers; stop; restart after a cut | trail, blur in motion, grain before it settles |
| LOD, virtual geometry | slow approach and slow retreat through each threshold | jump of shape, light or shadow; two levels that alternate |
| Streaming | fast travel; return; slow disk or network | hole, blurred texture that stays, late object |
| Culling | rotation on the spot; object larger than the screen; shadow of an object outside the view | object that disappears at the edge, lost shadow |
| Global illumination, ambient occlusion | lamp on, then off; door that opens; moving object | light that stays, slow spots, flicker |
| Materials, tone, colour | sphere grid (rough x metal); white and black extremes; two exposures | — |
| Transparency, particles, water | crossing layers; camera that goes through; long simulation | order that changes, trails, loop that jumps |
| Animation | very slow and very fast; 30 and 120 frames per second | wrong motion vector, speed that depends on the frame rate |
| Frame graph, resources, barriers | all the scenes; validation layer on; size change; device lost | old content of a buffer, first frame wrong |
| Shader variants | compile all; compare the variants that must be equal | variant never drawn by the scenes |

## Truth: what the reference must be

1. **Exact**: many samples and no history, no level of detail, no cache; or a path tracer. Best for a new function.
2. **Law**: a rule that must be true. Examples: a white furnace stays white; a point projects where the mathematics say; a frame
   does not depend on the frame before when the history is off; two equal scenes give two equal images.
3. **Before**: the same scene with the code before the change. It finds what changed, not what was already wrong.

A reference made by the tested code itself proves only that the code is repeatable.

## Buffers

Capture them when the final image is wrong, or when the final filter can hide a defect. Useful ones: depth, normals, motion
vectors, shadow map, history weight, image without post-processing. Ask the engine only for what it really has. NaN and infinite values:
test the buffer in float, not the PNG.

## Order of the levels in a team

Each change: level 1, and the scenes of the mechanism. Before a merge: all the still images and paths. Before a release: each
real card, backend and browser. Ideas from the tests of Babylon Lite, Filament (renderdiff) and the validation protocol of
`scottstts/Threejs-Awesome-Graphics-Agent-Skills` (MIT).
