# How the people were made
They are Microsoft Rocketbox avatars (MIT licence, https://github.com/microsoft/Microsoft-Rocketbox), undressed of modern kit and repainted as this country.
1. `./get.sh Male_Adult_06 ...` fetches one person's model, face shapes and textures (needs the repo's file list in `rb.json`).
2. `./all.sh Male_Adult_06 ...` re-poses, dyes and packs them into `public/assets/ppl` with Blender (about 5 s each; `PPL_SRC` says where step 1 put them).
3. `blender -b --factory-startup -P arm.py` cuts the one arm everybody sees out of their own eyes.
`recipes.json` says, for each person, what to remove, what to dye and whose head to borrow. Hats: `ACC=1 node ../bake-figures.mjs`.
