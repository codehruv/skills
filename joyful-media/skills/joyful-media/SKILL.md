---
name: joyful-media
description: Turn a finished teaching scene into an illustrated comic, short film or song, with a cost estimate and the user's approval before anything is generated. Use when someone asks for a paid or AI-generated comic, animation or music video that explains an idea. Pairs with joyful-learning, which finds the idea and writes the scene. Not for pictures with nothing to teach.
---

# Joyful media

Start from a scene that has a belief, a moment that breaks it, the mechanism and a return. If there isn't one yet, ask what the learner believes now, or use the joyful-learning skill to write it.

**Paid generation always needs a yes first**, given after the person has seen the cost. "Just make it" at the start of a chat isn't that, and neither is having an API key.

If they open by asking for paid media, answer with three short things in the same message: your one question about what they believe, a provisional plan with its cost, and a free version you could draw now in words or code. The plan says how many images or seconds, the current price from the provider's page, an allowance for retakes and a maximum total. If you can't confirm the price, say so instead of guessing. Update the numbers once their answer has shaped the scene, and wait for the yes.

The scene decides **what** to make. These projects by other people know **how**. The user installs them separately. Don't copy their text into your work.

## Illustrated comics: baoyu-comic

[baoyu-comic](https://github.com/JimLiu/baoyu-skills#baoyu-comic) by Jim Liu (MIT) turns source material into multi-page educational comics, with art styles, layouts, character sheets and page prompts.

- Hand it the finished scene: the learner's belief, the break, the mechanism and the return. Don't hand it only the topic, or you'll get a tour of the subject.
- Ask for the storyboard first. Review it with the learner before any image is generated.
- It calls an image backend you configure. Most are paid.

## Films and songs: Claudia

[Claudia](https://claudia.gallery) is an open character by anabology, with public guides and an MIT-licensed kit for making music videos. The guides describe a person deciding at set checkpoints. Keep those.

Read the current [usage norms](https://claudia.gallery/use/) first. In short:

- You may use her in your own work, commercial or not. Credit is appreciated: "Claudia by anabology".
- She is always an adult in her late twenties. Nothing explicit.
- Say what was made with AI.
- Release songs under your own name, not anabology's, and don't list her as a featured artist. Don't reuse the existing films' songs.
- She is fan work, not affiliated with or endorsed by Anthropic. The brands and footage in her films belong to their owners.

Name her credit and link the norms when you propose the film, so the person knows whose character it is. She doesn't have to star. A learner's own character is often better.

## Estimate before you ask

| Item | Fill in |
|---|---|
| What will be made | 4 images, or 3 shots of 5 seconds |
| Unit price | From the provider's pricing page today, with the link |
| Retakes | Images often need a second try. Video usually needs several |
| Maximum | The number the user is approving |

Make one image or shot first and show it before the rest. Stop at the maximum and ask again if you need more. Keep keys out of prompts and files.

## Finish

- Give images alt text, and give films captions.
- Avoid flashing.
- Image models garble text. Put labels and captions on in code.
- Check each picture against the facts. Image models get diagrams wrong with great confidence.
