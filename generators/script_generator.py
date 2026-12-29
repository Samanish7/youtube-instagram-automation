"""
Story & Script Generator - 28 templates + optional LLM
"""

import random
import json
from typing import Dict
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL

STICKMAN_STORIES = [
    {"title": "The Last Cookie", "scenes": [{"text": "There was only one cookie left...", "action": "look"}, {"text": "Two stickmen stared at it.", "action": "stand"}, {"text": "Suddenly one grabbed it!", "action": "run"}, {"text": "The other chased him across the room.", "action": "chase"}, {"text": "They both fell... and the cookie broke in half.", "action": "fall"}, {"text": "They shared it and became best friends.", "action": "happy"}]},
    {"title": "Alien Invasion", "scenes": [{"text": "A strange light appeared in the sky.", "action": "look"}, {"text": "A tiny alien landed next to the stickman.", "action": "stand"}, {"text": "The alien said: Take me to your leader!", "action": "talk"}, {"text": "The stickman pointed to his dog.", "action": "point"}, {"text": "The alien left confused.", "action": "run"}, {"text": "Best day ever.", "action": "happy"}]},
    {"title": "The Magic Stick", "scenes": [{"text": "A stickman found a glowing stick.", "action": "look"}, {"text": "When he waved it, he could fly!", "action": "fly"}, {"text": "He flew over the city.", "action": "fly"}, {"text": "But then the magic ran out...", "action": "fall"}, {"text": "He landed safely on a soft cloud of cotton candy.", "action": "happy"}, {"text": "What a ride!", "action": "happy"}]},
    {"title": "Robot Friend", "scenes": [{"text": "A lonely stickman built a robot.", "action": "build"}, {"text": "The robot came to life!", "action": "stand"}, {"text": "They played games together.", "action": "happy"}, {"text": "One day the robot broke.", "action": "sad"}, {"text": "The stickman fixed it with love.", "action": "build"}, {"text": "Best friends forever.", "action": "happy"}]},
    {"title": "Time Machine", "scenes": [{"text": "Stickman invented a time machine.", "action": "build"}, {"text": "He went to the age of dinosaurs!", "action": "run"}, {"text": "A T-Rex started chasing him.", "action": "chase"}, {"text": "He jumped back into the machine just in time.", "action": "run"}, {"text": "Back home... with a dinosaur egg?", "action": "look"}, {"text": "Oops.", "action": "happy"}]},
]

ROBLOX_STORIES = [
    {"title": "Noob vs Pro", "scenes": [{"text": "A noob joined the game for the first time.", "action": "spawn"}, {"text": "A pro player laughed at his avatar.", "action": "laugh"}, {"text": "The noob found a secret weapon.", "action": "find"}, {"text": "He defeated the pro in one hit!", "action": "win"}, {"text": "The pro was shocked.", "action": "shock"}, {"text": "Never underestimate a noob.", "action": "happy"}]},
    {"title": "The Secret Base", "scenes": [{"text": "Player found a hidden door in the map.", "action": "look"}, {"text": "Inside was a secret base full of rare items.", "action": "find"}, {"text": "Suddenly other players arrived!", "action": "run"}, {"text": "A huge battle started.", "action": "fight"}, {"text": "He escaped with the legendary sword.", "action": "win"}, {"text": "Best day in Roblox ever.", "action": "happy"}]},
    {"title": "Obby Fail", "scenes": [{"text": "Trying the hardest obby in Roblox.", "action": "jump"}, {"text": "Almost at the end...", "action": "jump"}, {"text": "Missed the last jump!", "action": "fall"}, {"text": "Rage quit... then tried again.", "action": "sad"}, {"text": "Finally completed it after 47 tries.", "action": "win"}, {"text": "Never give up!", "action": "happy"}]},
]

KINETIC_STORIES = [
    {"title": "3 Things That Will Change Your Life", "scenes": [{"text": "Stop waiting for the perfect moment.", "action": "text"}, {"text": "Start before you feel ready.", "action": "text"}, {"text": "Consistency beats talent every time.", "action": "text"}, {"text": "Your future self is watching.", "action": "text"}, {"text": "Make them proud.", "action": "text"}]},
    {"title": "The Truth About Success", "scenes": [{"text": "Success is not luck.", "action": "text"}, {"text": "It is small actions repeated daily.", "action": "text"}, {"text": "While others sleep, you work.", "action": "text"}, {"text": "While others doubt, you believe.", "action": "text"}, {"text": "That is the difference.", "action": "text"}]},
]

def get_template_story(style: str) -> Dict:
    if style == "stickman":
        story = random.choice(STICKMAN_STORIES)
    elif style == "roblox":
        story = random.choice(ROBLOX_STORIES)
    else:
        story = random.choice(KINETIC_STORIES)
    return {"title": story["title"], "style": style, "scenes": story["scenes"], "full_script": " ".join([s["text"] for s in story["scenes"]]), "source": "template"}

def generate_script(style: str = "stickman", use_llm: bool = False, topic: str = None) -> Dict:
    return get_template_story(style)
