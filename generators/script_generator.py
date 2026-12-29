"""
Story & Script Generator
Supports template mode (fully free) and optional LLM mode.
Many more story templates for variety.
"""

import random
import json
from typing import Dict, List
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL

# ========== STICKMAN STORIES ==========
STICKMAN_STORIES = [
    {
        "title": "The Last Cookie",
        "scenes": [
            {"text": "There was only one cookie left...", "action": "look"},
            {"text": "Two stickmen stared at it.", "action": "stand"},
            {"text": "Suddenly one grabbed it!", "action": "run"},
            {"text": "The other chased him across the room.", "action": "chase"},
            {"text": "They both fell... and the cookie broke in half.", "action": "fall"},
            {"text": "They shared it and became best friends.", "action": "happy"},
        ]
    },
    {
        "title": "Alien Invasion",
        "scenes": [
            {"text": "A strange light appeared in the sky.", "action": "look"},
            {"text": "A tiny alien landed next to the stickman.", "action": "stand"},
            {"text": "The alien said: 'Take me to your leader!'", "action": "talk"},
            {"text": "The stickman pointed to his dog.", "action": "point"},
            {"text": "The alien left confused.", "action": "run"},
            {"text": "Best day ever.", "action": "happy"},
        ]
    },
    {
        "title": "The Magic Stick",
        "scenes": [
            {"text": "A stickman found a glowing stick.", "action": "look"},
            {"text": "When he waved it, he could fly!", "action": "fly"},
            {"text": "He flew over the city.", "action": "fly"},
            {"text": "But then the magic ran out...", "action": "fall"},
            {"text": "He landed safely on a soft cloud of cotton candy.", "action": "happy"},
            {"text": "What a ride!", "action": "happy"},
        ]
    },
    {
        "title": "Robot Friend",
        "scenes": [
            {"text": "A lonely stickman built a robot.", "action": "build"},
            {"text": "The robot came to life!", "action": "stand"},
            {"text": "They played games together.", "action": "happy"},
            {"text": "One day the robot broke.", "action": "sad"},
            {"text": "The stickman fixed it with love.", "action": "build"},
            {"text": "Best friends forever.", "action": "happy"},
        ]
    },
    {
        "title": "Time Machine",
        "scenes": [
            {"text": "Stickman invented a time machine.", "action": "build"},
            {"text": "He went to the age of dinosaurs!", "action": "run"},
            {"text": "A T-Rex started chasing him.", "action": "chase"},
            {"text": "He jumped back into the machine just in time.", "action": "run"},
            {"text": "Back home... with a dinosaur egg?", "action": "look"},
            {"text": "Oops.", "action": "happy"},
        ]
    },
    {
        "title": "The Invisible Friend",
        "scenes": [
            {"text": "Stickman claimed he had an invisible friend.", "action": "talk"},
            {"text": "Nobody believed him.", "action": "sad"},
            {"text": "Then the invisible friend stole everyone's lunch.", "action": "run"},
            {"text": "Chaos everywhere!", "action": "chase"},
            {"text": "Stickman just smiled.", "action": "happy"},
            {"text": "Told you so.", "action": "point"},
        ]
    },
    {
        "title": "Super Stickman",
        "scenes": [
            {"text": "A radioactive pencil bit the stickman.", "action": "look"},
            {"text": "He gained super powers!", "action": "happy"},
            {"text": "He could draw anything into existence.", "action": "build"},
            {"text": "He drew a giant sandwich.", "action": "happy"},
            {"text": "Then accidentally drew a black hole.", "action": "fall"},
            {"text": "Note to self: be careful what you draw.", "action": "sad"},
        ]
    },
    {
        "title": "The Haunted House",
        "scenes": [
            {"text": "Stickman entered an old haunted house.", "action": "look"},
            {"text": "Strange noises came from upstairs.", "action": "stand"},
            {"text": "A ghost appeared!", "action": "shock"},
            {"text": "They started a dance battle.", "action": "happy"},
            {"text": "The ghost lost and became his roommate.", "action": "happy"},
            {"text": "Best roommate ever... mostly.", "action": "talk"},
        ]
    },
    {
        "title": "Cooking Disaster",
        "scenes": [
            {"text": "Stickman decided to cook for the first time.", "action": "build"},
            {"text": "He put everything in one pot.", "action": "stand"},
            {"text": "The kitchen exploded.", "action": "fall"},
            {"text": "Firefighters arrived laughing.", "action": "look"},
            {"text": "They ordered pizza instead.", "action": "happy"},
            {"text": "Cooking is harder than it looks.", "action": "sad"},
        ]
    },
    {
        "title": "The Race",
        "scenes": [
            {"text": "It was the annual stickman race.", "action": "stand"},
            {"text": "Everyone lined up.", "action": "look"},
            {"text": "GO!", "action": "run"},
            {"text": "Stickman was in last place...", "action": "chase"},
            {"text": "Until he took a shortcut through a portal.", "action": "fly"},
            {"text": "He won... but was banned forever.", "action": "happy"},
        ]
    },
    {
        "title": "Lost in Space",
        "scenes": [
            {"text": "Stickman's rocket ran out of fuel.", "action": "look"},
            {"text": "He floated in space.", "action": "fly"},
            {"text": "A friendly alien spaceship picked him up.", "action": "stand"},
            {"text": "They dropped him on the wrong planet.", "action": "fall"},
            {"text": "At least the gravity was nice.", "action": "happy"},
            {"text": "New adventure begins.", "action": "run"},
        ]
    },
    {
        "title": "The Mirror",
        "scenes": [
            {"text": "Stickman looked into a magical mirror.", "action": "look"},
            {"text": "His reflection stepped out!", "action": "shock"},
            {"text": "They started arguing about who is real.", "action": "talk"},
            {"text": "A chase around the room began.", "action": "chase"},
            {"text": "They both got tired and became friends.", "action": "happy"},
            {"text": "Two is better than one.", "action": "happy"},
        ]
    },
]

# ========== ROBLOX STORIES ==========
ROBLOX_STORIES = [
    {
        "title": "Noob vs Pro",
        "scenes": [
            {"text": "A noob joined the game for the first time.", "action": "spawn"},
            {"text": "A pro player laughed at his avatar.", "action": "laugh"},
            {"text": "The noob found a secret weapon.", "action": "find"},
            {"text": "He defeated the pro in one hit!", "action": "win"},
            {"text": "The pro was shocked.", "action": "shock"},
            {"text": "Never underestimate a noob.", "action": "happy"},
        ]
    },
    {
        "title": "The Secret Base",
        "scenes": [
            {"text": "Player found a hidden door in the map.", "action": "look"},
            {"text": "Inside was a secret base full of rare items.", "action": "find"},
            {"text": "Suddenly other players arrived!", "action": "run"},
            {"text": "A huge battle started.", "action": "fight"},
            {"text": "He escaped with the legendary sword.", "action": "win"},
            {"text": "Best day in Roblox ever.", "action": "happy"},
        ]
    },
    {
        "title": "Obby Fail",
        "scenes": [
            {"text": "Trying the hardest obby in Roblox.", "action": "jump"},
            {"text": "Almost at the end...", "action": "jump"},
            {"text": "Missed the last jump!", "action": "fall"},
            {"text": "Rage quit... then tried again.", "action": "sad"},
            {"text": "Finally completed it after 47 tries.", "action": "win"},
            {"text": "Never give up!", "action": "happy"},
        ]
    },
    {
        "title": "Adopt Me Drama",
        "scenes": [
            {"text": "Player finally hatched a legendary pet.", "action": "happy"},
            {"text": "A rich player offered limiteds for it.", "action": "talk"},
            {"text": "He said no.", "action": "stand"},
            {"text": "The rich player started flexing.", "action": "laugh"},
            {"text": "Then lost all his items in a scam.", "action": "shock"},
            {"text": "Karma is real in Adopt Me.", "action": "happy"},
        ]
    },
    {
        "title": "Brookhaven Roleplay",
        "scenes": [
            {"text": "Joined Brookhaven as a normal citizen.", "action": "spawn"},
            {"text": "Suddenly became a police officer.", "action": "stand"},
            {"text": "Caught a criminal red-handed.", "action": "run"},
            {"text": "High speed chase through the city!", "action": "chase"},
            {"text": "Arrested him at the diner.", "action": "win"},
            {"text": "Best roleplay session ever.", "action": "happy"},
        ]
    },
    {
        "title": "Tycoon Tycoon",
        "scenes": [
            {"text": "Started a new tycoon from zero.", "action": "build"},
            {"text": "Buttons everywhere!", "action": "run"},
            {"text": "A griefer destroyed half the base.", "action": "shock"},
            {"text": "Rebuilt everything stronger.", "action": "build"},
            {"text": "Reached the final upgrade.", "action": "win"},
            {"text": "Now the griefer is jealous.", "action": "laugh"},
        ]
    },
    {
        "title": "Doors Horror",
        "scenes": [
            {"text": "Entered the hotel in Doors.", "action": "look"},
            {"text": "Heard strange sounds behind the door.", "action": "stand"},
            {"text": "Rush is coming!", "action": "run"},
            {"text": "Hid in the closet just in time.", "action": "fall"},
            {"text": "Made it to door 100.", "action": "win"},
            {"text": "Never playing at 3 AM again.", "action": "sad"},
        ]
    },
    {
        "title": "Pet Simulator Flex",
        "scenes": [
            {"text": "Opened 100 huge eggs.", "action": "find"},
            {"text": "Got nothing good...", "action": "sad"},
            {"text": "Last egg hatched a huge secret pet!", "action": "shock"},
            {"text": "Everyone in the server came to see.", "action": "look"},
            {"text": "Instant flex achieved.", "action": "happy"},
            {"text": "Worth every Robux.", "action": "win"},
        ]
    },
    {
        "title": "BedWars Clutch",
        "scenes": [
            {"text": "Last one alive on the team.", "action": "stand"},
            {"text": "Enemies destroyed the bed.", "action": "shock"},
            {"text": "One vs three situation.", "action": "fight"},
            {"text": "Insane bridge fight!", "action": "chase"},
            {"text": "Clutched the win!", "action": "win"},
            {"text": "Chat went crazy.", "action": "happy"},
        ]
    },
    {
        "title": "Free Admin Chaos",
        "scenes": [
            {"text": "Someone gave free admin commands.", "action": "look"},
            {"text": "The entire server went crazy.", "action": "run"},
            {"text": "Flying, exploding, raining tacos!", "action": "fly"},
            {"text": "Server lagged into another dimension.", "action": "fall"},
            {"text": "Best 10 minutes of Roblox.", "action": "happy"},
            {"text": "Then everyone got banned.", "action": "sad"},
        ]
    },
]

# ========== KINETIC / MOTIVATION STORIES ==========
KINETIC_STORIES = [
    {
        "title": "3 Things That Will Change Your Life",
        "scenes": [
            {"text": "Stop waiting for the perfect moment.", "action": "text"},
            {"text": "Start before you feel ready.", "action": "text"},
            {"text": "Consistency beats talent every time.", "action": "text"},
            {"text": "Your future self is watching.", "action": "text"},
            {"text": "Make them proud.", "action": "text"},
        ]
    },
    {
        "title": "The Truth About Success",
        "scenes": [
            {"text": "Success is not luck.", "action": "text"},
            {"text": "It is small actions repeated daily.", "action": "text"},
            {"text": "While others sleep, you work.", "action": "text"},
            {"text": "While others doubt, you believe.", "action": "text"},
            {"text": "That is the difference.", "action": "text"},
        ]
    },
    {
        "title": "Stop Scrolling",
        "scenes": [
            {"text": "You have been scrolling for 40 minutes.", "action": "text"},
            {"text": "What did you gain?", "action": "text"},
            {"text": "Put the phone down.", "action": "text"},
            {"text": "Do one thing that matters today.", "action": "text"},
            {"text": "Your future depends on it.", "action": "text"},
        ]
    },
    {
        "title": "Discipline Over Motivation",
        "scenes": [
            {"text": "Motivation is temporary.", "action": "text"},
            {"text": "Discipline is permanent.", "action": "text"},
            {"text": "Show up even when you don't feel like it.", "action": "text"},
            {"text": "That is how winners are made.", "action": "text"},
            {"text": "Be the person who doesn't quit.", "action": "text"},
        ]
    },
    {
        "title": "One Year From Now",
        "scenes": [
            {"text": "One year from now you will wish you started today.", "action": "text"},
            {"text": "The best time was yesterday.", "action": "text"},
            {"text": "The second best time is now.", "action": "text"},
            {"text": "Stop planning. Start doing.", "action": "text"},
            {"text": "Your future self will thank you.", "action": "text"},
        ]
    },
    {
        "title": "The 1% Rule",
        "scenes": [
            {"text": "Improve just 1% every day.", "action": "text"},
            {"text": "In one year you will be 37 times better.", "action": "text"},
            {"text": "Small steps create massive results.", "action": "text"},
            {"text": "Don't break the chain.", "action": "text"},
            {"text": "Start today.", "action": "text"},
        ]
    },
]


def get_template_story(style: str) -> Dict:
    if style == "stickman":
        story = random.choice(STICKMAN_STORIES)
    elif style == "roblox":
        story = random.choice(ROBLOX_STORIES)
    else:
        story = random.choice(KINETIC_STORIES)
    return {
        "title": story["title"],
        "style": style,
        "scenes": story["scenes"],
        "full_script": " ".join([s["text"] for s in story["scenes"]]),
        "source": "template"
    }


def generate_with_llm(style: str, topic: str = None) -> Dict:
    if not OPENAI_API_KEY:
        return get_template_story(style)
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
        prompt = f"""Create a short, funny, viral-style story for a {style} animation video.
Return ONLY valid JSON in this exact format:
{{
  "title": "Short catchy title",
  "scenes": [
    {{"text": "Narration line 1", "action": "look"}},
    {{"text": "Narration line 2", "action": "run"}}
  ]
}}
Use 5-7 short scenes. Actions: look, stand, run, chase, fall, happy, sad, talk, point, fly, build, jump, fight, win, shock, spawn, find, laugh.
Make it entertaining for YouTube Shorts / Instagram Reels."""
        if topic:
            prompt += f"\nTopic idea: {topic}"
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.9,
            max_tokens=600
        )
        content = response.choices[0].message.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        data = json.loads(content)
        data["style"] = style
        data["full_script"] = " ".join([s["text"] for s in data["scenes"]])
        data["source"] = "llm"
        return data
    except Exception as e:
        print(f"[script] LLM failed ({e}), falling back to template")
        return get_template_story(style)


def generate_script(style: str = "stickman", use_llm: bool = False, topic: str = None) -> Dict:
    if use_llm and OPENAI_API_KEY:
        return generate_with_llm(style, topic)
    return get_template_story(style)


if __name__ == "__main__":
    for s in ["stickman", "roblox", "kinetic"]:
        story = generate_script(s)
        print(f"\n=== {s.upper()} ===")
        print(f"Title: {story['title']}")
        for scene in story["scenes"]:
            print(f"  [{scene['action']}] {scene['text']}")
