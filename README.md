# Anatomica

An exploded-view 3D study app. Pick a subject (human body, plane, cell, Earth, solar system), pull it apart, peel its layers, click any part for a short explanation, and go inside parts to reach the next level down: body > head > eye > retina > rod cell, brain > cortex > neuron > synapse, heart > heart wall > myocyte > sarcomere. An AI guide answers questions about the part you are looking at, with an optional voice.

Live: https://anatomica-1028298736805.us-central1.run.app

## Layout

- `app/`: the web app (Vite, React, three.js, React Three Fiber).
- `server/`: Node server. Serves the built app, the guide endpoint and Kokoro text to speech.
- `tools/`: scripts that build the models in `app/public/models`.
- `skills/exploded-explorer/`: a skill any AI model can use to build its own single-file exploded explorer for any subject. See its README.
- `app/public/built-with/`: the gallery of apps other models built with that skill, live at `/built-with/`.
- `deploy/cloudrun.md`: how to deploy to Google Cloud Run.

## Run locally

```sh
cp .env.example .env   # add your LLM Foundry token
cd server && npm install && PORT=8788 node index.mjs
```

In another terminal:

```sh
cd app && npm install && GUIDE_PROXY=http://localhost:8788 npm run dev
```

The app works without a token; only the guide needs one.

## Credits

Anatomy models are derived from BodyParts3D, (c) The Database Center for Life Science, licensed under CC BY 4.0 (originally CC BY-SA 2.1 Japan).

Code is MIT licensed, see `LICENSE`.
