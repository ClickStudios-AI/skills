# Which image goes where?

| Intent | Input to verify | Reject if |
|---|---|---|
| Build a sheet from a render | GPT Image 2, image_urls containing the approved render | The face, relative scale or clothing changes |
| Compose two people in a workshop | A model accepting multiple image_urls, with subjects and positions described separately | A sheet is missing or two versions of the same identity are attached |
| Animate one approved still | HappyWan, image_url as the opening frame | The input is a sheet, a collage or the wrong shape |
| End on a precise composition | A supported end_image_url with the initial frame | The second image is intended as another actor |
| Reuse independently posed subjects directly in a video | A variant explicitly exposing the correct reference array (for example `image_urls` or `reference_image_urls`) | The name says Reference but the schema only exposes prompt and timing |

## Reproducible image-to-video check

Use a new original character with three visible invariants. In our test a workshop mechanic had short curls, copper glasses and a blue work jacket. Generate a single scene image. Record the returned ID and URL privately. Inspect it before animation. Ask for five seconds of a small smile and a nod without a cut, preserving the glasses and bicycle. Quote the video using that exact URL as image_url. If authorized, render once and inspect the opening, motion and final frame.

The connected image-to-video test preserved these visual markers in one continuous shot. This test does not establish cross-scene identity, voice consistency or persistent aliases. Test a second setup separately with authorization. Do not assume a promotional quote applies to another account.

## Regression cases

- Ask for @iris in a new chat with no project. Recover the approved JSON or ask for the reference.
- Supply a 16:9 sheet for a 9:16 opening. Block the direct handoff. Propose an approved scene frame.
- Supply a variant lacking image_urls. Stop before billing and report the missing field.
- Request an action too long for the selected variant. Split on an intact beat or request a revised plan.
- Ask for an ad with a numerical result and no supporting evidence. Show the product operation without inventing metrics.
- Interrupt a job after receiving its ID. Check status before retrying.
