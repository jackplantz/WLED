# Roots Underground dancers: final files

## Models
- `human_male_V2_light.glb`: male body
- `human_female_V2B_light.glb`: female body
- `headphones_male_V2.glb`: headphones fitted to the male head
- `headphones_female_V2B.glb`: headphones fitted to the female head

Bodies: about 4,000 vertices each, rigged with 53 bones (spine, arms, every finger with 3 bones, legs, neck, head). Units are metres, Y up, facing +Z, feet at y = 0. No animation is baked in.

## Materials (already set inside the .glb files)
| Name in file | Used on | Settings |
| --- | --- | --- |
| GlossyBlack | bodies, ear cup centre dots | black, metalness 0, roughness 0.2 |
| Chrome | ear cup shells, sliders, hinges | white, metalness 1, roughness 0.2 |
| Leather | headband, ear cushions | near black, metalness 0, roughness 0.55 |

## Using them in three.js
`dancerMaterials.js` loads a body, attaches its headphones to the `head` bone and sets the materials (all in one place to tweak):

```js
import { loadDancer } from './dancerMaterials.js';
const { body } = await loadDancer('female', '/models/');
scene.add(body);
```

## Lighting notes
- The look is built for coloured lights only, no environment map: each light makes a long coloured streak along the glossy black and a coloured rim on the chrome.
- Lower roughness (toward 0) gives tighter, sharper streaks; at 0 they shrink to pinpoints and the models nearly disappear. Higher gives softer, wider glow.
- An environment map (`scene.environment`) would make the chrome and gloss reflect the surroundings too.

`preview.png` shows both dancers lit by four coloured lights at roughness 0 (left) and 0.2 (right, the final setting).
