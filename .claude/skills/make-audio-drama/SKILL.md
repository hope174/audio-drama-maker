---
name: make-audio-drama
description: Quick reference for writing, checking and making an audio drama in this folder (dramaengine). Load it before writing or changing any drama script, so the syntax, staging recipes and commands don't have to be looked up in Syntax.txt or old scripts.
---

# Making an audio drama quickly

This is a cheat sheet. AGENTS.md has the rules for every drama, and the user's private rules, if they exist, are in
`audio dramas/drama notes/Quick drama guide.txt`, or `Drama rules.txt` if there is no quick guide. Read that first, every time, and follow it over anything here. Look a line
up in `Syntax.txt` only when `check` complains and its suggestion isn't enough.

## Commands (from the Bash tool, in the project folder)

- First of all, in the same command that reads the quick drama guide: `cmd //c "dramaengine\run.bat wake-search"`. It returns at once
  and gets the sound search ready in the background, which can take most of a minute after the computer starts.
- New folder: `cmd //c "dramaengine\run.bat new <drama-name>"` (never `--open`)
- Check: `cmd //c "dramaengine\run.bat check <drama-name>"`. Exit 0 is fine, 1 is script problems, 2 is an engine bug.
  A clean check starts fetching the voices by itself, so run it as soon as the script is written, then go over the timing.
- Make: `cmd //c "dramaengine\run.bat make <drama-name>"` (never `--play` or `--ask-play`)
- One scene: add `--scene <name or number>`. Always make the whole drama before reporting.
- Where everyone is after a script line: `cmd //c "dramaengine\run.bat where <drama-name> <line number>"`
  It prints a lot. Add `| head -6` unless you need the furniture and spots.
- Where everyone is heard at a moment of the made drama, such as mid-walk: `where <drama-name> --at 1:20`
- Sounds: `cmd //c "dramaengine\run.bat find-sound \"<description>\" \"<second description>\" ..."`. Send every missing
  sound in one search, each in its own quotes, and each gets its own list. `words` lists every option word. `voices-off` at the very end.
- Python is not on PATH. Use `"$LOCALAPPDATA/Programs/Python/Python312/python.exe"`. Never run bare `python -`: it
  opens the Windows Store stub and hangs. For a helper script, write it to the scratchpad and run it with that path.
- Engine tests, only after changing the engine: `python -m unittest discover tests` (about a minute),
  `python -m dramaengine.check_syntax_file`, and `make examples\the-lighthouse`.

## Workflow

1. Read the quick drama guide, and only the parts of other notes it points to. Without one, read the drama rules, the characters
   file and the place's notes (house or map file). Skip old scripts.
2. Choose the title. The folder is the title in lowercase with hyphens.
3. Plan the room: where everyone stands, and the one place we listen from. Two people sitting together are heard side by side, near the middle.
4. Write the script. Plan the music for the whole drama before writing it in.
5. Check until clean. Read the "worth checking" notes it lists.
6. Before making, go through the timing by hand: walks against the lines said during them, repeated sounds
   against the lines they must cover, music fades (a fade out ends at its stop line).
   The check does most of this: under "Likely in the finished drama" it lists sounds and lines too quiet or too loud, drawn
   out walks, jumps, and sounds that go along with someone who walks off. Fix those first. Times are close, not exact,
   until the lines have been spoken.
7. Make once. Read the timeline (`output/<Title> - timeline.txt`) and its Mix check. Remake only for a real fault.
   The Mix check now also lists doorway stops, walks too short for their talking, repeating sounds that stop before
   a line about them, and counted sounds that don't match the count. Fix those unless they are on purpose (someone
   waiting at a door to be let in is fine).
8. Count any sounds that a line counts out loud. Run `voices-off`. Report the title, length and file path in
   plain words, plus which sounds are guesses.

## Script syntax

```
# A note
Title: The Title
Even voices: on                       # near and far people are about as easy to hear, so lines need no volume
Mara = Emma, soft                     # cast: name = voice, styles
Keeper = Brian

[use: ready sounds]                   # shared files from audio dramas/ (actions with tested volumes)
[use: house]                          # a place file, which brings in its map

Scene: The Kitchen                    # each scene becomes a chapter
Mara: Plain line.
Mara (soft, quiet): A styled line. Styles go before the colon, never after it.
Keeper (loud, volume 50): Volume is a percentage.
Mara (overlap): Starts with the line before.
Mara (after 0.2): A quick answer: seconds of quiet between the words before and these. Usually about 1.
Mara (cut in 0.3): Starts before the other person has finished.
[pause 2]
```

Sounds and music:
```
[sound: name, nowait, delay 1.5, at Mara, volume 80, skip 2, length 3, fade out 0.3]
[sound: name, 3 times, every 3.45, at Mara]         # repeats; the script waits for the last unless nowait
[sound: name, loop, every 1.5, at spot, up 60]      # beeps every 1.5 s until [stop name]
[stop name]
[music: piece, skip 25, volume 60, fade in 6]  # drops under each line; no duck stops that
[stop music, fade out 6]                             # the fade ENDS here
[ambience: name, volume 65, fade in 3, all around]
[stop all, fade out 8]                               # put [pause 8] before it at the end of a drama
```

Actions and repeats:
```
[action: set down, what, how loud]
[sound: {what}, nowait, volume {how loud}]
[end]
[do: set down, what = plate, how loud = 60]
[do: crack egg, 6 times]
[do: fridge opens and shuts, where = Mara]          # ready sounds actions take where = a person, spot or door
```

## The stage

```
[place: Kitchen]                      # a room from the map, or a new place
[feet: Keeper, Foot_Wood_ShoesWalk]   # footsteps for the rest of the drama
[put: Mara at front of the stove]     # no footsteps
[put: Keeper at Mara, angle -40, distance 0.75]   # beside Mara, measured from the way she faces
[lean: Keeper at Mara, angle -20, distance 0.3]   # a hug: slides close in 1.2 seconds, no footsteps. Lean back with -40, 0.75
[pose: Mara, sitting]                 # standing, sitting or lying
[face: Mara to Keeper]   [face: Mara, ahead]
[follow: Mara]                        # listen from the middle of whichever room Mara is in; voices move
[follow: Mara, closely]               # hear through Mara's ears; the room turns around her
[listener: at spot]   [listener: middle]   [listener: between Mara and Keeper]   # the last: two people side by side, first on the left
[move: Mara to sink]                  # walks there; the voice goes with her; finds the way through doors
[move: Mara to sink, nowait]          # lines go on while she walks
[emitter: kettle, sound boil, at stove, volume 40]   [start: kettle]   [stop: kettle, fade out 1]
[open: front door]   [close: front door]
[Mara: pick up mug]   [Mara: sit on couch]   [Mara: fall asleep]   # deeds the check can verify
```

Walking, since the engine was updated:
- A mover turns the way they walk, at every corner and doorway. Following them closely needs no face lines.
  A face line right after the move still wins. They keep that facing after arriving, until a face or put line.
- One line walks a group. The first name leads; the others keep their place beside the leader the whole way, with
  their own footsteps a moment later, and their lines need no angle:
  `[move: Mara to couch, Keeper on the left, Tom behind right]`
  Places: on the left, on the right (angle -40 and 40, distance 0.75), behind left, behind right (150, 1.2),
  behind, in front. Everyone named must have been put somewhere first. Put them where they belong on arrival.
- `while talking` makes a move last until the lines after it are said (up to the next move, put, place or scene),
  slowing first and then adding steps. It means nowait. Use it whenever people talk while walking:
  `[move: Mara to couch, Keeper on the left, while talking]`
- A plain `[walk: Foot_Set, from angle .., from distance .., angle .., distance .., steps N]` is only for footsteps
  that aren't someone on the stage.

## Traps

- The same emitter or loop can't play twice at once. Stopping one ambience stops them all.
- `stop all` and `[stop name]` also end sounds that play once. After `stop all`, one with under 3 seconds left rings out.
- `[ambience: x, crossfade 4]` overlaps the old background with the new one. `[music: x, end 12 after last words, fade in 3]` works out its own skip.
- `[group: mugs, a, b volume 60]` then `[sound: mugs]`: recordings take turns.
- "hard to make out" in the Mix check means words are covered: turn that sound down there, or move it off the words.
- A plain walk or move has 60 steps at most (150 with while talking).
- A sound name with no file plays a built-in sound. With `[avoid: built-in sounds]` (put it in the shared place
  file) the check refuses it; without it, it is listed under worth checking.
- Spoken text is read literally: write numbers and titles as they should be said.
- `[put: X at <spot in another room>]` while the listener is elsewhere can land oddly. Put people in the room they
  start in, by a spot of that room, and let a move take them through the doors.
- The timeline shows each move as "walks to ..., N steps, until <time>". Check that the lines during a walk end
  near that time, and that nobody stands still in a doorway.
