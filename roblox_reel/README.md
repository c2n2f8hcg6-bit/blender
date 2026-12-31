# The Liar's House: a Roblox-style story reel made in Blender

A 9:16, ~80 s "In this town…" story reel built entirely from code. It copies the format of the three
reference TikToks (see `REEL_ANALYSIS.md`) and tells a new story: in this town, every lie shrinks your house.

| File | What it does |
|---|---|
| `REEL_ANALYSIS.md` | Measured breakdown of the 3 reference reels and the formula copied |
| `story.json` | The script: 25 narration beats, each with its shot names (`*word*` = yellow caption) |
| `make_voice.py` | Narration with Kokoro TTS (local), one clip per beat → `build/voice.wav`, `build/timings.json` |
| `build_scene.py` | Builds the whole film procedurally in Blender: town, blocky characters with face swaps, props, 51 animated shots → `build/reel.blend` |
| `render.py` | EEVEE render of previews or frame ranges → `build/frames/` |
| `compose.py` | One-word pop captions (ASS), synth music bed + SFX, loudness to −14 LUFS, final mux → `build/liars_house.mp4` |
| `assets/LilitaOne-Regular.ttf` | Caption font (SIL Open Font License, `assets/OFL.txt`) |

## Rebuild
```bash
pip install kokoro-onnx soundfile        # Python 3.11 env for TTS
pip install bpy pillow                   # Python 3.11 env for Blender (bpy 5.0)
python make_voice.py kokoro-v1.0.onnx voices-v1.0.bin build    # model files: github.com/thewh1teagle/kokoro-onnx releases
python build_scene.py
python render.py range 1 2386 67 3       # 720x1280, 3 TAA samples (upscaled to 1080x1920 at mux)
python compose.py audio
python compose.py video
```
Open `build/reel.blend` in Blender 5.0 to tweak any shot by hand. Shots are keyed between the frame
ranges in `build/shots_frames.json`.

## Episode 2: "The Million Dollar Button"
Everyone in town gets a button: press it and you get $1,000,000, but somebody disappears. Patryk is the
only one who never presses it. Opens on a flash-forward hook ("Patryk is the last person left in this town")
and ends on a choice for the viewer ("What would you do?").

| File | What it does |
|---|---|
| `story_ep2.json` | Script (29 beats, 41 shots), top label cards (`"label"`), pauses, SFX cue list, music mood |
| `shots_ep2.py` | Episode 2 cast (Patryk the bunny, Max), props (button stands, cash, money mountain, poofs) and shots; run inside `build_scene.py` |
| `make_voice_ext.py` | Builds the voice track from a pre-made narration take (`assets/voice/ep2_narration_david.mp3`, ElevenLabs "David", eleven_v4) cut into beats at its pauses, plus Patryk's "PATRYK!" squeaks (`assets/voice/squeak_*.wav`) |

Every script reads the story and build folder from the environment, so episode 1 rebuilds unchanged:
```bash
export REEL_STORY=story_ep2.json REEL_BUILD=build_ep2
python make_voice_ext.py build_ep2          # narration take + squeaks -> voice.wav, timings.json
python build_scene.py
python render.py range 1 2055 67 3
python compose.py audio
python compose.py video                  # -> build_ep2/million_button.mp4
```

## Episode 3: "The Golden Button (Part 2)"
Patryk presses the golden button: everyone comes back, the money and the mansion vanish, the town
cheers Patryk, and that night Max finds a black button ("a BILLION dollars... it takes EVERYONE").

| File | What it does |
|---|---|
| `story_ep3.json` | Script (25 beats, 32 shots), labels, SFX cues, end card "FOLLOW FOR / PART 3!" |
| `shots_ep3.py` | Loads `shots_ep2.py` (cast, props, helpers) and adds the part-2 props and shots |
| `assets/voice/ep3_narration_david.mp3`, `ep3_narration_words.json` | ElevenLabs take and its word timestamps (exact line cuts and caption timing) |

```bash
export REEL_STORY=story_ep3.json REEL_BUILD=build_ep3
python make_voice_ext.py build_ep3 && python build_scene.py && python render.py range 1 1871 67 3
python compose.py audio && python compose.py video   # -> build_ep3/golden_button_part2.mp4
```

## Episode 4: "Locked In"
Every night the whole town parties (pool party, pizza party, a goldfish's birthday), but Leo trains alone
on his court, shouting "HUSS!" on every move. His friends laugh; a year later he hits the last-second
shot to win the championship, and that night a pro scout steps out of the shadows with a $1,000,000 contract.

| File | What it does |
|---|---|
| `story_ep4.json` | Script (23 beats, 37 shots), labels, SFX cues, no music, end card "FOLLOW FOR / PART 2!" |
| `shots_ep4.py` | Cast (Leo, teammates, scout), Leo's night court, party street, championship arena, shots |
| `assets/voice/ep4_narration_david.mp3`, `ep4_narration_words.json` | ElevenLabs take and its word timestamps |
| `assets/voice/ep4_huss_synth.wav` | ElevenLabs "HUSS!" call used in the repo build (the original call stays local, not in git) |

```bash
export REEL_STORY=story_ep4.json REEL_BUILD=build_ep4
python make_voice_ext.py build_ep4 && python build_scene.py && python render.py range 1 2090 67 3
python compose.py audio && python compose.py video      # -> build_ep4/locked_in.mp4
```

## Episode 5: "Views Town"
Nobody in town looks up from their phone: the only thing that matters is views, and every post and swipe
makes the "PATRYK!" sound. Sardino Sprintino (a sardine in red sneakers, an original meme creature) gets
fifty million views and takes the top of the leaderboard. Everyone fights for number one with bigger
stunts and crazier memes, but nobody has a real friend, except Mia, who has zero views and flies her kite.
When the WiFi goes down the town panics, hears her laughing and, for the first time, looks up. Someone
secretly films it, and the video hits one billion views; Mia doesn't even know. Who filmed it?

| File | What it does |
|---|---|
| `story_ep5.json` | Script (19 beats, 37 shots), labels, SFX cues, named calls, no music, end card |
| `shots_ep5.py` | Cast (Sardino Sprintino, Mia, creators, the hooded filmer), phones, view bubbles, the posting close-up, the town-hall leaderboard screen, WiFi tower, shots |
| `assets/voice/ep5_narration_david.mp3`, `ep5_narration_words.json` | ElevenLabs take and its word timestamps |
| `assets/voice/ep5_sardino_call.wav` | ElevenLabs "Sardino Sprintino!" call ("Gianmarco - Roman Italian Male") |

Beats can name a call (`"call": "sardino"`); `sfx_files` adds recorded sound cues (the PATRYK post/swipe
sound: the committed synthetic clip, or a local original that is not in git). `narration_skip` drops a
line of the take without recording it again.

```bash
export REEL_STORY=story_ep5.json REEL_BUILD=build_ep5
python make_voice_ext.py build_ep5 && python build_scene.py && python render.py range 1 1793 67 3
python compose.py audio && python compose.py video      # -> build_ep5/views_town.mp4
```

## Episode 6: "Don't Open the Door"
In this town, nobody opens the door at 3 AM, because that is when Tung Tung Tung Sahur comes. Leo thinks
it is just a meme, until the knocking starts. He looks through the peephole, jumps out of the window and runs
to his best friend Sam, who opens the door as Ballerina Cappuccina. The whole town has turned brainrot:
Tralalero Tralala runs down the street, Bombardiro Crocodilo flies over, and anyone who hears the call
changes. Leo hides behind the bins, until his phone plays a new video by itself, and his hands turn to wood.

| File | What it does |
|---|---|
| `story_ep6.json` | Script (21 beats, 33 shots), labels, SFX cues (wooden knocks, phone buzz), named calls with word times, no music, end card |
| `shots_ep6.py` | Tung Tung Tung Sahur (log, bat), Ballerina Cappuccina (Sam), Tralalero Tralala, Bombardiro Crocodilo and his bomb, brainrot heads for the townsfolk, Leo (skin that turns to wood), his bedroom, the peephole view, the phone close-ups, shots |
| `assets/voice/ep6_narration_david.mp3`, `ep6_narration_words.json` | ElevenLabs take ("David") and its word timestamps |
| `assets/voice/ep6_*_call.wav`, `ep6_tung_phone.wav` | ElevenLabs calls: Tung, Tralalero and Bombardiro ("Gianmarco - Roman Italian Male"), Ballerina ("Manuela"); the phone version is band-limited |

A call can carry `"words": [[start, end], ...]` so its captions follow the voice.

```bash
export REEL_STORY=story_ep6.json REEL_BUILD=build_ep6
python make_voice_ext.py build_ep6 && python build_scene.py && python render.py range 1 1700 67 3
python compose.py audio && python compose.py video      # -> build_ep6/dont_open_the_door.mp4
```

## Episode 7: "The Last Sahur" (16:9, the YouTube finale)
Part 2 of "Don't Open the Door". Leo has until sunrise before he turns into a log for good. He gets past
Tralalero with a sneaker, finds "WAKE UP FOR SAHUR" at the end of the video and understands: Tung only wanted
to wake the town for breakfast, and nobody ever answered. Leo opens the door. Tung smiles, knocks Bombardiro's
bomb into the sky and hits the biggest drum in town; everyone wakes up, and the whole town comes to sahur.
The next night... Brr Brr Patapim knocks.

| File | What it does |
|---|---|
| `story_ep7.json` | Script (63 beats, 87 shots), `"landscape": true`, labels, SFX cues, calls with word times |
| `shots_ep7.py` | Loads `shots_ep6.py`, then adds the sneakers, Leo's opening front door, Tung's faces (sad, shouting, tear), the drum on the town hall and its sound rings, breakfast tables, the sunrise, Brr Brr Patapim, shots |
| `assets/voice/ep7_narration_david.mp3`, `ep7_narration_words.json` | ElevenLabs take ("David"); word times from a DTW alignment against a local Kokoro read of the same lines |
| `assets/voice/ep7_patapim_call.wav`, `ep7_tung_drum.wav` | "Brr brr Patapim!" ("Gianmarco"), and the Tung call with a drum-hall echo |
| `youtube_compilation.py` | One 16:9 video: cold open, episodes 1-6 framed on a blurred copy with their titles, then episode 7 and an 18 s end screen (Patapim knocking, part 3 teaser); writes YouTube chapters. `--original` uses the builds with the original calls, `--reuse` keeps parts already encoded |

`"landscape": true` renders 1280x720 (`render.py`, scale 67) and composes 1920x1080 with captions placed for 16:9.

```bash
export REEL_STORY=story_ep7.json REEL_BUILD=build_ep7
python make_voice_ext.py build_ep7 && python build_scene.py && python render.py range 1 5516 67 3
python compose.py audio && python compose.py video      # -> build_ep7/the_last_sahur.mp4
python youtube_compilation.py build_ep7/in_this_town_all_episodes.mp4
```

## Episode 8: "The Kid With No Power"
In this town everyone gets a superpower on their tenth birthday. Mia gets fire, Jay gets speed... Leo blows
out his candles and gets nothing, and the whole party calls him ZERO. A week later the sky turns red and a
giant meteor falls on the town. Fire can't stop it, speed can't outrun it. Only Leo doesn't run: he closes
his eyes, and a shield opens over the whole town. His power only wakes up when someone needs saving. But a
hooded stranger watches from a rooftop... someone sent that meteor.

| File | What it does |
|---|---|
| `story_ep8.json` | Script (16 beats, 25 shots), labels, SFX cues, the ZERO chant with word times |
| `shots_ep8.py` | Stand-alone cast and sets: Leo, Mia (fire hands), Jay (speed streaks), a flying kid, the party (banner, cake with ten candles), the meteor, the shield dome, the blast, the hooded stranger with red eyes and a small meteor over his hand; red and dusk skies |
| `assets/voice/ep8_narration_david.mp3`, `ep8_narration_words.json` | ElevenLabs take ("David") with its own word times |
| `assets/voice/ep8_zero_call.wav` | "Zero! Zero! Zero!": six local Kokoro voices, pitched up and layered |

`compose.py` has new cues for it: `crackle` (fire), `zap` (speed), `rumble` (the meteor), `shield`, `blast`.

```bash
export REEL_STORY=story_ep8.json REEL_BUILD=build_ep8
python make_voice_ext.py build_ep8 && python build_scene.py && python render.py range 1 1341 67 3
python compose.py audio && python compose.py video      # -> build_ep8/the_kid_with_no_power.mp4
```

## Episode 9: "The Number Above Your Head"
In this town everyone has a number above their head: how many people love them. Max has 900, Leo has 0.
Leo helps everyone (groceries, a bike, his lunch) and his number never moves. One night Max's number falls,
900... 400... 12, when the town finds out he was only nice for the numbers. Max sits alone in the rain; Leo
sits down and shares his umbrella, and both numbers turn to ONE. Across the street an old man's number
reads MINUS one hundred.

| File | What it does |
|---|---|
| `story_ep9.json` | Script (16 beats, 25 shots), labels, SFX cues |
| `shots_ep9.py` | Numbers over every head (text that always faces the camera, swapped per frame), the bench, groceries, bike, lunch box, umbrella, rain (two stacked layers of drops), the old man with the top hat and cane, night lamps |
| `assets/voice/ep9_narration_onyx.wav`, `ep9_narration_words.json` | Local Kokoro read ("am_onyx"), line by line; word times from the read |

`compose.py` has a `rain` cue for it (single drops tapping, no hiss).

```bash
export REEL_STORY=story_ep9.json REEL_BUILD=build_ep9
python make_voice_ext.py build_ep9 && python build_scene.py && python render.py range 1 1617 67 3
python compose.py audio && python compose.py video      # -> build_ep9/the_number_above_your_head.mp4
```

## Episode 10: "100 Words"
In this town you only get one hundred words for your whole life, counted above your head. Kids waste them on
memes ("Skibidi!" "Sigma!" "Bruh!"), Max ran out before he turned ten, and Leo never says a word, so
everyone calls him weird. Then his house catches fire with his little sister Lily inside. Leo speaks for the
first time ("Lily! Follow my voice! I'm right here!") and keeps talking until she is out. His counter says ONE.

| File | What it does |
|---|---|
| `story_ep10.json` | Script (18 beats, 25 shots), SFX cues, the meme shouts and Leo's line with word times |
| `shots_ep10.py` | Loads `shots_ep9.py` (counters over every head), then adds Lily, the house fire (flames, smoke, firelight), the burning bedroom, counters that roll down word by word, shots |
| `assets/voice/ep10_narration_puck.wav`, `ep10_narration_words.json` | Local Kokoro read ("am_puck"); the hook faster and driven harder |
| `assets/voice/ep10_memes_call.wav`, `ep10_leo_call.wav` | Kids' shouts and Leo's first words: local Kokoro voices, pitched up |

```bash
export REEL_STORY=story_ep10.json REEL_BUILD=build_ep10
python make_voice_ext.py build_ep10 && python build_scene.py && python render.py range 1 1325 67 3
python compose.py audio && python compose.py video      # -> build_ep10/100_words.mp4
```

## What If #1: "What if Earth stopped spinning for 1 second?" (stickman series pilot)
The first of a second series, in a city of its own (the Roblox town and cast are hidden): glass and brick towers,
wide streets with crossings and traffic lights, modern lamps, trees in planters, a far skyline. Stick figures, an energetic narrator (3-2-1 countdown, big hook title) and
checked facts (the ground at the equator moves at about 1,670 km/h; in one second that is about 464 m; the
poles barely move). The stickman flies east past a jet, cars, trees and houses follow, the wind outruns any
tornado, a wave rolls over the town, and the only calm place is the North Pole.

| File | What it does |
|---|---|
| `story_wi1.json` | Script (13 beats, 24 shots), labels, SFX cues |
| `shots_wi1.py` | Stick figures (white head with an outline, thin limbs, a jacket, a cap or a beanie) built on the `Actor` rig; the globe in space with stars, a speedometer, flying cars, trees and houses, a jet, wind streaks, a tornado, a giant wave, the North Pole with a polar bear |
| `assets/voice/wi1_narration_liam.mp3`, `wi1_narration_words.json`, `wi1_scream.wav` | ElevenLabs take ("Liam - Viral Short-Form Storyteller") with word times; the stickman's scream |

```bash
export REEL_STORY=story_wi1.json REEL_BUILD=build_wi1
python make_voice_ext.py build_wi1 && python build_scene.py && python render.py range 1 1556 67 3
python compose.py audio && python compose.py video      # -> build_wi1/what_if_earth_stopped.mp4
```

## Episode 11: "Wrong Chat" (the everyday-disaster format)
A new format for the Roblox channel: no slow "In this town" opening, frame one is the disaster. Leo's face
and the message he just sent ("Mr. Brown is the WORST teacher ever lol") to the class group chat, with
the teacher in it. No signal to delete it, so he runs across town past a dog, over a fence and around a
grandma... and Mr. Brown turns his phone around: he sent "Class 6B is the WORST class ever" to the same
chat. Now they both explain it to the principal.

| File | What it does |
|---|---|
| `story_ep11.json` | Script (15 beats, 28 shots), the hook title, SFX cues (with a dog's bark) |
| `shots_ep11.py` | Phone screens drawn with PIL (the chat, the members list, "Delete for everyone? NO SIGNAL!", the teacher's view) on a big phone and on hand phones; Leo's room, the principal's office, the porch bench, a fence, a dog, a grandma with shopping bags |
| `assets/voice/ep11_narration_liam.mp3`, `ep11_narration_words.json` | ElevenLabs take ("Liam") with word times |
| `assets/voice/ep11_woof.wav` | The dog: a local Kokoro "Woof!", pitched down |

```bash
export REEL_STORY=story_ep11.json REEL_BUILD=build_ep11
python make_voice_ext.py build_ep11 && python build_scene.py && python render.py range 1 1261 67 3
python compose.py audio && python compose.py video      # -> build_ep11/wrong_chat.mp4
```

## Facts #2: "How the President is protected" (stickman series)
Stick figures in the series' own city (it loads `shots_wi1.py`). Hook: "The President's car carries bags of
his OWN blood." Then the Beast (doors believed to be eight inches thick, five inches of bulletproof glass, its
own oxygen supply, twelve of them), Marine One flying with identical decoys, and Air Force One with a medical
suite that works as an operating room, a doctor on every flight and flares against heat-seeking missiles.
Facts checked against press reports (Business Insider, Fox Business, CS Monitor, the White House page on
Air Force One); the narration says "believed" where the numbers are estimates.

| File | What it does |
|---|---|
| `story_wi2.json` | Script (12 beats, 26 shots), labels, the hook title, SFX cues |
| `shots_wi2.py` | The President, Secret Service agents and a doctor as stick figures; the Beast (scaled to the figures, a thick opening door, tinted glass, flags) and eleven copies; its inside with a fridge of blood bags, a drip and an oxygen tank; a bullet, a crack, a gas cloud; Marine One and two decoys; Air Force One, its medical suite, flares, a missile |
| `assets/voice/wi2_narration_liam.mp3`, `wi2_narration_words.json` | ElevenLabs take ("Liam") with word times |

```bash
export REEL_STORY=story_wi2.json REEL_BUILD=build_wi2
python make_voice_ext.py build_wi2 && python build_scene.py && python render.py range 1 1438 67 3
python compose.py audio && python compose.py video      # -> build_wi2/how_the_president_is_protected.mp4
```

## Facts #3: "Which helicopter is the President in?" (stickman series)
After #2 packed in too much, one fact played as a game: three identical Marine One helicopters on the White
House lawn, the President gets into number two, in the air they swap places (Marine One often flies with
identical decoys), and at the end he is in number three. In the air the three stack up, one over the other,
so all of them and their numbers fit the tall frame.

| File | What it does |
|---|---|
| `story_wi3.json` | Script (9 beats, 12 shots), the hook title, SFX cues, pauses for the swaps |
| `shots_wi3.py` | The White House (portico, columns, balustrade, flag) and its lawn; Marine One with rounded (subdivided) shapes, five-blade rotor with a blur disc, seal, door and stairs; slot numbers; the President, a Marine and a tourist with binoculars |
| `assets/voice/wi3_narration_liam.mp3`, `wi3_narration_words.json` | ElevenLabs take ("Liam") with word times |

```bash
export REEL_STORY=story_wi3.json REEL_BUILD=build_wi3
python make_voice_ext.py build_wi3 && python build_scene.py && python render.py range 1 910 67 3
python compose.py audio && python compose.py video      # -> build_wi3/which_helicopter.mp4
```

## Facts #4: "Why are plane windows round?" (stickman series)
Built on the structure of a reference reel the user liked: one character, a mystery in the first frame, the
investigation, the answer about an everyday thing, a line for the viewer at the end. The true story: in 1954 two
de Havilland Comets (the first jet airliner) broke up in the air; engineers put a whole Comet in a water tank and
pressurised it again and again until a fatigue crack opened at the corner of a window. Windows have been rounded
since.

| File | What it does |
|---|---|
| `story_wi4.json` | Script (13 beats, 17 shots), hook title, labels, SFX cues |
| `shots_wi4.py` | The Comet (split front/rear so it can break apart; square windows; gear; crack and highlight on one window), an airfield with hangars and a tower, the water tank with a control panel, lever, gauge and bubbles, a newspaper (PIL texture), a blueprint board (square vs round window), a modern cabin with a round window (boolean cut) in the air; the engineer (hard hat, glasses) with "?", "!" and a light bulb |
| `assets/voice/wi4_narration_puck.wav`, `wi4_narration_words.json` | Local Kokoro "am_puck" narration with word times |

```bash
export REEL_STORY=story_wi4.json REEL_BUILD=build_wi4
python make_voice_ext.py build_wi4 && python build_scene.py && python render.py range 1 1259 67 3
python compose.py audio && python compose.py video      # -> build_wi4/why_plane_windows_round.mp4
```

## Episode 12: "No Firefighters" (In this town, grease fire)
In this town there are no firefighters: if something catches fire, you put it out yourself. Frame one is the
payoff: Leo throws water on a burning pan and a fireball hits the ceiling. Ten minutes earlier he was making
fries for his mom's birthday, left the oil on high and went to the couch. A cutaway shows why water makes it
worse (it sinks under the oil, flashes to steam, steam takes up about 1,600 times the space and throws the
burning oil up); then Leo, covered in soot, does it right: heat off, lid on. Mom comes home to a black ceiling.
The last line tells viewers to call the firefighters in real life.

| File | What it does |
|---|---|
| `story_ep12.json` | Script (16 beats, 22 shots), hook title, labels, SFX cues (the scream is `wi1_scream.wav`) |
| `shots_ep12.py` | The closed fire station in the town; kitchen and living room (counter, stove with a knob that turns, pan with oil, sink, fridge, birthday banner, couch, door), pan fire, fireball, smoke, ceiling scorch, water drops, glass, phone, oil bottle, lid; the cutaway pan (oil, water drop, steam, flying oil); Leo with an apron and soot, Mom with a shopping bag |
| `assets/voice/ep12_narration_puck.wav`, `ep12_narration_words.json` | Local Kokoro "am_puck" narration with word times |

```bash
export REEL_STORY=story_ep12.json REEL_BUILD=build_ep12
python make_voice_ext.py build_ep12 && python build_scene.py && python render.py range 1 1489 67 3
python compose.py audio && python compose.py video      # -> build_ep12/no_firefighters.mp4
```

## Episode 13: "She Called Her Teacher MOM" (everyday embarrassing moment)
Picked from what was breaking out in animated Shorts at the time (family and school feelings, a premise in the
title, a twist): frame one is the embarrassing moment itself. New girl Mia raises her hand, "Mom, can I go to
the bathroom?", the class laughs and the nickname follows her down the hall and to lunch. Next class cool kid
Jay raises his hand, "DAD! Can I sharpen my pencil?", then Sam, "Grandma...", then the whole class; the teacher
laughs and nobody remembers what Mia said. Jay winks. Ends on a question for the comments.

| File | What it does |
|---|---|
| `story_ep13.json` | Script (17 beats: narration plus five character calls), hook title, SFX cues |
| `shots_ep13.py` | Classroom (board, nine desks and chairs, teacher's desk, windows, door), hallway with lockers, cafeteria; Mia (blush, red face, shrinking), Jay (cap and shades), Sam, Tom, Mrs. Green and five more kids; laughing, pointing, hands up, head turns |
| `assets/voice/ep13_*` | Local Kokoro narration (`af_heart`) with word times; the kids' lines and two class laughs (pitched Kokoro voices) |

```bash
export REEL_STORY=story_ep13.json REEL_BUILD=build_ep13
python make_voice_ext.py build_ep13 && python build_scene.py && python render.py range 1 1221 67 3
python compose.py audio && python compose.py video      # -> build_ep13/she_called_her_teacher_mom.mp4
```

## Episode 14: "He Forgot His Gym Shoes" (everyday embarrassing moment)
The user's idea: Leo forgot his gym shoes and has to play in socks, and the socks he grabbed this morning are
his little sister's pink unicorn socks. The class laughs. It is dodgeball day; in socks the gym floor is like
ice, so he slips under Brock's throw, slides past every ball and catches the last one. Brock is out, the class
chants "Unicorn!", and the next day everyone comes in socks, even the coach. Ends on a question for comments.

| File | What it does |
|---|---|
| `story_ep14.json` | Script (18 beats: narration plus the coach, Brock, a class laugh and a chant), hook title, labels, SFX cues |
| `shots_ep14.py` | A gym (glossy planks, court lines, hoops, bleachers, ball rack, banner) and Leo's bedroom; socks and sneakers on every kid (`feet()` swaps them), unicorn socks with horns and twinkling sparkles; balls thrown on arcs, slides with a speed trail, laughing, cheering |
| `assets/voice/ep14_*` | Local Kokoro narration (`af_heart`) with word times; coach, Brock, the laugh and the chant |

```bash
export REEL_STORY=story_ep14.json REEL_BUILD=build_ep14
python make_voice_ext.py build_ep14 && python build_scene.py && python render.py range 1 1325 67 3
python compose.py audio && python compose.py video      # -> build_ep14/he_forgot_his_gym_shoes.mp4
```
