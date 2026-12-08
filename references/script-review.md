# Reviewing a directed script against the original

A directed script (emotion tags, `{instructions}`, accessory words, timing tags) is only better
than the original if it says the same thing, with the same people, and sounds more natural when
spoken. Write it to these criteria, then have it reviewed against them before the user sees it.

## Criteria

1. **Content kept.** Are the lines, the story and the order of events unchanged? Tags, pauses
   and delivery instructions alone are not content changes; added or reworded words are.
2. **Meaning kept.** Do the tags or instructions make a character feel something else, change
   their personality, or change the relationship between them?
3. **Direction kept.** Has the piece been pushed toward a different story or ending?
4. **Natural.** Do the words and the tags fit the moment? Look for over-acting and forced
   feeling. More tags is not better. A detailed instruction is not a fault in itself: for Qwen,
   breaths and other non-word sounds come out only when the instruction says what happens and
   where (`voice-accessories-languages.md`), so keep those descriptions; flag one only when it
   gives the moment the wrong feeling (a sigh written as tired where the original is fond).
5. **Fits the piece.** Do the overall pace and feeling suit what the piece is (the comment at
   the top of the script, agreed in the brief)? Look for a run of slow, soft or pausing
   instructions in a piece meant to move, or flat, hurried delivery in one meant to calm or
   move the listener.
6. **Better audio.** Will the directed version help the voice carry the feeling and the rhythm
   of the conversation better than the original read as it is?

## Review report

Written in the user's language. The percentages are qualitative estimates, not measurements,
and none of them is a target or a limit: the director is free to interpret the feeling of a
scene. What matters is that the content, the story and the characters stay the user's; a
change in shading is a finding only when it works against them.

| Criterion | Estimate |
|---|---:|
| Original content kept | X% |
| Content actually changed | X% |
| Change in emotional shading | X% |
| Change in story direction or characters | X% |

Then answer plainly:
- Has the content been turned in a different direction?
- Is the directed version natural, at a pace and feeling that suit this kind of piece?
- Is it better than the original, and why?

Finish with the tags and instructions to keep, change or drop, each with its line number and
a reason. Number spoken lines from 1 as the renderer does (the numbers `--redo` takes and
`clips/NNNN` carry), not lines of the file, so a finding maps straight to a fix.

## How the review is run

- Use a separate reviewer: spawn a subagent where the agent platform has one, so the review is
  not anchored on the reasoning that wrote the script. Give it only the original script, the
  directed script and this file (and the files it names); not your notes on why you chose each tag. Without subagents,
  review in a fresh pass, reading the two scripts side by side line by line.
- Apply the drops and changes you agree with, and say which you did not take and why.
- Show the user the directed script together with the review, so they approve both.
