import mido, time, pyautogui

def play_note(letter, lower):
    if lower:
        pyautogui.keyDown("c")
    with pyautogui.hold(keys[letter]):
        pyautogui.keyDown("z")
        time.sleep(0.05)
        pyautogui.keyUp("z")
        time.sleep(0.04)
    if lower:
        pyautogui.keyUp("c")

# these arent labeled right but it simplifies deciding which octave to use
keys = {
    "c": [],
    "d": ["right"],
    "e": ["right", "down"],
    "f": ["down"],
    "g": ["down", "left"],
    "a": ["left"],
    "b": ["left", "up"],
}
notes = "cCdDefFgGaAb"
pyautogui.PAUSE = 0
PERCUSSION_CHANNEL = 9

midi = mido.MidiFile(input("Filename: "))
channel = int(input("Channel: "))
mode = int(input("0 = lowest, 1 = highest, 2 = all: "))
key = int(input("Key (0=C): "))

# play song
current = set()
msg = None
last_octave = -1
last_lower = True
print("Switch to Deltarune within 2 seconds")
time.sleep(2)
for next_msg in midi.play():
    if msg is None:
        msg = next_msg
        continue
    # decide which unmodified note to play
    if mode < 2:
        if msg.type == "note_on" and msg.channel != PERCUSSION_CHANNEL and (channel == -1 or msg.channel == channel):
            current.add(msg.note)
        if next_msg.time == 0 or not current:
            msg = next_msg
            continue
        if mode == 0:
            curr_note = min(current)
        else:
            curr_note = max(current)
    else:
        if msg.type != "note_on" or msg.channel == PERCUSSION_CHANNEL:
            msg = next_msg
            continue
        curr_note = msg.note
    # convert to actual note and play
    curr_note -= key
    letter = notes[curr_note % 12].lower()
    if curr_note // 12 > last_octave:
        lower = False
    elif curr_note // 12 < last_octave:
        lower = True
    else:
        lower = last_lower
    last_lower = lower
    last_octave = curr_note // 12
    play_note(letter, lower)
    msg = next_msg
    current = set()
