# Village models

Blender (the `bpy` Python package) scripts that model, light and bake the portfolio village. The website only loads the results in
`public/village/`; Blender is not needed to run or deploy the site.

    uv venv --python 3.13 .venv && uv pip install --python .venv/Scripts/python.exe "bpy==5.2.6" pillow
    python tools/village/layout.py                 # the plan -> app/village/scene/layout.json (stops if anything overlaps or hides a board)
    .venv/Scripts/python tools/village/look.py full top welcome@180   # pictures of the plan, before baking
    .venv/Scripts/python tools/village/build.py    # assemble, light, bake and export everything
    npx tsx app/village/scene/journey.check.ts     # camera route, 360 degree view and boards at 13 window sizes

Everything stands where a rule in `layout.py` puts it: move things there, never by hand. `SHOTS` and `EYE` in it must equal the shots in
`app/village/scene/journey.ts`.

A bake waits in the work folder until every model is done and then goes live in one step, because the shadows are part of the ground's picture:
new shadows under old models look broken. So bake everything after a change of the plan. `--only a,b` is for changes inside a model;
`--hold` and `--publish` let several bakes run side by side.

`build.py` compares every model with Blender's own shape and prints a WARNING if there is a hole or a face too many: look into each one.

## Contract

- `lib.py` toolkit (website axes: y up, +z towards the viewer, metres), `props.py` shared props, `layout.json` where things stand.
- `models/<district>.py` (`gate, plaza, welcome, expertise, experience, achievements, certifications, projects, contact`) each expose
  - `build()` everything static on that pad, plus its lights. Local origin = pad centre (gate: middle of the arch on the ground), y = 0 is the
    paved surface. Do not model the pad disc, kerb ring, paving or roads: `ground.py` does. Stay inside the pad radius and off the road
    that enters from the plaza.
  - `PARTS = [dict(name=, build=fn, at=(x, y, z), ry=0.0)]` pieces the website animates. `fn` models them round their own pivot at the origin.
    They must not also appear in `build()`. `sign` is one frame: the website copies it to `signs` in layout.json and paints the faces (`scene/boards.ts`).
  - `ANCHORS = {name: (x, y, z)}` places where the website adds live effects (fire, cloth flags, glows).
- `models/nature.py` exposes `pine()`, `boulder(seed, w)`, `autumn_tree(h)`, `shrub(h)`, `flower_bush(h)`, `cottage(seed)`, `bridge()`,
  `waterfall()` and `build(layout)` which places everything except the pines.
- `ground.py` exposes `build(layout)`: terrain, pads, kerbs, paving, roads, river beds.
- `build.py` writes `public/village/<group>.glb` (baked, unlit), `public/village/parts/<name>.glb`, `public/village/pine.glb` and
  `app/village/scene/anchors.json` = `{groups: [..], parts: {name: {at:[x,y,z], ry}}, anchors: {name: [x,y,z]}, lamps: [[x,y,z]..], plan, tris}` in
  world coordinates.
