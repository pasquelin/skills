# Symptom, probable causes, quickest test

The list is a start. The true cause can be another one.

| You see | Look first at | Quickest test |
|---|---|---|
| All black | error of validation; camera inside an object; clear after draw; wrong target; NaN spread by the bloom | output a constant colour, then the depth |
| Black or white spots that grow | NaN or infinite: division by 0, `pow` of a negative, `normalize(0)`, `sqrt(-x)`, `acos(>1)` | show `x != x` in pink before the filter |
| Trail behind an object | history not rejected; no motion vector for this object; matrix of the frame before not saved, or saved too late | history off; show the motion vectors |
| Trail where nothing moves, behind an object that left | uncovered area not detected | show the rejection mask |
| Blur in motion only | history filtered again at each frame; jitter not removed from the motion | history off; jitter off |
| Trembling of the whole image | jitter in the matrix but not in the resolve; two passes with two jitters | jitter off |
| Shadow edges that swim with the camera | origin of the cascade not fixed to the texel grid; size of the cascade that changes with the view | camera that moves by less than one texel; show the cascade |
| Stripes on lit faces | shadow bias too small; low depth precision | bias x 4: they disappear, but the shadow comes off the object |
| Step in the shadow at one distance | limit between cascades without a mix; other bias in each one | one colour for each cascade |
| Old shadow, old light | cache not invalidated by this change | cache off |
| Reflection late | buffer, matrix or list of the frame before | stop the motion: the difference disappears in one frame |
| Reflection cut at the edge | nothing outside the screen; no other source | turn the camera slowly |
| Jump of shape | LOD without a transition; two thresholds equal in both directions; object and shadow at two levels | one colour for each level |
| Two surfaces that fight | same depth; near plane too close; depth not reversed | near plane x 10 |
| Objects that disappear at the edge | bounding box too small, not animated, or from the frame before | culling off |
| Too dark, too light, faded | sRGB applied two times or never; linear texture read as sRGB; alpha multiplied two times | grey ramp at 0.5 |
| Oblique or shifted image | row padding (256 bytes in WebGPU) ; wrong size after a resize | image of 256 pixels wide |
| Different on another card | uninitialized memory; out of range access; precision `f16`; derivative in a branch; missing barrier | validation on; clear all; `f32` |
| Wrong only on the first frame, or after a resize | history not reset; resource not ready | reset by force |
| Flicker without motion | order that changes (sort, hash, atomic); noise without accumulation; two passes that write the same place | `compare.mjs still`; seed fixed |

Shadows, sources: https://learn.microsoft.com/windows/win32/dxtecharts/common-techniques-to-improve-shadow-depth-maps and
https://therealmjp.github.io/posts/shadow-maps/

## See inside

- WebGPU: labels on all the objects, `pushErrorScope`, `getCompilationInfo()`, a storage buffer for the values of one pixel.
- Metal: Xcode, Capture GPU Frame, or `MTL_CAPTURE_ENABLED=1` and `MTLCaptureManager` for a file. Shader validation: `MTL_SHADER_VALIDATION=1`.
- Vulkan, Direct3D 12, OpenGL: RenderDoc. An application without a window needs a capture started by its API. Direct3D 12: also PIX.
- wgpu: `RUST_LOG=wgpu=warn`, `DeviceDescriptor.trace` to replay, `naga` to see the translated shader.
