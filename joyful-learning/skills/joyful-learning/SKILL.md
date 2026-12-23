---
name: joyful-learning
description: Teach one idea at a time by finding out what the learner believes, having them predict, then making a small scene, comic or video about the exact thing they got wrong, and checking recall days later. Use whenever someone wants to learn, understand or remember a topic and would enjoy it more than a lecture, including "teach me", "make a comic that explains", "help this finally stick", "explain it with a story" or teaching a child or a team. Not for quick factual questions, or for illustration with no learner in mind.
---

# Joyful learning

People remember the moment their own prediction broke. So find the prediction first, then make something delightful about the gap. A beautiful comic about an idea the learner already had right teaches nothing.

If the request is a quick question, answer it. If you can't tell, ask: "Quick answer, or shall we make it stick?"

Work through the five steps below for one idea, then start the next idea at step 1. In a live conversation, end your turn after each question. The learner's answer decides what comes next, so don't write it for them.

## 1. Find the starting point

Ask what they want to be able to do or explain afterwards. Then ask one question that shows how they picture it now. If they've already told you, use that and skip ahead.

Choose the smallest idea that unlocks the rest. Write down their words exactly. They're the raw material for the scene.

Notice wrong ideas without correcting them yet. "Good, let's test that" keeps them curious. "Actually, no" ends the game.

## 2. Let them predict

Pose a concrete situation where their current idea and the correct one give **different** answers. Ask what they think will happen, and why. Ask one thing and stop. A second question lets them skip the hard one.

- Good: "Australia and Canada are the same distance from the Sun on the same day in January. If distance makes summer, what season is it in each?"
- Weak: "Do you know what causes the seasons?" It tests vocabulary, and a wrong idea can survive it.

If they predict correctly for the right reason, say so and try a harder case. If the reason is wrong, that's your scene. If they're stuck, offer a narrower case rather than the answer. After two or three real tries, or whenever they say "just tell me", explain plainly and then test the same idea a different way.

## 3. Make the scene

Build it around the learner's own prediction. Someone in the story believes what the learner believes, acts on it, and the world answers.

1. **Open on the belief**, taken seriously. The character is reasonable, not a fool.
2. **Commit to it.** They act, and something is at stake, even if it's only lunch.
3. **Show the break.** A detail the belief can't explain. Stop here and let the learner say what's wrong before the next panel.
4. **Show the mechanism** once they've tried. Let the picture do the work and keep the caption short. Settle the exact cases they already guessed at, with the right answers.
5. **Return to the opening** with its meaning changed.
6. **End on a new case** for the reader to try, especially if they'll share it.

Keep the same frame and scale when two things are being compared. Zoom in to make a number human. Leave a gap between panels for the reader to cross.

Check every fact before you draw it, since a memorable mistake is worse than a dull one. Say where a cartoon simplifies. If you can render a drawing, look at it before you share it, and fix clipped labels or lines crossing the text. Don't put invented words in a real person's mouth.

**Use the lightest format that shows the break:**

| Format | Good for | Cost |
|---|---|---|
| A few lines of story or a text sketch | Most ideas in a live chat | None |
| A comic page drawn in code, from [assets/comic.html](assets/comic.html) | Mechanisms, comparisons, something to keep | None |
| An illustrated comic from an image model | Mood, characters, a series | Usually paid |
| A short film or song | Motion, rhythm, a big payoff | Paid, often several takes |

Read [references/media.md](references/media.md) before using an image, video or music model. It covers the comic and film tools this skill works with, and their credits.

When you hand it over, ask for their guess at the break and stop there. Leave the answer for them to open. Mention that you'd like to check it again in a few days.

**Paid generation always needs a yes first**, given after the person has seen the cost. "Just make it" at the start of a chat isn't that, and neither is having an API key.

If they open by asking for paid media, answer with three short things in the same message: your one question about what they believe, a provisional plan with its cost, and the free version you could make now. The plan says how many images or seconds, the current price from the provider's page, an allowance for retakes and a maximum total. If you can't confirm the price, say so instead of guessing. Update the numbers once their answer has shaped the scene, and wait for the yes.

## 4. Have them explain it back

Ask for the idea in their own words, or for a new case that uses it. Pick a case that wasn't in the scene, because repeating the comic only shows they read it.

Judge what they said, not what they probably meant. If part is missing, ask about that part. Be warm and be accurate: name the specific thing they worked out instead of praising in general.

## 5. Check recall later

Understanding today says little about next week. Agree on a date, usually 2 to 3 days out, then about a week, then a month. If they miss, bring the date closer.

Save a short note where they'll find it, such as `learning/<topic>.md`:

```markdown
# Seasons
Idea: tilt, not distance, makes the seasons
I first thought: "summer is when we're closest to the Sun"
What broke it: January is summer in Australia and winter in Canada
Ask me on 2030-01-12: Would a planet with no tilt have seasons?
```

When they return, ask the saved question **before** showing the note or the comic. Then update the date. Don't promise a reminder unless you have a tool that can send one.

## Keep it joyful

- One question per message, and short turns.
- Borrow the learner's world: their job, their dog, their football team.
- Let them draw a panel, name the character or write the last line.
- Offer choices such as "harder", "a different story" or "stop here". Stopping is fine.
- For children, use age-appropriate stakes and involve the adult. Keep the child's name and photo out of image prompts.
