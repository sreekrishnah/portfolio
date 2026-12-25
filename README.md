# Portfolio village

Interactive 3D portfolio of Sritharan Kalimuthu, built with Next.js and react-three-fiber. Scrolling flies the camera through the gate and on to
each district; drag to look around in 360 degrees, zoom with pinch, Ctrl + scroll or the buttons. Desktop only: phones and tablets
get a short notice and never download the 3D scene.

    npm install
    npm run dev      # http://localhost:3000
    npm run build && npm start

The guide talks through Google's Gemini Live. Put the key in `.env.local` (never in the code; git ignores this file), and in the site
settings of the host under the same name:

    GEMINI_API_KEY=...
    GEMINI_LIVE_MODEL=gemini-live-1   # optional

Without a key everything else works and the guide says that it cannot talk yet. The key stays on the server: `app/api/guide` gives each
visitor a one-time pass that must be used within 2 minutes, lasts 10 and works only for this guide. Its role, voice and rules are
in the same file; after changing them, talk to it and try to talk it out of its rules.

| Where | What |
|---|---|
| `app/village/data/portfolioData.ts` | all texts, projects, certifications and links: edit this to update the portfolio |
| `app/village/scene/` | 3D scene, camera journey, live effects |
| `app/village/ai/`, `app/api/guide/` | the talking guide |
| `app/village/ui/` | cards, labels, navigation |
| `public/village/` | baked models the site loads |
| `public/music/` | background music, starts at the first click or key |
| `tools/village/` | Blender scripts that make those models ([how](tools/village/README.md)); not needed to run the site |
