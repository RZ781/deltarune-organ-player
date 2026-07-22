import mido, time, pyautogui

# what keys to press for n semitones above tonic
KEYS = {
    0: [],
    2: ["right"],
    4: ["right", "down"],
    5: ["down"],
    7: ["down", "left"],
    9: ["left"],
    11: ["left", "up"],
}
pyautogui.PAUSE = 0
PERCUSSION_CHANNEL = 9

def play_note(pitch, lower_octave, z):
    if lower_octave:
        pyautogui.keyDown("c")
    with pyautogui.hold(KEYS[pitch]):
        pyautogui.keyDown("z" if z else "\n")
        time.sleep(0.04)
        pyautogui.keyUp("z" if z else "\n")
    if lower_octave:
        pyautogui.keyUp("c")

def get_notes(midi):
    current = {}
    notes = []
    t = 0
    for msg in midi:
        t += msg.time
        if msg.type == "note_on" and msg.channel != PERCUSSION_CHANNEL:
            if (msg.note, msg.channel) in current:
                current[msg.note, msg.channel].append(t)
            else:
                current[msg.note, msg.channel] = [t]
        elif msg.type == "note_off" and msg.channel != PERCUSSION_CHANNEL:
            if len(current.get((msg.note, msg.channel), [])) > 0:
                start = current[msg.note, msg.channel].pop(0)
                notes.append((start, t-start, msg.note, msg.channel))
            else:
                print((msg.note, msg.channel), "stopped without being started")
    notes.sort()
    return notes

midi = mido.MidiFile(input("Filename: "))
chosen_channel = int(input("Channel: "))
mode = int(input("0 = lowest, 1 = highest, 2 = all: "))
notes = get_notes(midi)

# detect key
pitch_count = [0] * 12
for start_time, length, pitch, channel in notes:
    pitch_count[pitch % 12] += length
key_scores = []
multiplier = [1.5, -2, 1, -2, 1, 1, -2, 1, -0.8, 1.5, -2, 1]
for i in range(12):
    score = 0
    for a, b in zip(pitch_count, multiplier):
        score += a * b
    key_scores.append(score)
    multiplier.insert(0, multiplier.pop())
key = key_scores.index(max(key_scores))

# play song
current_notes = set()
last_octave = -1
last_lower = True
z = True
print("Switch to Deltarune within 2 seconds")
time.sleep(2)
t = time.perf_counter()
for i, note in enumerate(notes):
    start_time, length, pitch, channel = note
    # decide which unmodified note to play
    if mode < 2:
        if chosen_channel == -1 or channel == chosen_channel:
            current_notes.add(pitch)
        if i != len(notes) - 1 and notes[i + 1][0] == start_time:
            continue
        if len(current_notes) == 0:
            continue
        if mode == 0:
            curr_note = min(current_notes)
        else:
            curr_note = max(current_notes)
        current_notes = set()
    else:
        curr_note = pitch
    # convert to actual note and play
    curr_note -= key
    if (curr_note % 12) not in KEYS:
        curr_note -= 1
    if curr_note // 12 > last_octave:
        lower = False
    elif curr_note // 12 < last_octave:
        lower = True
    else:
        lower = last_lower
    last_lower = lower
    last_octave = curr_note // 12
    wait_time = start_time + t - time.perf_counter()
    if wait_time >= 0.01:
        time.sleep(wait_time)
    elif wait_time <= -0.01:
        print(-wait_time, "seconds behind")
    play_note(curr_note % 12, lower, z)
    z = not z
