import cv2, mediapipe as mp, numpy as np
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import screen_brightness_control as sbc

Hands = mp.solutions.hands
hands = Hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)
draw = mp.solutions.drawing_utils
TH, IX = Hands.HandLandmark.THUMB_TIP, Hands.HandLandmark.INDEX_FINGER_TIP

PINK = (180, 105, 255)  # BGR pink
BLUE = (255, 0, 0)      # BGR blue

try:
    dev = AudioUtilities.GetDefaultOutputDevice() if hasattr(AudioUtilities, "GetDefaultOutputDevice") else AudioUtilities.GetSpeakers()
    volctl = dev.EndpointVolume.QueryInterface(IAudioEndpointVolume)
    minv, maxv = volctl.GetVolumeRange()[:2]
except Exception as e:
    print(f"Pycaw error: {e}"); exit()

cap = cv2.VideoCapture(0)
if not cap.isOpened(): print("Error: Webcam not accessible."); exit()

WIN = "Hand Gesture Control"
cv2.namedWindow(WIN, cv2.WINDOW_NORMAL)
FAR = 150  # (given) widest finger distance in pixels (class used 300, too wide for most webcams)

while True:
    ok, img = cap.read()
    if not ok: break
    img = cv2.flip(img, 1)
    h, w = img.shape[:2]

    # TODO 3a: Help text at (10, 30), size 0.6, white (255,255,255), thickness 2
    cv2.putText(
        img,
        "Right hand: Volume   Left hand: Brightness   q: quit",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2,
    )

    res = hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    if res.multi_hand_landmarks and res.multi_handedness:
        for i, hand in enumerate(res.multi_hand_landmarks):
            label = res.multi_handedness[i].classification[0].label
            draw.draw_landmarks(img, hand, Hands.HAND_CONNECTIONS)
            lm = hand.landmark
            tp = (int(lm[TH].x * w), int(lm[TH].y * h))
            ip = (int(lm[IX].x * w), int(lm[IX].y * h))

            # Thumb tip and index finger tip in pink, line between them in blue
            cv2.circle(img, tp, 10, PINK, cv2.FILLED)
            cv2.circle(img, ip, 10, PINK, cv2.FILLED)
            cv2.line(img, tp, ip, BLUE, 3)

            # TODO 1a: Distance between thumb tip (tp) and index tip (ip) using np.hypot
            dist = np.hypot(ip[0] - tp[0], ip[1] - tp[1])

            if label == "Left":  # real RIGHT hand -> volume (frame is flipped)
                # TODO 1b: Map dist from [30, FAR] to [minv, maxv]
                v = np.interp(dist, [30, FAR], [minv, maxv])
                try:
                    # TODO 1c: Set master volume to v
                    volctl.SetMasterVolumeLevel(v, None)
                except Exception as e:
                    print(f"Volume error: {e}")

                # TODO 1d: bar maps [30, FAR] -> [400, 150], pct maps [30, FAR] -> [0, 100]
                bar = int(np.interp(dist, [30, FAR], [400, 150]))
                pct = int(np.interp(dist, [30, FAR], [0, 100]))

                cv2.rectangle(img, (50, 150), (85, 400), (255, 0, 0), 2)
                cv2.rectangle(img, (50, bar), (85, 400), (255, 0, 0), cv2.FILLED)
                cv2.putText(img, f"{pct}%", (40, 450), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 3)

                # TODO 3b: Show "Distance: " and int(dist) at (40, 125), size 0.7, blue (255,0,0), thickness 2
                cv2.putText(img, f"Distance: {int(dist)}", (40, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

                # TODO 4: level based on pct (< 33 -> "Low", < 66 -> "Medium", else "High") at (40, 85)
                if pct < 33:
                    level = "Low"
                elif pct < 66:
                    level = "Medium"
                else:
                    level = "High"
                cv2.putText(img, level, (40, 85), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 3)

            elif label == "Right":  # real LEFT hand -> brightness
                # TODO 2a: Map dist from [30, FAR] to [0, 100], wrapped in int()
                b = int(np.interp(dist, [30, FAR], [0, 100]))
                try:
                    # TODO 2b: Set screen brightness to b
                    sbc.set_brightness(b)
                except Exception as e:
                    print(f"Brightness error: {e}")

                # TODO 2c: bar like volume bar
                bar = int(np.interp(dist, [30, FAR], [400, 150]))
                x1, x2 = w - 85, w - 50

                cv2.rectangle(img, (x1, 150), (x2, 400), (0, 255, 0), 2)
                cv2.rectangle(img, (x1, bar), (x2, 400), (0, 255, 0), cv2.FILLED)
                cv2.putText(img, f"{b}%", (w - 110, 450), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

                # TODO 3c: Show "Distance: " and int(dist) at (w-170, 125), size 0.7, green (0,255,0), thickness 2
                cv2.putText(img, f"Distance: {int(dist)}", (w - 170, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    cv2.imshow(WIN, img)
    k = cv2.waitKey(1) & 0xFF
    if k in (27, ord("q")):
        break
    try:
        if cv2.getWindowProperty(WIN, cv2.WND_PROP_VISIBLE) < 1:
            break
    except cv2.error:
        break

cap.release()
cv2.destroyAllWindows()
