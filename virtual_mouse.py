#!/usr/bin/env python
# coding: utf-8

# In[1]:


# pip install opencv-python mediapipe
# pip install mediapipe==0.10.8


# In[3]:


import cv2
import mediapipe as mp
import util
import pyautogui
pyautogui.FAILSAFE = False
import time
# In[4]:


mpHands = mp.solutions.hands
hands = mpHands.Hands(
    static_image_mode=False,
    model_complexity=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
    max_num_hands=1
)


# In[5]:


def find_finger_tip(processed):
    if processed.multi_hand_landmarks:
        hand_landmarks = processed.multi_hand_landmarks[0]
        return hand_landmarks.landmark[mpHands.HandLandmark.INDEX_FINGER_TIP]
    return None

# In[6]:
def move_mouse(index_finger_tip):
    if index_finger_tip is not None:
        # INCREASED margin to 25%! This makes it incredibly easy to reach the bottom taskbar
        margin_x = 0.25
        margin_y = 0.25
        val_x = index_finger_tip.x
        val_y = index_finger_tip.y
        
        # Clamp bounds to stay perfectly within mapped screen limits
        val_x = max(margin_x, min(1.0 - margin_x, val_x))
        val_y = max(margin_y, min(1.0 - margin_y, val_y))
        
        # Map physical finger box onto complete 100% full screen dimensions
        mapped_x = (val_x - margin_x) / (1.0 - 2 * margin_x)
        mapped_y = (val_y - margin_y) / (1.0 - 2 * margin_y)
        
        x = int(mapped_x * pyautogui.size().width)
        y = int(mapped_y * pyautogui.size().height)
        pyautogui.moveTo(x, y)

left_click_pressed = False
right_click_pressed = False
double_click_pressed = False
screenshot_pressed = False

def detect_gestures(frame, landmark_list, processed):
    global left_click_pressed, right_click_pressed, double_click_pressed, screenshot_pressed
    if len(landmark_list) >= 21:
        index_finger_tip = find_finger_tip(processed)
        
        # Calculate palm size for relative distance scaling
        palm_size = util.get_distance((landmark_list[0], landmark_list[9]))

        # Calculate distances between thumb tip and all other finger tips (Pinch distances)
        thumb_index_dist = util.get_distance((landmark_list[4], landmark_list[8]))
        thumb_middle_dist = util.get_distance((landmark_list[4], landmark_list[12]))
        thumb_ring_dist = util.get_distance((landmark_list[4], landmark_list[16]))
        
        # Are fingers FREE (to pinch) or FOLDED (fist)?
        # A pinched finger's tip is still > 90% palm distance away from wrist!
        # A deeply folded fist tip is completely touching the palm (< 80%).
        is_index_free = util.get_distance((landmark_list[8], landmark_list[0])) > (palm_size * 0.9)
        is_middle_free = util.get_distance((landmark_list[12], landmark_list[0])) > (palm_size * 0.9)
        is_ring_free = util.get_distance((landmark_list[16], landmark_list[0])) > (palm_size * 0.9)
        
        # A very strict, tight, totally closed fist Check
        is_index_folded = util.get_distance((landmark_list[8], landmark_list[0])) < (palm_size * 0.8)
        is_middle_folded = util.get_distance((landmark_list[12], landmark_list[0])) < (palm_size * 0.8)
        is_ring_folded = util.get_distance((landmark_list[16], landmark_list[0])) < (palm_size * 0.8)
        is_pinky_folded = util.get_distance((landmark_list[20], landmark_list[0])) < (palm_size * 0.8)

        # Are we pointing to move? (Thumb tucked in near the index finger base) 
        thumb_tucked = util.get_distance((landmark_list[4], landmark_list[5])) < (palm_size * 0.5)

        def show_text(text):
            cv2.putText(frame, text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3, cv2.LINE_AA)

        pinch_thresh = palm_size * 0.35
        
        # To Left click, you pinch, AND the finger MUST be "free" (not folded in a fist)
        is_left_clicking = (thumb_index_dist < pinch_thresh) and is_index_free
        is_right_clicking = (thumb_middle_dist < pinch_thresh) and is_middle_free
        is_double_clicking = (thumb_ring_dist < pinch_thresh) and is_ring_free
        
        # Screenshot requires a COMPLETELY closed tight fist
        is_screenshot = is_index_folded and is_middle_folded and is_ring_folded and is_pinky_folded

        # 1. Screenshot: Fist Gesture
        if is_screenshot:
            show_text("Screenshot Taken!")
            if not screenshot_pressed:
                pyautogui.screenshot(f'screenshot_{int(time.time())}.png')
                screenshot_pressed = True
        else:
            screenshot_pressed = False
            
        # 2. Double click: Pinch Thumb and Ring finger
        if is_double_clicking:
            show_text("Double Click")
            if not double_click_pressed:
                pyautogui.doubleClick()
                double_click_pressed = True
        else:
            double_click_pressed = False
            
        # 3. Left click: Pinch Thumb and Index finger
        if is_left_clicking:
            show_text("Left Click")
            if not left_click_pressed:
                pyautogui.click()
                left_click_pressed = True
        else:
            left_click_pressed = False

        # 4. Right click: Pinch Thumb and Middle finger
        if is_right_clicking:
            show_text("Right Click")
            if not right_click_pressed:
                pyautogui.rightClick()
                right_click_pressed = True
        else:
            right_click_pressed = False

        # 5. Move mouse: Thumb tucked, NO holding a click shape
        if thumb_tucked and not (is_left_clicking or is_right_clicking or is_double_clicking or is_screenshot):
            show_text("Moving Mouse")
            move_mouse(index_finger_tip)
# In[7]:


def main():
    draw = mp.solutions.drawing_utils
    cap = cv2.VideoCapture(0)
    
    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)
            frameRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            processed = hands.process(frameRGB)

            landmark_list = []
            if processed.multi_hand_landmarks:
                hand_landmarks = processed.multi_hand_landmarks[0]  # Assuming only one hand is detected
                draw.draw_landmarks(frame, hand_landmarks, mpHands.HAND_CONNECTIONS)
                for lm in hand_landmarks.landmark:
                    landmark_list.append((lm.x, lm.y))

            detect_gestures(frame,landmark_list,processed)

            cv2.imshow('Virtual Mouse', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        cv2.waitKey(1)


if __name__ == "__main__":
    main()
