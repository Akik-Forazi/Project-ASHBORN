// Add the "rifle held by its stock" to storyboard panel 4 via the
// image-edit SDK (base64 data-URL input, per image-edit skill).
// SDK is the bun global install (the z-ai CLI drops local files on
// image-edit — "image_to_image task must provide images").
import ZAI from '/home/z/.bun/install/global/node_modules/z-ai-web-dev-sdk/dist/index.js';
import fs from 'fs';

const SB = '/home/z/my-project/download/Project-ASHBORN/game-1/assets/storyboard/the_walk/raw';
const SRC = `${SB}/p4_flicker2_base.png`;
const OUT = `${SB}/p4_rifle.png`;

const b64 = fs.readFileSync(SRC).toString('base64');
const zai = await ZAI.create();
const res = await zai.images.generations.edit({
  prompt: 'The man in black tactical gear walking down the dark industrial '
    + 'corridor is holding a black rifle lowered by its stock in his right '
    + 'hand, muzzle pointing down at the floor, arm relaxed at his side. '
    + 'Keep everything else identical: the man still seen from behind, '
    + 'face not visible, the dark narrow corridor, dim cold emergency '
    + 'lighting, the motionless figures lying on the floor at the edges of '
    + 'the corridor, wet concrete floor, same composition, same cold '
    + 'desaturated color grade, photorealistic film still quality.',
  images: [{ url: `data:image/png;base64,${b64}` }],
  size: '1344x768',
});
fs.writeFileSync(OUT, Buffer.from(res.data[0].base64, 'base64'));
console.log('saved', OUT, fs.statSync(OUT).size, 'bytes');
