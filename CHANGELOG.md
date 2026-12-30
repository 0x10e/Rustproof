# Changelog

Newest first, grouped by date.

## 2026-12-30

- A push or a published release now refreshes the GitHub profile (`.github/workflows/profile-refresh.yml`).

### 1.6

**Added**

- "Suggest one for me" now also asks for age, sex, time per workout and where it hurts (knee, lower back, shoulder). Age and sex set the starting weights, time shortens the workouts, and exercises that strain a painful area are replaced or removed. The program explains each of these choices.

### 1.5

**Added**

- Strength and muscle tracking. The new "Gains" tab in Progress shows how many kilos you gained or lost in the last week or month: in total, for each exercise and for each muscle, with a bar for each of the last six weeks or months. It also shows the sets per muscle and the change in body weight. Older workouts are included.

**Fixed**

- On small screens with large text, a one-word tab name shrinks to fit instead of breaking in the middle.

### 1.4

**Added**

- English. Screens, notifications, exercise names, steps and warnings for all 679 exercises are in Turkish and English. The app follows the phone's language and can be switched in the settings. Saved data does not change, and phones that already use the app stay in Turkish.
- The opening animation now ends on the Today screen: the logo glides onto the "0 / 18 sets" plate, opens into its ring and disappears there.

**Changed**

- The character is plain white and bald.
- The exercise viewer keeps the character the same size while it turns, and no longer tilts below the floor.
- Shadows on equipment are softer.

**Removed**

- The 2D drawing mode and its images.

**Fixed**

- Shoulders, hips and arms no longer bend out of shape between poses. Joints now turn around their own centre instead of being blended in a straight line.
- Movements no longer overshoot their start and end positions.
- Weights and handles stay out of the body, and symmetric exercises stay symmetric.
- Dumbbell heads and plates were drawn crooked when held almost upright. This affected 16 exercises, including every hammer curl, dumbbell skull crushers and the weighted push-up.
- Pads, calf steps, foam rollers and thigh rollers sit against the body instead of inside it.
- Red streaks around the working muscles are gone.

### 1.3.2

**Changed**

- The character has short, straight hair swept to the side instead of curly hair. List pictures and README images are redrawn to match.

### 1.3.1

**Changed**

- One-sided exercises colour only the side that works: the pressing arm, the standing leg, the opposite oblique in side bends and suitcase carries, the top leg in clamshells, the stretched leg in stretches. In lunges the rear thigh is shown as a helper.
- Incline presses and flies show the whole chest as the working muscle. Only a thin upper strip was red before, and it was hidden behind the shoulder.
- About 90 exercises open from a new angle, so the working muscle can be seen. Before, kettlebell deadlifts opened from the front and lateral raises from behind.

**Fixed**

- The first exercise opened after starting the app could show an empty space for a moment before the character appeared.
- The camera angle written for internal rotation exercises was never used.

**Added**

- `tools/karakter/gorunur.py` lists exercises whose working muscle is hard to see from their own camera angle.

## 2026-12-29

### 1.3

**Added**

- 35 new exercises, mostly machines: pendulum, V and reverse hack squat, vertical and seated leg press, kneeling leg curl, glute kickback, multi-hip, donkey calf, tibialis, seated back extension, high, low and wide machine rows, plate loaded chest press, arm bike, vertical climber and more. The library now has 679.
- Machines are drawn in full, with frame, pads, weight stack, cables and loaded sleds. Handles follow the arc of a real pivot and the weight moves with them.
- The character and any exercise can be opened and played in Blender (`tools/karakter/model.py`).

**Changed**

- New character: natural proportions, a detailed face, short curly hair, eyes, brows and skin tones.
- Muscle areas now come from real anatomical muscles (BodyParts3D) instead of hand-drawn regions, so the red area matches the muscle that works.
- Joints stay inside human limits: elbows no longer fold flat, and the heel lifts before the ankle bends too far.

**Fixed**

- Grip direction: chin-ups, underhand pulldown and row, reverse grip bench press, flies, Arnold press, Zottman curl, overhead holds and kettlebell lifts could show the palm facing the wrong way. The bug was also in 1.2.
- Kettlebell clean and snatch, sumo deadlift high pull, dumbbell pronation and supination, L-sit, dragon flag, drag curl, standing quad stretch and neck side stretch now follow the real technique.
- Weight stacks and plates are connected to every machine that moves them, and rise when the handle is pulled. Neck machines keep the pad on the head through the whole movement.
- The one-arm dumbbell extension is no longer drawn with two hands, and oblique, bicycle and standing cross crunches turn the head and elbow towards the opposite knee.
- Bands are closed loops around both legs or tied to a post instead of ending in the air.
- Hands grip bars, handles and balls instead of passing through them. Feet, knees and heels rest on the floor, bench or platform.
- Arms no longer flip or twist suddenly in the middle of sit-ups, dumbbell sumo squats and several stretches.
- Walking and carrying exercises land on the heel and push off from the ball of the foot.
- Hack squats, leg presses, inverted row, hip thrust, Turkish get-up, archer push-up, couch stretch, legs up the wall, tricep kickback, squat thrust and many others were redrawn.
- The hair is no longer cut off or faded at the edge of the pictures.

## 2026-12-28

### 1.2

**Fixed**

- A workout that runs past midnight is no longer cut in half.
- Sets done in a make-up workout, before a break or before switching programs are kept.
- Moving the phone's clock back and forth no longer marks days as missed twice.
- A full break week no longer ends the perfect-week streak.
- On assisted pull-ups and dips, less assistance now counts as the better result.
- A reminder missed while the phone was off now fires later the same day.
- Around 20 exercises were redrawn, including front squat, hyperextension, band row, chest-supported row, arm circles and power clean.

**Changed**

- The program builder picks a dumbbell or machine move when even the empty bar would be too heavy.
- Beginners without equipment no longer get pike push-ups or pull-ups.
- Barbell rows are kept away from days that load the lower back, and the strength program spaces its days better.
- Main lifts come first in each workout, and extra back and shoulder sets were trimmed.
- Written programs are read more reliably: weights after a comma or `@`, times in minutes, supersets and misspelled exercise names.

### 1.1

First public release.

- Workout tracker for Android and the web with 644 animated exercises, shown as a 3D character or a 2D drawing that can be rotated.
- Program builder, reminders and progress tracking.
- Slow motion, scrubbing and preset camera angles for every exercise.
- Update check against GitHub releases, which can be turned off in Settings.
