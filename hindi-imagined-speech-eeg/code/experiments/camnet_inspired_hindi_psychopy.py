"""
CAM-Net-inspired Hindi imagined-speech experiment
=================================================

This is a clean, independent PsychoPy implementation inspired by the
published paradigm described in:

Liu et al. (2025), "Study on speech imagery electroencephalography
decoding of Chinese words based on the CAM-Net model."

This is NOT the original authors' source code.

Protocol implemented here (confirm with your supervisor):
- 3 Hindi word classes
- 4 blocks
- 15 trials per block
- 5 trials per word in each block, randomized within each block
- 60 trials per participant
- Each trial:
      Relax       3.0 seconds
      Word cue    2.5 seconds
      Then 5 cycles of:
          Preparation fixation (+) 2.0 seconds
          Imagined speech          2.5 seconds

Each trial therefore contains 5 separate imagery segments.

IMPORTANT:
- This adaptation uses a visual-only Hindi word cue. The paper's cue
  procedure is not reproduced in every detail.
- The dot shown during imagery is a design choice for this adaptation.
- Confirm words, timings, cue format, blocks, repetitions and breaks
  with Dr. Nidhi Goyal before collecting research data.
- OpenBCI GUI must separately publish the EEG stream through LSL.
- This script publishes a separate LSL marker stream.
- Use LabRecorder to record BOTH streams into the same XDF recording.

Install packages in the SAME Python environment used by PsychoPy:
    python -m pip install psychopy pylsl

Run:
    python camnet_inspired_hindi_psychopy.py

SPACE = start
ESC   = abort
"""

import csv
import os
import random
from datetime import datetime

from psychopy import core, event, gui, visual
from pylsl import StreamInfo, StreamOutlet, local_clock


# ============================================================
# 1. EXPERIMENT SETTINGS
# ============================================================

WORDS = [
    ("H001", "हाँ"),
    ("H002", "नहीं"),
    ("H003", "मदद"),
]

BLOCKS = 4
TRIALS_PER_WORD_PER_BLOCK = 5
TRIALS_PER_BLOCK = len(WORDS) * TRIALS_PER_WORD_PER_BLOCK
TOTAL_TRIALS = BLOCKS * TRIALS_PER_BLOCK

T_RELAX = 3.0
T_CUE = 2.5
T_PREPARATION = 2.0
T_IMAGERY = 2.5
IMAGERY_REPETITIONS_PER_TRIAL = 5

FONT = "Nirmala UI"  # If Hindi does not render, test "Mangal".
FULLSCREEN = False
WINDOW_SIZE = (1000, 700)

# Marker codes:
# 1 = session start; 2 = session end; 3 = session abort
# 10 = relax onset; 20 = word cue onset; 30 = preparation onset
# 101/102/103 = imagery onset for H001/H002/H003
# 201/202/203 = imagery offset for H001/H002/H003


# ============================================================
# 2. PARTICIPANT DIALOG
# ============================================================

participant = {
    "participant_id": "P001",
    "session": "S01",
}

dialog = gui.DlgFromDict(
    participant,
    title="Hindi Imagined-Speech Experiment",
)

if not dialog.OK:
    core.quit()


# ============================================================
# 3. OUTPUT FILES AND CLOCK
# ============================================================

clock = core.Clock()
run_stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

os.makedirs("metadata", exist_ok=True)

file_base = os.path.join(
    "metadata",
    f"{participant['participant_id']}_{participant['session']}_{run_stamp}",
)

trial_csv_path = file_base + "_trials.csv"
event_csv_path = file_base + "_events.csv"

TRIAL_HEADERS = [
    "participant_id",
    "session",
    "block",
    "trial_in_block",
    "global_trial",
    "word_id",
    "word",
    "imagery_segments",
    "relax_onset_psychopy_s",
    "cue_onset_psychopy_s",
    "first_imagery_onset_psychopy_s",
    "last_imagery_end_approx_psychopy_s",
    "trial_end_psychopy_s",
    "trial_start_wallclock",
    "qc_status",
    "eeg_device",
    "eeg_sampling_rate_hz",
    "notes",
]

EVENT_HEADERS = [
    "participant_id",
    "session",
    "block",
    "trial_in_block",
    "global_trial",
    "word_id",
    "imagery_repetition",
    "marker_code",
    "event_label",
    "psychopy_time_s",
    "lsl_timestamp",
    "wallclock",
]


# ============================================================
# 4. CREATE LSL MARKER OUTLET
# ============================================================

MARKER_CODES = {
    "session_start": 1,
    "session_end": 2,
    "session_abort": 3,
    "relax_onset": 10,
    "cue_onset": 20,
    "preparation_onset": 30,
}

marker_stream_name = "HindiImaginedSpeechMarkers"

source_id = (
    f"HindiSpeech_{participant['participant_id']}_"
    f"{participant['session']}_{run_stamp}"
)

stream_info = StreamInfo(
    name=marker_stream_name,
    type="Markers",
    channel_count=1,
    nominal_srate=0,
    channel_format="int32",
    source_id=source_id,
)

stream_desc = stream_info.desc()
stream_desc.append_child_value("project", "Hindi Imagined Speech")
stream_desc.append_child_value(
    "participant_id", participant["participant_id"]
)
stream_desc.append_child_value("session", participant["session"])

channels = stream_desc.append_child("channels")
channel = channels.append_child("channel")
channel.append_child_value("label", "event_code")
channel.append_child_value("unit", "integer")

marker_outlet = StreamOutlet(stream_info)

print("\nLSL marker stream created:", marker_stream_name)


# ============================================================
# 5. CREATE PSYCHOPY WINDOW AND STIMULI
# ============================================================

win = visual.Window(
    size=WINDOW_SIZE,
    fullscr=FULLSCREEN,
    color="black",
    units="height",
)

general_stim = visual.TextStim(
    win,
    text="",
    font=FONT,
    color="white",
    height=0.055,
    wrapWidth=1.5,
    alignText="center",
)

word_stim = visual.TextStim(
    win,
    text="",
    font=FONT,
    color="white",
    height=0.16,
    wrapWidth=1.5,
    alignText="center",
    pos=(0, 0.12),
)

counter_stim = visual.TextStim(
    win,
    text="",
    font=FONT,
    color="white",
    height=0.04,
    wrapWidth=1.5,
    alignText="center",
    pos=(0, -0.25),
)


# ============================================================
# 6. CSV AND MARKER HELPERS
# ============================================================

trial_writer = None
event_writer = None
trial_handle = None
event_handle = None


def make_event(
    code,
    label,
    block=0,
    trial=0,
    global_trial=0,
    word_id="",
    imagery_rep=0,
):
    """Create one event record with its trial metadata."""
    return {
        "code": int(code),
        "label": label,
        "block": block,
        "trial": trial,
        "global_trial": global_trial,
        "word_id": word_id,
        "imagery_rep": imagery_rep,
    }


def write_captured_events(captured):
    """Write events captured on a screen flip to the event CSV."""
    for record, psychopy_time, lsl_time in captured:
        event_writer.writerow([
            participant["participant_id"],
            participant["session"],
            record["block"],
            record["trial"],
            record["global_trial"],
            record["word_id"],
            record["imagery_rep"],
            record["code"],
            record["label"],
            f"{psychopy_time:.6f}",
            f"{lsl_time:.9f}",
            datetime.now().isoformat(timespec="milliseconds"),
        ])

    if captured:
        event_handle.flush()


def present_screen(
    duration,
    message=None,
    message_height=0.055,
    word=None,
    counter="",
    markers=None,
):
    """
    Draw and present one screen for a fixed duration.

    LSL markers supplied in 'markers' are sent on the screen flip.
    Returns:
        screen_onset_psychopy_time, captured_marker_events
    """
    markers = markers or []

    if word is not None:
        word_stim.text = word
        counter_stim.text = counter
        word_stim.draw()
        counter_stim.draw()
    else:
        general_stim.text = message or ""
        general_stim.height = message_height
        general_stim.draw()

    captured = []

    def marker_callback():
        lsl_time = local_clock()
        psychopy_time = clock.getTime()

        for record in markers:
            marker_outlet.push_sample(
                [record["code"]],
                timestamp=lsl_time,
            )
            captured.append((record, psychopy_time, lsl_time))

    win.callOnFlip(marker_callback)
    win.flip()

    write_captured_events(captured)

    screen_onset = (
        captured[0][1] if captured else clock.getTime()
    )

    while clock.getTime() - screen_onset < duration:
        if "escape" in event.getKeys(keyList=["escape"]):
            raise KeyboardInterrupt
        core.wait(0.001)

    return screen_onset, captured


# ============================================================
# 7. INSTRUCTIONS SCREEN
# ============================================================

def show_instructions():
    instructions = (
        "HINDI IMAGINED-SPEECH EXPERIMENT\n\n"
        "There are 3 Hindi words, 4 blocks and 60 trials in total.\n"
        "Each block contains 5 trials of each word in randomized order.\n\n"
        "Each trial:\n"
        "1. RELAX: remain relaxed.\n"
        "2. CUE: read and remember the Hindi word.\n"
        "3. PREPARATION: look at the + and prepare.\n"
        "4. IMAGERY: silently imagine saying the cued Hindi word.\n"
        "Preparation and imagery repeat 5 times in each trial.\n\n"
        "Do not speak or move your lips, tongue or jaw.\n"
        "Remain as still as possible.\n\n"
        "Press SPACE to start. Press ESC to abort."
    )

    general_stim.text = instructions
    general_stim.height = 0.043
    general_stim.draw()
    win.flip()

    keys = event.waitKeys(keyList=["space", "escape"])

    if "escape" in keys:
        raise KeyboardInterrupt


# ============================================================
# 8. BUILD RANDOMIZED BLOCKS
# ============================================================

def build_blocks():
    """
    Each block has five trials of each word.
    Word order is independently randomized in every block.
    """
    all_blocks = []

    for _ in range(BLOCKS):
        block_trials = []

        for word_id, word in WORDS:
            for _ in range(TRIALS_PER_WORD_PER_BLOCK):
                block_trials.append((word_id, word))

        random.shuffle(block_trials)
        all_blocks.append(block_trials)

    return all_blocks


# ============================================================
# 9. MAIN EXPERIMENT
# ============================================================

def main():
    global trial_writer, event_writer, trial_handle, event_handle

    with open(
        trial_csv_path,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as tf, open(
        event_csv_path,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as ef:

        trial_handle = tf
        event_handle = ef
        trial_writer = csv.writer(tf)
        event_writer = csv.writer(ef)

        trial_writer.writerow(TRIAL_HEADERS)
        event_writer.writerow(EVENT_HEADERS)
        tf.flush()
        ef.flush()

        # Session-start marker.
        present_screen(
            duration=0.1,
            message="",
            markers=[
                make_event(
                    MARKER_CODES["session_start"],
                    "session_start",
                )
            ],
        )

        show_instructions()

        blocks = build_blocks()
        global_trial_number = 0

        # The previous imagery-offset marker is emitted on the next screen
        # flip. This keeps the offset marker close to the visual transition.
        pending_offset_event = None

        for block_number, block_trials in enumerate(blocks, start=1):
            print(f"\nSTARTING BLOCK {block_number}/{BLOCKS}")

            for trial_number, (word_id, word) in enumerate(
                block_trials,
                start=1,
            ):
                global_trial_number += 1
                word_number = int(word_id[1:])
                imagery_on_code = 100 + word_number
                imagery_off_code = 200 + word_number

                trial_start_wallclock = datetime.now().isoformat(
                    timespec="milliseconds"
                )

                progress = (
                    f"Block {block_number}/{BLOCKS} | "
                    f"Trial {trial_number}/{TRIALS_PER_BLOCK}\n"
                    f"Overall trial "
                    f"{global_trial_number}/{TOTAL_TRIALS}"
                )

                print(
                    f"Block {block_number}, Trial {trial_number}: "
                    f"{word_id} {word}"
                )

                # ----------------------------------------------------
                # STAGE 1: RELAX (3 seconds)
                # ----------------------------------------------------

                relax_markers = []

                if pending_offset_event is not None:
                    relax_markers.append(pending_offset_event)
                    pending_offset_event = None

                relax_markers.append(
                    make_event(
                        MARKER_CODES["relax_onset"],
                        "relax_onset",
                        block_number,
                        trial_number,
                        global_trial_number,
                        word_id,
                        0,
                    )
                )

                relax_onset, _ = present_screen(
                    duration=T_RELAX,
                    message=f"RELAX\n\n{progress}",
                    markers=relax_markers,
                )

                # ----------------------------------------------------
                # STAGE 2: WORD CUE (2.5 seconds)
                # ----------------------------------------------------

                cue_onset, _ = present_screen(
                    duration=T_CUE,
                    word=word,
                    counter=(
                        f"Read and remember this Hindi word\n{progress}"
                    ),
                    markers=[
                        make_event(
                            MARKER_CODES["cue_onset"],
                            "word_cue_onset",
                            block_number,
                            trial_number,
                            global_trial_number,
                            word_id,
                            0,
                        )
                    ],
                )

                first_imagery_onset = None
                last_imagery_end_approx = None

                # ----------------------------------------------------
                # STAGE 3: FIVE PREPARATION + IMAGERY CYCLES
                # ----------------------------------------------------

                for imagery_rep in range(
                    1,
                    IMAGERY_REPETITIONS_PER_TRIAL + 1,
                ):
                    prep_markers = []

                    # The preceding imagery segment ends at this screen flip.
                    if pending_offset_event is not None:
                        prep_markers.append(pending_offset_event)
                        pending_offset_event = None

                    prep_markers.append(
                        make_event(
                            MARKER_CODES["preparation_onset"],
                            "preparation_fixation_onset",
                            block_number,
                            trial_number,
                            global_trial_number,
                            word_id,
                            imagery_rep,
                        )
                    )

                    # PREPARATION: fixation cross for 2 seconds.
                    present_screen(
                        duration=T_PREPARATION,
                        message=(
                            f"+\n\nPrepare to imagine the word\n"
                            f"Imagery repetition "
                            f"{imagery_rep}/"
                            f"{IMAGERY_REPETITIONS_PER_TRIAL}\n"
                            f"{progress}"
                        ),
                        markers=prep_markers,
                    )

                    # IMAGERY: word is hidden; neutral dot is displayed.
                    imagery_onset, _ = present_screen(
                        duration=T_IMAGERY,
                        message=(
                            "●\n\n"
                            "Imagine saying the cued Hindi word silently\n"
                            f"Imagery repetition "
                            f"{imagery_rep}/"
                            f"{IMAGERY_REPETITIONS_PER_TRIAL}\n"
                            f"{progress}"
                        ),
                        message_height=0.048,
                        markers=[
                            make_event(
                                imagery_on_code,
                                f"imagery_onset_{word_id}",
                                block_number,
                                trial_number,
                                global_trial_number,
                                word_id,
                                imagery_rep,
                            )
                        ],
                    )

                    if first_imagery_onset is None:
                        first_imagery_onset = imagery_onset

                    # The offset marker is sent on the next screen flip.
                    pending_offset_event = make_event(
                        imagery_off_code,
                        f"imagery_offset_{word_id}",
                        block_number,
                        trial_number,
                        global_trial_number,
                        word_id,
                        imagery_rep,
                    )

                    # Approximate end time for the trial summary. The actual
                    # offset marker timestamp is recorded in the event CSV.
                    last_imagery_end_approx = clock.getTime()

                # ----------------------------------------------------
                # SAVE COMPLETED TRIAL
                # ----------------------------------------------------

                trial_end = clock.getTime()

                trial_writer.writerow([
                    participant["participant_id"],
                    participant["session"],
                    block_number,
                    trial_number,
                    global_trial_number,
                    word_id,
                    word,
                    IMAGERY_REPETITIONS_PER_TRIAL,
                    f"{relax_onset:.6f}",
                    f"{cue_onset:.6f}",
                    f"{first_imagery_onset:.6f}",
                    f"{last_imagery_end_approx:.6f}",
                    f"{trial_end:.6f}",
                    trial_start_wallclock,
                    "pending",
                    "OpenBCI GUI via LSL (verify)",
                    "verify_from_EEG_stream",
                    "CAM-Net-inspired adaptation; supervisor approval required",
                ])

                tf.flush()

        # ------------------------------------------------------------
        # SESSION END: record final imagery offset and session-end marker
        # ------------------------------------------------------------

        final_markers = []

        if pending_offset_event is not None:
            final_markers.append(pending_offset_event)

        final_markers.append(
            make_event(
                MARKER_CODES["session_end"],
                "session_end",
            )
        )

        present_screen(
            duration=3.0,
            message="धन्यवाद!\n\nExperiment completed.",
            markers=final_markers,
        )

        print("\nEXPERIMENT COMPLETED.")
        print("Total trials:", global_trial_number)
        print("Trial CSV:", trial_csv_path)
        print("Event CSV:", event_csv_path)


# ============================================================
# 10. RUN AND CLEAN UP
# ============================================================

try:
    main()

except KeyboardInterrupt:
    print("\nEXPERIMENT ABORTED BY USER.")

    try:
        marker_outlet.push_sample(
            [MARKER_CODES["session_abort"]],
            timestamp=local_clock(),
        )
    except Exception as marker_error:
        print("Could not send abort marker:", marker_error)

except Exception as error:
    print("\nEXPERIMENT ERROR:")
    print(repr(error))
    raise

finally:
    try:
        win.close()
    except Exception:
        pass

    print("\nOUTPUT FILES:")
    print("Trials:", trial_csv_path)
    print("Events:", event_csv_path)
    print("LSL marker stream:", marker_stream_name)

    core.quit()
