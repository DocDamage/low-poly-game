"""Roles for every person: which shared clips each job plays, and the role of each
imported cast-kit person. Writes data/animation/cast_roles.json and checks that every
clip a role names exists and that no clip goes unused.
    python tools/animation/cast_roles.py
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

SOCIAL = ["Talk_Calm", "Talk_Animated", "Nod", "Laugh", "Wave", "Point", "Shrug", "Shake_Head"]
REACT = ["Flinch", "Startle_Jump", "Cower", "Look_Around"]
R = {}


def role(name, gait, work, alt=(), idle=("Idle", "Idle_Shift", "Idle_Look"), social=SOCIAL, react=REACT, sit=None, note=""):
    R[name] = {"gait": gait, "work": list(work), "alt": list(alt), "idle": list(idle), "social": list(social), "react": list(react)}
    if sit:
        R[name]["sit"] = list(sit)
    if note:
        R[name]["note"] = note


# --- civilians
role("commuter", "Walk_Brisk", ["Phone_Call_Walk", "Text_Phone_Walk", "Drink_Coffee_Walk"], ["Check_Watch_Walk", "Hail_Taxi", "Check_Watch"], sit=["Text_Phone_Sit", "Drink_Coffee_Sit"])
role("umbrella_commuter", "Walk_Brisk", ["Hold_Umbrella_Walk"], ["Hold_Umbrella", "Check_Watch_Walk", "Hail_Taxi"])
role("jogger", "Jog", ["Jog", "Stretch_Hamstring"], ["Wipe_Brow", "Check_Watch", "Sprint"])
role("dog_walker", "Walk_Casual", ["Hold_Leash_Walk", "Hold_Leash"], ["Pet_Animal_Crouch", "Throw_Ball", "Pet_Animal_Kneel", "Pet_Animal"])
role("shopper", "Walk_Casual", ["Carry_Bags_Walk", "Shop_Browse_Walk", "Shop_Browse"], ["Carry_Bags", "Selfie", "Reach_Shelf"])
role("skater", "Skateboard_Push", ["Skateboard_Push"], ["Idle_Bored", "Thumbs_Up", "Walk_Swagger"])
role("retiree", "Walk_Elderly", ["Read_Newspaper_Sit", "Read_Newspaper"], ["Fishing_Wait_Sit", "Fishing_Cast_Sit", "Stretch_Yawn_Sit", "Sleep_Sit"], idle=["Idle", "Idle_Sit", "Idle_Look_Sit"], sit=["Read_Newspaper_Sit", "Sleep_Sit"])
role("student", "Skip", ["Read_Book_Walk", "Read_Book", "Text_Phone"], ["Read_Book_Sit", "Read_Book_Ground", "Raise_Hand" if False else "Point"], sit=["Read_Book_Sit"])
role("tourist", "Walk_Casual", ["Photo_Take", "Selfie_Walk", "Selfie"], ["Photo_Take_Walk", "Photo_Take_Crouch", "Point_Walk", "Read_Newspaper_Walk"])
role("surfer", "Walk_Swagger", ["Surfboard_Carry_Walk", "Surfboard_Carry"], ["Hands_Hips", "Thumbs_Up", "Swim", "Tread_Water"])
role("clubber", "Walk_Swagger", ["Dance_Club"], ["Cross_Arms", "Text_Phone", "Idle_Bored"])
role("music_fan", "Walk_Casual", ["Headphones_Listen", "Clap"], ["Headphones_Listen_Sit", "Nod_Walk", "Clap_Sit"])
role("tennis_player", "Jog", ["Tennis_Swing", "Tennis_Serve"], ["Wipe_Brow", "Cheer", "Strafe_L", "Strafe_R"])
role("yoga_instructor", "Walk_Casual", ["Yoga_Tree", "Yoga_Warrior"], ["Stretch_Hamstring", "Present_Gesture", "Lounge_Ground"])
role("exec", "Walk_Brisk", ["Phone_Call_Walk", "Phone_Call", "Check_Watch_Walk"], ["Argue", "Shake_Hand", "Typing_Sit", "Hands_Hips"], sit=["Typing_Sit", "Phone_Call_Sit"])
role("traveler", "Walk_Tired", ["Carry_Bags_Walk", "Check_Watch"], ["Read_Newspaper_Sit", "Carry_Bags", "Hail_Taxi"])
role("superfan", "Walk_Swagger", ["Fan_Cheer_Sign", "Cheer"], ["Fan_Cheer_Sign_Sit", "Cheer_Sit", "Clap", "Wave_Big"])
role("vip_guest", "Walk_Casual", ["Toast_Goblet", "Fan_Self"], ["Toast_Goblet_Sit", "Fan_Self_Sit", "Curtsy", "Bow_Courtly"], sit=["Toast_Goblet_Sit", "Fan_Self_Sit"])
role("flapper", "Walk_Swagger", ["Dance_Charleston"], ["Fan_Self", "Laugh", "Toast_Goblet"])
role("schoolchild", "Skip", ["Read_Book_Walk", "Skip"], ["Read_Book_Ground", "Wave_Big", "Throw_Ball"])

# --- service
role("barista", "Walk_Brisk", ["Make_Coffee", "Hand_Over"], ["Wipe_Counter", "Serve_Tray_Walk"])
role("bartender", "Walk", ["Shake_Cocktail", "Pour_Drink"], ["Wipe_Counter", "Hand_Over", "Serve_Tray"])
role("chef", "Walk_Brisk", ["Cook_Stir", "Chop_Knife", "Cook_Flip"], ["Wipe_Counter", "Serve_Tray_Walk", "Wipe_Brow"])
role("sushi_chef", "Walk", ["Roll_Sushi", "Chop_Knife"], ["Hand_Over", "Bow"])
role("noodle_chef", "Walk", ["Cook_Stir", "Chop_Knife"], ["Hand_Over", "Serve_Tray", "Wipe_Brow"])
role("food_vendor", "Walk", ["Sell_Shout", "Cook_Flip", "Hand_Over"], ["Count_Money", "Sell_Shout_Walk", "Push_Cart_Walk"])
role("florist", "Walk_Casual", ["Arrange_Flowers", "Water_Plants"], ["Pour_Water_Can", "Arrange_Flowers_Sit", "Hand_Over", "Water_Plants_Walk"])
role("flower_seller", "Walk_Casual", ["Sell_Shout_Walk", "Hand_Over_Walk"], ["Sell_Shout", "Arrange_Flowers", "Count_Money"])
role("bellhop", "Walk_Brisk", ["Carry_Bags_Walk", "Push_Cart_Walk"], ["Carry_Bags", "Bow", "Hand_Over"])
role("concierge", "Walk", ["Present_Gesture", "Typing"], ["Bow", "Hand_Over", "Phone_Call"])
role("waiter", "Walk_Brisk", ["Serve_Tray_Walk", "Serve_Tray"], ["Wipe_Counter", "Hand_Over", "Bow"])
role("librarian", "Walk", ["Shelve_Books", "Read_Book"], ["Stamp_Papers", "Stamp_Papers_Sit", "Read_Book_Sit"], sit=["Stamp_Papers_Sit", "Read_Book_Sit"])
role("guide", "Walk_Casual", ["Present_Gesture_Walk", "Present_Gesture"], ["Point", "Point_Walk", "Talk_Animated_Walk"])
role("curator", "Walk", ["Present_Gesture", "Clipboard_Check"], ["Think", "Take_Notes", "Cross_Arms"])
role("news_anchor", "Walk_Brisk", ["Present_News_Sit", "Present_News"], ["Read_Newspaper_Sit", "Nod_Sit", "Talk_Calm"], sit=["Present_News_Sit"])
role("newsboy", "Skip", ["Newspaper_Call_Walk", "Newspaper_Call"], ["Hand_Over", "Count_Money"])
role("banker", "Walk_Brisk", ["Count_Money", "Stamp_Papers_Sit"], ["Count_Money_Sit", "Check_Watch", "Shake_Hand"], sit=["Count_Money_Sit", "Stamp_Papers_Sit"])
role("postal", "Walk_Brisk", ["Hand_Over_Walk", "Carry_Shoulder_Walk"], ["Hand_Over", "Carry_Box_Walk", "Wave"])
role("courier", "Run", ["Carry_Shoulder_Walk", "Hand_Over"], ["Check_Watch", "Text_Phone_Walk", "Sprint"])
role("cab_driver", "Walk", ["Steer_Wheel_Sit", "Wave"], ["Hail_Taxi", "Read_Newspaper_Sit", "Idle_Bored"], sit=["Steer_Wheel_Sit"])
role("typesetter", "Walk", ["Typeset", "Typeset_Sit"], ["Wipe_Brow", "Read_Newspaper"], sit=["Typeset_Sit"])
role("boater", "Walk_Casual", ["Row_Oars_Sit", "Haul_Rope"], ["Fishing_Cast", "Fishing_Wait"], sit=["Row_Oars_Sit"])
role("iceman", "Walk_Tired", ["Carry_Shoulder_Walk", "Carry_Shoulder"], ["Wipe_Brow", "Hand_Over"])

# --- trades
role("construction", "Walk", ["Hammer", "Jackhammer", "Drill_Wall"], ["Hammer_Crouch", "Carry_Box_Walk", "Shovel", "Wipe_Brow", "Saw"], idle=["Idle", "Hands_Hips", "Idle_Shift"])
role("welder", "Walk", ["Weld", "Weld_Kneel", "Weld_Crouch"], ["Hammer_Kneel", "Wipe_Brow", "Carry_Box"])
role("mechanic", "Walk", ["Wrench", "Fix_Engine_Lean", "Wrench_Lie"], ["Wrench_Kneel", "Wrench_Crouch", "Wipe_Brow", "Turn_Valve"])
role("engineer", "Walk_Brisk", ["Turn_Valve", "Clipboard_Check", "Pull_Lever"], ["Scan_Device", "Turn_Valve_Kneel", "Wrench", "Radio_Call"])
role("machine_operator", "Walk", ["Operate_Controls_Sit", "Pull_Lever_Sit"], ["Operate_Controls", "Pull_Lever", "Signal_Wands", "Radio_Call"], sit=["Operate_Controls_Sit"])
role("driller", "Walk_Tired", ["Jackhammer", "Drill_Wall", "Drill_Wall_Kneel"], ["Pickaxe", "Wipe_Brow", "Lantern_Hold_Walk"])
role("miner", "Walk_Tired", ["Pickaxe", "Pickaxe_Kneel", "Shovel"], ["Lantern_Hold_Walk", "Push_Cart_Walk", "Wipe_Brow", "Dig_Tunnel_Kneel"])
role("blaster", "Walk_Brisk", ["Detonate_Plunger_Kneel", "Detonate_Plunger"], ["Detonate_Plunger_Crouch", "Radio_Call", "Clipboard_Check", "Wave_Flag", "Cower_Crouch"])
role("foreman", "Walk_Brisk", ["Clipboard_Check_Walk", "Point", "Radio_Call_Walk"], ["Argue", "Hands_Hips", "Clipboard_Check"])
role("geologist", "Walk", ["Scoop_Sample_Kneel", "Scan_Device", "Take_Notes"], ["Scoop_Sample_Crouch", "Binoculars", "Inspect_Ground_Crouch"])
role("safety_lead", "Walk_Patrol", ["Clipboard_Check_Walk", "Hold_Stop_Sign"], ["Hold_Stop_Sign_Walk", "Point", "Radio_Call", "Wave_Flag"])
role("haul_driver", "Walk", ["Steer_Wheel_Sit", "Steer_Wheel"], ["Wave", "Wipe_Brow", "Drink_Coffee"], sit=["Steer_Wheel_Sit"])
role("sweeper", "Walk_Tired", ["Sweep_Walk", "Sweep"], ["Mop_Walk", "Mop", "Wipe_Brow"])
role("window_washer", "Walk", ["Wipe_Window"], ["Climb_Ladder", "Hose_Spray", "Wipe_Brow"])
role("sorter", "Walk", ["Sort_Conveyor"], ["Carry_Box", "Wipe_Brow", "Clipboard_Check"])
role("dispatcher", "Walk", ["Typing_Sit", "Headphones_Listen_Sit", "Radio_Call_Sit"], ["Typing", "Radio_Call", "Drink_Coffee_Sit"], sit=["Typing_Sit"])
role("garbage_collector", "Walk_Brisk", ["Carry_Bags_Walk", "Push_Cart_Walk", "Steer_Wheel_Sit"], ["Push_Cart", "Carry_Box", "Sweep", "Wipe_Brow"])
role("hazmat", "Walk_Sneak", ["Scan_Device", "Scan_Device_Crouch", "Hose_Spray"], ["Inspect_Ground_Crouch", "Radio_Call", "Hose_Spray_Walk"])
role("salvager", "Walk", ["Carry_Box_Walk", "Pickaxe", "Saw"], ["Inspect_Ground_Kneel", "Carry_Shoulder_Walk", "Saw_Kneel"])
role("diver", "Swim", ["Dive_Swim", "Swim", "Tread_Water"], ["Lantern_Hold", "Scoop_Sample_Kneel", "Inspect_Ground_Kneel"])
role("farmer", "Walk", ["Plant_Seedling_Kneel", "Water_Plants", "Plant_Seedling_Crouch"], ["Hose_Spray", "Carry_Box_Walk", "Wipe_Brow"])
role("trader", "Walk_Casual", ["Sell_Shout", "Count_Money", "Hand_Over"], ["Count_Money_Sit", "Shake_Hand", "Argue"])
role("signal_tech", "Walk", ["Scan_Device", "Drill_Wall", "Tinker_Small"], ["Climb_Ladder", "Radio_Call", "Turn_Valve"])
role("rail_engineer", "Walk", ["Pull_Lever", "Operate_Controls"], ["Wave_Flag", "Lantern_Hold_Walk", "Turn_Valve"])
role("clockmaker", "Walk_Elderly", ["Tinker_Small_Sit", "Tinker_Small"], ["Check_Watch", "Think"], sit=["Tinker_Small_Sit"])
role("artist", "Walk_Casual", ["Paint_Canvas", "Sketch_Sit"], ["Paint_Canvas_Sit", "Think", "Spray_Paint"])
role("forger", "Walk_Sneak", ["Tinker_Small_Sit", "Stamp_Papers_Sit"], ["Count_Money", "Look_Around"], sit=["Tinker_Small_Sit"])
role("fixer", "Walk_Swagger", ["Typing", "Phone_Call", "VR_Headset"], ["Look_Around", "Cross_Arms", "Count_Money"])
role("boss", "Walk_Swagger", ["Count_Money_Sit", "Phone_Call_Sit", "Toast_Goblet_Sit"], ["Cross_Arms", "Point", "Argue"], sit=["Count_Money_Sit"])
role("dockhand", "Walk", ["Haul_Rope", "Carry_Box_Walk", "Carry_Shoulder"], ["Carry_Box", "Wipe_Brow", "Wave"])

# --- science and expedition
role("astronomer", "Walk", ["Telescope_Look", "Take_Notes"], ["Telescope_Look_Sit", "Point", "Think"])
role("observer", "Walk_Sneak", ["Binoculars", "Telescope_Look_Sit"], ["Take_Notes_Sit", "Stretch_Yawn", "Drink_Coffee"])
role("radio_analyst", "Walk", ["Headphones_Listen_Sit", "Typing_Sit"], ["Headphones_Listen", "Adjust_Dish", "Take_Notes"], sit=["Headphones_Listen_Sit"])
role("dish_engineer", "Walk", ["Adjust_Dish", "Turn_Valve", "Climb_Ladder"], ["Wrench", "Radio_Call", "Scan_Device"])
role("linguist", "Walk", ["Gesture_Decode", "Gesture_Decode_Sit"], ["Take_Notes", "Think", "Headphones_Listen"])
role("signal_scout", "Walk_Patrol", ["Scan_Device_Walk", "Scan_Device"], ["Binoculars_Kneel", "Radio_Call_Walk", "Scan_Device_Crouch"])
role("volcanologist", "Walk", ["Scoop_Sample_Kneel", "Scan_Device", "Binoculars"], ["Take_Notes", "Wipe_Brow", "Scoop_Sample_Crouch"])
role("seismologist", "Walk", ["Typing_Sit", "Clipboard_Check", "Scan_Device_Crouch"], ["Take_Notes", "Think", "Drill_Wall_Kneel"], sit=["Typing_Sit"])
role("climber", "Walk", ["Climb_Ladder", "Haul_Rope"], ["Binoculars", "Wipe_Brow", "Stretch_Hamstring"])
role("ranger", "Walk_Patrol", ["Binoculars", "Radio_Call_Walk", "Take_Notes"], ["Binoculars_Crouch", "Point", "Binoculars_Kneel", "Flashlight_Sweep_Walk"])
role("pilot", "Walk_Brisk", ["Operate_Controls_Sit", "Signal_Wands"], ["Radio_Call", "Clipboard_Check", "Thumbs_Up"], sit=["Operate_Controls_Sit"])
role("drone_pilot", "Walk", ["Drone_Control", "Drone_Control_Sit"], ["Look_Around", "Point", "Thumbs_Up"])
role("vr_developer", "Walk_Casual", ["VR_Headset", "Typing_Sit"], ["VR_Headset_Sit", "Think", "Drink_Coffee"], sit=["Typing_Sit"])
role("ship_captain", "Walk_Swagger", ["Steer_Wheel", "Binoculars"], ["Lookout_Spyglass", "Haul_Rope", "Salute"])
role("cable_operator", "Walk", ["Pull_Lever", "Operate_Controls"], ["Radio_Call", "Wave", "Clipboard_Check"])
role("mountain_guide", "Walk", ["Present_Gesture_Walk", "Binoculars"], ["Point_Walk", "Lantern_Hold_Walk", "Climb_Ladder"])
role("vip_stargazer", "Walk_Casual", ["Telescope_Look", "Toast_Goblet"], ["Selfie", "Photo_Take", "Laugh"])
role("medic", "Walk_Brisk", ["Medic_Check", "Medic_Bandage_Kneel", "Medic_CPR_Kneel"], ["Medic_Check_Kneel", "Medic_Bandage", "Radio_Call", "Run"])
role("scholar_phantom", "Float_Hover", ["Read_Book", "Ghost_Moan"], ["Haunt_Reach", "Read_Book_Walk"], react=["Ghost_Moan", "Haunt_Reach"])
role("phantom_conductor", "Float_Hover", ["Conduct_Phantom", "Punch_Ticket"], ["Conduct_Phantom_Walk", "Lantern_Hold_Walk"], react=["Ghost_Moan", "Haunt_Reach"])

# --- police, law and prison
role("patrol_officer", "Walk_Patrol", ["Direct_Traffic", "Radio_Call_Walk", "Baton_Ready_Walk"], ["Salute_Walk", "Flashlight_Sweep", "Take_Notes", "Badge_Show", "Salute", "Handcuff", "Flashlight_Sweep_Walk"], react=["Flinch", "Aim_Pistol", "Look_Around", "Run"])
role("traffic_trooper", "Walk_Patrol", ["Direct_Traffic", "Take_Notes"], ["Radio_Call", "Badge_Show", "Steer_Wheel_Sit", "Salute"], react=["Flinch", "Aim_Pistol", "Look_Around"])
role("desk_officer", "Walk", ["Typing_Sit", "Stamp_Papers_Sit", "Phone_Call_Sit"], ["Radio_Call_Sit", "Drink_Coffee_Sit", "Hand_Over"], sit=["Typing_Sit"])
role("commander", "Walk_Brisk", ["Point", "Radio_Call", "Cross_Arms"], ["Salute", "Argue", "Present_Gesture", "Hands_Hips"])
role("detective", "Walk", ["Take_Notes", "Interrogate_Lean", "Inspect_Ground_Crouch"], ["Take_Notes_Walk", "Interrogate_Lean_Sit", "Phone_Call", "Badge_Show", "Think"], react=["Flinch", "Aim_Pistol", "Look_Around"])
role("undercover", "Walk_Casual", ["Phone_Call", "Read_Newspaper", "Look_Around"], ["Text_Phone", "Drink_Coffee", "Badge_Show", "Aim_Pistol_Walk"], react=["Aim_Pistol", "Run"])
role("csi", "Walk", ["Inspect_Ground_Kneel", "Photo_Take_Crouch", "Scan_Device_Crouch"], ["Take_Notes", "Photo_Take", "Inspect_Ground_Crouch"])
role("bomb_tech", "Walk_Sneak", ["Defuse_Kneel", "Scan_Device_Crouch"], ["Defuse_Crouch", "Radio_Call", "Wipe_Brow"], react=["Cower_Crouch", "Flinch"])
role("federal_agent", "Walk_Brisk", ["Badge_Show", "Phone_Call", "Take_Notes"], ["Aim_Pistol_Kneel", "Aim_Pistol", "Aim_Pistol_Walk", "Talk_Calm"], react=["Aim_Pistol", "Aim_Pistol_Crouch", "Look_Around"])
role("analyst", "Walk", ["Typing_Sit", "Typing"], ["Clipboard_Check", "Present_Gesture", "Drink_Coffee_Sit"], sit=["Typing_Sit"])
role("tactical", "Walk_Tactical", ["Aim_Rifle_Walk", "Aim_Rifle"], ["Aim_Rifle_Crouch", "Aim_Rifle_Kneel", "Shoot_Rifle", "Run_Tactical"], idle=["Idle", "Look_Around"], react=["Aim_Rifle_Crouch", "Shoot_Rifle_Crouch"])
role("breacher", "Walk_Tactical", ["Breach_Ram", "Aim_Rifle_Walk"], ["Aim_Rifle_Kneel", "Run_Tactical"], react=["Aim_Rifle_Crouch"])
role("marksman", "Walk_Sneak", ["Sniper_Aim_Lie", "Sniper_Aim_Kneel"], ["Binoculars_Kneel", "Aim_Rifle_Kneel", "Shoot_Rifle_Kneel"], react=["Sniper_Aim_Kneel"])
role("shield_officer", "Walk_Tactical", ["Shield_Advance_Walk", "Shield_Advance"], ["Shield_Advance_Crouch", "Aim_Pistol_Walk"], react=["Shield_Advance_Crouch"])
role("tactical_medic", "Walk_Tactical", ["Medic_Bandage_Kneel", "Medic_CPR_Kneel"], ["Aim_Pistol_Crouch", "Run_Tactical", "Medic_Check_Kneel"])
role("riot_officer", "March", ["Shield_Advance_Walk", "Baton_Ready"], ["Shield_Advance", "Baton_Ready_Walk", "Handcuff"], react=["Shield_Advance_Crouch"])
role("k9_handler", "Walk_Patrol", ["Hold_Leash_Walk", "Hold_Leash"], ["Pet_Animal_Crouch", "Throw_Ball", "Radio_Call"])
role("motorcycle_officer", "Walk_Swagger", ["Steer_Wheel_Sit", "Direct_Traffic"], ["Take_Notes", "Badge_Show", "Radio_Call"], sit=["Steer_Wheel_Sit"])
role("constable", "Walk_Patrol", ["Direct_Traffic", "Baton_Ready_Walk"], ["Salute", "Take_Notes", "Point"])
role("warden", "Walk_Swagger", ["Clipboard_Check_Walk", "Cross_Arms", "Point"], ["Argue", "Hands_Hips", "Radio_Call"])
role("prison_guard", "Walk_Patrol", ["Baton_Ready_Walk", "Flashlight_Sweep_Walk"], ["Handcuff", "Radio_Call", "Shield_Advance"])
role("inmate_lifter", "Walk_Swagger", ["Lift_Barbell", "Bench_Press_Lie"], ["Flex_Pose", "Cross_Arms", "Wipe_Brow"])
role("inmate_mastermind", "Walk_Sneak", ["Dig_Tunnel_Kneel", "Tinker_Small_Sit"], ["Look_Around", "Think", "Dig_Tunnel_Crouch"])
role("prison_doctor", "Walk", ["Medic_Check", "Medic_Bandage"], ["Take_Notes", "Typing_Sit", "Wipe_Brow"])

# --- performers
role("statue_performer", "Walk", ["Statue_Freeze", "Statue_Shift"], ["Bow", "Wave"], idle=["Statue_Freeze"], react=["Startle_Jump"])
role("mime", "Walk_Sneak", ["Mime_Wall", "Mime_Rope", "Mime_Wall_Walk"], ["Bow", "Shrug", "Facepalm"])
role("juggler", "Walk", ["Juggle", "Juggle_Walk"], ["Bow", "Cheer", "Wave_Big"])
role("fire_juggler", "Walk", ["Fire_Juggle", "Juggle"], ["Bow", "Wipe_Brow", "Cheer"])
role("magician", "Walk_Swagger", ["Magic_Card", "Magic_Reveal"], ["Magic_Card_Sit", "Bow", "Wizard_Cast"])
role("balloon_artist", "Walk_Casual", ["Balloon_Twist", "Hand_Over"], ["Balloon_Twist_Sit", "Wave", "Laugh"])
role("puppeteer", "Walk", ["Puppeteer"], ["Bow", "Laugh", "Talk_Animated"])
role("bubble_artist", "Walk_Casual", ["Bubble_Wand", "Bubble_Wand_Walk"], ["Laugh", "Wave", "Bow"])
role("spray_artist", "Walk_Swagger", ["Spray_Paint", "Spray_Paint_Crouch"], ["Think", "Look_Around", "Cross_Arms"])
role("fortune_teller", "Walk_Elderly", ["Fortune_Read_Sit"], ["Beckon", "Think_Sit", "Talk_Calm_Sit"], idle=["Idle_Sit", "Idle"], sit=["Fortune_Read_Sit"])
role("caricaturist", "Walk_Casual", ["Sketch_Sit", "Sketch"], ["Laugh_Sit", "Hand_Over", "Think"], sit=["Sketch_Sit"])
role("costume_hero", "Walk_Swagger", ["Hero_Pose", "Flex_Pose"], ["Selfie", "Wave_Big", "Thumbs_Up"])
role("costume_cowboy", "Walk_Swagger", ["Cowboy_Draw", "Statue_Freeze"], ["Hands_Hips", "Wave", "Bow"])
role("costume_pirate", "Walk_Swagger", ["Lookout_Spyglass", "Sword_Swing"], ["Point", "Laugh", "Hands_Hips"])
role("costume_knight", "Walk_Swagger", ["Sword_Salute", "Sword_Block"], ["Bow_Courtly", "Statue_Freeze"])
role("costume_pharaoh", "Walk", ["Pharaoh_Pose", "Statue_Shift"], ["Bow", "Point"])
role("costume_astronaut", "Astronaut_Bound", ["Astronaut_Bound", "Salute"], ["Wave", "Thumbs_Up", "Point"])
role("costume_wizard", "Walk_Elderly", ["Wizard_Cast", "Wizard_Cast_Walk"], ["Spell_Cast_Walk", "Spell_Cast", "Bow", "Laugh"])
role("costume_cyber", "Walk_Swagger", ["Dance_Robot", "Statue_Shift"], ["Hero_Pose", "Wave"])
role("luchador", "Walk_Swagger", ["Flex_Pose", "Hero_Pose"], ["Cheer", "Point", "Hands_Hips"])
role("kung_fu", "Walk", ["Kung_Fu_Kata", "Kung_Fu_Block"], ["Bow", "Stretch_Hamstring"])
role("mascot", "Walk_Swagger", ["Mascot_Wave", "Mascot_Wave_Walk"], ["Dance_Pop", "Cheer", "Laugh"])
role("ghost_actor", "Float_Hover", ["Ghost_Moan", "Haunt_Reach"], ["Ghost_Moan_Walk", "Haunt_Reach_Walk", "Bow"], react=["Ghost_Moan"])
role("greaser", "Walk_Swagger", ["Cross_Arms", "Dance_Charleston"], ["Thumbs_Up", "Hands_Hips", "Laugh"])
role("disco_diva", "Walk_Swagger", ["Dance_Disco", "Sing_Mic"], ["Dance_Pop", "Wave_Big"])
role("roller_disco", "Roller_Skate", ["Roller_Skate", "Dance_Disco"], ["Wave_Big", "Laugh"])
role("tap_dancer", "Walk_Swagger", ["Tap_Dance"], ["Bow", "Cheer"])
role("breakdancer", "Walk_Swagger", ["Breakdance_Toprock", "Breakdance_Floor"], ["Dance_Boombox", "Cross_Arms", "Cheer"])
role("boombox_dancer", "Walk_Swagger", ["Dance_Boombox", "Dance_Club"], ["Breakdance_Toprock", "Moonwalk"])
role("moonwalker", "Walk_Swagger", ["Moonwalk", "Dance_Pop"], ["Hero_Pose", "Bow"])
role("elvis", "Walk_Swagger", ["Sing_Mic", "Play_Guitar"], ["Dance_Pop", "Bow", "Wave"])
role("one_man_band", "Walk", ["Play_Guitar_Walk", "Play_Guitar"], ["Play_Bucket_Drums_Sit", "Bow"])
role("busker_guitar", "Walk_Casual", ["Play_Guitar_Sit", "Play_Guitar"], ["Sing_Ballad_Sit", "Nod", "Bow"], sit=["Play_Guitar_Sit"])
role("busker_sax", "Walk_Casual", ["Play_Sax", "Play_Sax_Walk"], ["Play_Sax_Sit", "Bow"])
role("busker_violin", "Walk", ["Play_Violin", "Play_Violin_Walk"], ["Play_Violin_Sit", "Bow_Courtly"])
role("busker_drums", "Walk_Swagger", ["Play_Bucket_Drums_Sit", "Play_Bucket_Drums_Ground"], ["Wipe_Brow", "Bow"], sit=["Play_Bucket_Drums_Sit"])
role("mariachi", "Walk", ["Play_Trumpet", "Dance_Mariachi"], ["Play_Trumpet_Walk", "Play_Guitar", "Bow"])
role("jester", "Skip", ["Juggle", "Juggle_Walk"], ["Laugh", "Bow", "Dance_Charleston"])
role("minstrel", "Walk", ["Play_Lute", "Play_Lute_Walk"], ["Play_Lute_Sit", "Sing_Ballad", "Bow_Courtly"])
role("herald", "March", ["Play_Trumpet_Herald", "Present_Gesture"], ["Bow_Courtly", "Salute"])
role("knight", "March", ["Sword_Swing", "Sword_Block", "Sword_Thrust"], ["Sword_Salute", "Sword_Swing_Walk", "Sword_Block_Walk", "Bow_Courtly"])

# --- music industry
role("band_guitar", "Walk_Swagger", ["Play_Guitar", "Play_Guitar_Walk"], ["Air_Guitar_Kneel", "Play_Guitar_Sit"])
role("band_bass", "Walk_Swagger", ["Play_Bass", "Play_Bass_Walk"], ["Play_Bass_Sit", "Nod"])
role("band_drums", "Walk", ["Play_Drums_Sit"], ["Wipe_Brow_Sit", "Thumbs_Up_Sit"], sit=["Play_Drums_Sit"])
role("band_keys", "Walk", ["Play_Keys", "Play_Keytar", "Play_Keytar_Walk"], ["Play_Keys_Sit", "Nod"])
role("frontman", "Walk_Swagger", ["Sing_Mic", "Sing_Mic_Walk", "Sing_Belt"], ["Rap_Hype", "Wave_Big", "Bow"])
role("band_sax", "Walk_Swagger", ["Play_Sax", "Play_Sax_Walk"], ["Dance_Pop", "Bow"])
role("vocal_harmony", "Walk", ["Harmony_Sway", "Sing_Ballad"], ["Sing_Ballad_Sit", "Clap", "Bow"])
role("idol_dancer", "Walk_Swagger", ["Dance_Kpop_Point", "Dance_Pop"], ["Sing_Mic", "Wave_Big", "Cheer"])
role("rapper", "Walk_Swagger", ["Rap_Flow", "Rap_Flow_Walk", "Rap_Hype"], ["Cross_Arms", "Dance_Club", "Point"])
role("dj", "Walk_Swagger", ["DJ_Scratch", "Headphones_Listen"], ["Rap_Hype", "Nod"])

# --- arenas
role("arena_driver", "Walk_Swagger", ["Steer_Wheel_Sit", "Wave_Big"], ["Thumbs_Up", "Flex_Pose", "Selfie"], sit=["Steer_Wheel_Sit"])
role("flag_marshal", "Walk_Brisk", ["Wave_Flag", "Start_Flag_Drop"], ["Wave_Flag_Walk", "Signal_Wands", "Point"])
role("pyro_tech", "Walk", ["Pyro_Ignite_Kneel", "Pyro_Ignite"], ["Radio_Call", "Cower_Crouch", "Thumbs_Up"])
role("stunt_performer", "Run", ["Flex_Pose", "Hero_Pose"], ["Startle_Jump", "Cheer", "Steer_Wheel_Sit"])
role("referee", "Walk_Brisk", ["Referee_Signal", "Point"], ["Wave_Flag", "Shake_Head"])
role("judge", "Walk", ["Judge_Score_Sit", "Judge_Score"], ["Take_Notes_Sit", "Nod_Sit", "Clap_Sit"], sit=["Judge_Score_Sit"])
role("arena_host", "Walk_Swagger", ["Host_Announce", "Host_Announce_Walk"], ["Point", "Cheer", "Wave_Big"])
role("bot_captain", "Walk_Swagger", ["Remote_Control", "Remote_Control_Sit"], ["Cheer", "Facepalm", "Argue"])
role("pit_engineer", "Walk", ["Wrench_Kneel", "Weld_Kneel", "Tinker_Small"], ["Carry_Box_Walk", "Wipe_Brow", "Scan_Device"])
role("paparazzi", "Run", ["Camera_Shoot", "Camera_Shoot_Walk", "Camera_Shoot_Crouch"], ["Look_Around", "Text_Phone", "Sprint"])
role("gunslinger_ghost", "Float_Hover", ["Cowboy_Draw", "Haunt_Reach"], ["Ghost_Moan", "Pace"], react=["Ghost_Moan"])
role("saloon_singer_ghost", "Float_Hover", ["Sing_Ballad", "Ghost_Moan"], ["Sing_Belt", "Haunt_Reach_Walk"], react=["Ghost_Moan"])
role("prospector_ghost", "Float_Hover", ["Pickaxe", "Ghost_Moan_Walk"], ["Haunt_Reach", "Lantern_Hold_Walk"], react=["Ghost_Moan"])
role("barkeep", "Walk", ["Pour_Drink", "Wipe_Counter"], ["Shake_Cocktail", "Serve_Tray", "Cower"])
role("royal_chef", "Walk_Brisk", ["Cook_Stir", "Chop_Knife"], ["Serve_Tray_Walk", "Bow_Courtly"])

role("citizen", "Walk", ["Talk_Calm", "Eat_Sit", "Reach_Shelf", "Pour_Water_Can"], ["Photo_Take", "Spell_Cast", "Spell_Cast_Walk", "Fishing_Cast", "Fishing_Wait", "Eat", "Eat_Ground", "Wave_Walk", "Wave_Sit"],
     note="The game's own street people and the player (scripts/world/resident.gd): their gestures photo, spell, fish, wave, reach and water map onto these clips.")
COMMON = {"transitions": ["Sit_Down", "Stand_Up", "Kneel_Down", "Kneel_Up", "Crouch_Down", "Crouch_Up", "Lie_Down", "Get_Up", "Sit_Ground", "Ground_Up"],
          "turns": ["Turn_L", "Turn_R", "Walk_Back"],
          "rest": ["Wait_Kneel", "Hunker_Crouch", "Rest_Lie", "Sleep_Lie", "Sleep_Ground", "Idle_Bored_Sit"],
          "seated_social": ["Talk_Animated_Sit", "Point_Sit", "Shake_Head_Sit", "Shrug_Sit", "Facepalm_Sit", "Flinch_Sit", "Wave_Sit"],
          "walking_social": ["Talk_Calm_Walk", "Wave_Walk", "Wave_Big_Walk", "Look_Around_Walk", "Flinch_Walk"]}
ASSIGN = {
    "avalon1928": {"A28_Banker": "banker", "A28_Bellhop": "bellhop", "A28_Boater": "boater", "A28_Cabbie": "cab_driver", "A28_Constable": "constable", "A28_Dockhand": "dockhand",
                   "A28_Flapper": "flapper", "A28_FlowerSeller": "flower_seller", "A28_Iceman": "iceman", "A28_KitchenOwner": "chef", "A28_Mechanic": "mechanic", "A28_Newsboy": "newsboy",
                   "A28_NightEngineer": "rail_engineer", "A28_Postman": "postal", "A28_Ruth": "commuter", "A28_Schoolgirl": "schoolchild", "A28_Traveler": "traveler", "A28_Typesetter": "typesetter"},
    "city_npcs": {"NPC_01_MorningJogger": "jogger", "NPC_02_DogWalker": "dog_walker", "NPC_03_GroceryShopper": "shopper", "NPC_04_FashionShopper": "shopper", "NPC_05_CoffeeCommuter": "commuter",
                  "NPC_06_SkateboardGirl": "skater", "NPC_07_SeniorRetiree": "retiree", "NPC_08_SchoolStudent": "student", "NPC_09_MailCarrier": "postal", "NPC_10_Construction": "construction",
                  "NPC_11_FireOffDuty": "commuter", "NPC_12_ParamedicEMT": "medic", "NPC_13_CrossingGuard": "safety_lead", "NPC_14_ParkRanger": "ranger", "NPC_15_WindowWasher": "window_washer",
                  "NPC_16_StreetSweeper": "sweeper", "NPC_17_SousChef": "chef", "NPC_18_Bartender": "bartender", "NPC_19_Librarian": "librarian", "NPC_20_ArtCurator": "curator",
                  "NPC_21_SushiChef": "sushi_chef", "NPC_22_Florist": "florist", "NPC_23_NewsAnchor": "news_anchor", "NPC_24_MuseumDocent": "guide", "NPC_25_VRDeveloper": "vr_developer",
                  "NPC_26_DronePilot": "drone_pilot", "NPC_27_YogaInstructor": "yoga_instructor", "NPC_28_TennisPlayer": "tennis_player", "NPC_29_SurferDude": "surfer",
                  "NPC_30_GothClubber": "clubber", "NPC_31_JazzLover": "music_fan", "NPC_32_UmbrellaCommuter": "umbrella_commuter"},
    "city_performers": {"Perf_01_CopperLiberty": "statue_performer", "Perf_02_BronzeCowboy": "costume_cowboy", "Perf_03_MarbleGreek": "statue_performer", "Perf_04_Steampunk": "statue_performer",
                        "Perf_05_PirateCaptain": "costume_pirate", "Perf_06_MedievalKnight": "costume_knight", "Perf_07_Pharaoh": "costume_pharaoh", "Perf_08_VictorianGhost": "ghost_actor",
                        "Perf_09_Astronaut": "costume_astronaut", "Perf_10_WizardMerlin": "costume_wizard", "Perf_11_CyberGirl": "costume_cyber", "Perf_12_Luchador": "luchador",
                        "Perf_13_KungFuMonk": "kung_fu", "Perf_14_DinoMascot": "mascot", "Perf_15_50sGreaser": "greaser", "Perf_16_DiscoDiva": "disco_diva", "Perf_17_ClassicMime": "mime",
                        "Perf_18_Puppeteer": "puppeteer", "Perf_19_BalloonTwister": "balloon_artist", "Perf_20_FireJuggler": "fire_juggler", "Perf_21_OneManBand": "one_man_band",
                        "Perf_22_BubbleArtist": "bubble_artist", "Perf_23_FortuneTeller": "fortune_teller", "Perf_24_JesterClown": "jester", "Perf_25_Mariachi": "mariachi",
                        "Perf_26_SaxBusker": "busker_sax", "Perf_27_ViolinVirtuoso": "busker_violin", "Perf_28_BucketDrummer": "busker_drums", "Perf_29_TapDancer": "tap_dancer",
                        "Perf_30_RollerDisco": "roller_disco", "Perf_31_SprayArtist": "spray_artist", "Perf_32_GlamourStar": "disco_diva"},
    "hollywood": {"NPC_Barista": "barista", "NPC_BikeCourier": "courier", "NPC_BusinessExec": "exec", "NPC_FoodVendor": "food_vendor", "NPC_Paparazzi": "paparazzi", "NPC_SkateTeen": "skater",
                  "NPC_TourGuide": "guide", "NPC_Tourist": "tourist", "Perf_Breakdancer": "breakdancer", "Perf_Busker": "busker_guitar", "Perf_Caricaturist": "caricaturist",
                  "Perf_CyberBot": "costume_cyber", "Perf_GalacticKnight": "costume_knight", "Perf_GoldRoman": "statue_performer", "Perf_Juggler": "juggler", "Perf_Magician": "magician",
                  "Perf_PopMoonwalk": "moonwalker", "Perf_RetroElvis": "elvis", "Perf_SilverStatue": "statue_performer", "Perf_SuperheroCap": "costume_hero"},
    "quarry_crew": {"Cast_Crusher_Engineer": "engineer", "Cast_Miner_CapLamp": "miner", "Cast_Miner_TunnelDriller": "driller", "Cast_Quarry_Blaster": "blaster", "Cast_Quarry_ExcavatorOp": "machine_operator",
                    "Cast_Quarry_Foreman": "foreman", "Cast_Quarry_Geologist": "geologist", "Cast_Quarry_HaulDriver": "haul_driver", "Cast_Quarry_SafetyLead": "safety_lead", "Cast_Quarry_Welder": "welder"},
    "emberfall": {"Cast_Emb_BaseMedic": "medic", "Cast_Emb_CaveDiver": "diver", "Cast_Emb_DroneOperator": "drone_pilot", "Cast_Emb_FerryCaptain": "ship_captain", "Cast_Emb_GeothermalEng": "engineer",
                  "Cast_Emb_HeatVolcanologist": "volcanologist", "Cast_Emb_HeliPilot": "pilot", "Cast_Emb_LavaClimber": "climber", "Cast_Emb_Seismologist": "seismologist", "Cast_Emb_SummitRanger": "ranger"},
    "underground": {"Cast_Sub_DiverSalvager": "diver", "Cast_Sub_GuardWatch": "prison_guard", "Cast_Sub_HydroFarmer": "farmer", "Cast_Sub_MarketTrader": "trader", "Cast_Sub_Medic": "medic",
                    "Cast_Sub_PhantomScholar": "scholar_phantom", "Cast_Sub_RailEngineer": "rail_engineer", "Cast_Sub_SignalTech": "signal_tech", "Cast_Sub_TunnelGuide": "mountain_guide",
                    "Entity_PhantomConductor": "phantom_conductor"},
    "observatory": {"Cast_Obs_CableOperator": "cable_operator", "Cast_Obs_ChiefAstronomer": "astronomer", "Cast_Obs_DomeEngineer": "dish_engineer", "Cast_Obs_EMWaveScout": "signal_scout",
                    "Cast_Obs_ExoLinguist": "linguist", "Cast_Obs_MountainGuide": "mountain_guide", "Cast_Obs_NightObserver": "observer", "Cast_Obs_RadioAnalyst": "radio_analyst",
                    "Cast_Obs_SatelliteSpecialist": "dish_engineer", "Cast_Obs_SignalInvestigator": "signal_scout", "Cast_Obs_SpectrumTech": "analyst", "Cast_Obs_StarGazerVIP": "vip_stargazer"},
    "monster_trucks": {"Cast_Chief_Mechanic": "mechanic", "Cast_Driver_Goliath": "arena_driver", "Cast_Driver_Muddog": "arena_driver", "Cast_Driver_Rico": "arena_driver", "Cast_Driver_Vega": "arena_driver",
                       "Cast_Flag_Marshal": "flag_marshal", "Cast_Pyro_Tech": "pyro_tech", "Cast_Stunt_Maya": "stunt_performer", "Cast_Superfan_Sam": "superfan", "Cast_Track_Referee": "referee"},
    "rappers": {"Rapper_01_KingGold": "rapper", "Rapper_02_AlleyFlow": "rapper", "Rapper_03_CyberBarz": "rapper", "Rapper_04_OldSchoolDJ": "dj", "Rapper_05_FrostBite": "rapper",
                "Rapper_06_WestCoast": "rapper", "Rapper_07_VarsityKid": "rapper", "Rapper_08_DrillShade": "rapper", "Rapper_09_JazzHop": "rapper", "Rapper_10_DiamondQueen": "rapper"},
    "reclamation": {"Cast_Rec_AutoMechanic": "mechanic", "Cast_Rec_BulldozerOp": "machine_operator", "Cast_Rec_ConveyorSorter": "sorter", "Cast_Rec_CraneOperator": "machine_operator",
                    "Cast_Rec_DepotDispatcher": "dispatcher", "Cast_Rec_DrainageDiver": "diver", "Cast_Rec_GarbageDriver": "garbage_collector", "Cast_Rec_HazmatTech": "hazmat",
                    "Cast_Rec_PlantEngineer": "engineer", "Cast_Rec_ScrapSalvager": "salvager"},
    "castle": {"Cast_Banquet_Minstrel": "minstrel", "Cast_Court_Jester": "jester", "Cast_Hotel_Bellhop": "bellhop", "Cast_Hotel_Concierge": "concierge", "Cast_Knight_Black": "knight",
               "Cast_Knight_Silver": "knight", "Cast_Royal_Chef": "royal_chef", "Cast_Tournament_Herald": "herald", "Cast_VIP_Duchess": "vip_guest", "Cast_VIP_Lord": "vip_guest"},
    "robot_arena": {"Cast_Arena_Host": "arena_host", "Cast_Capt_Cobalt": "bot_captain", "Cast_Capt_Flipper": "bot_captain", "Cast_Capt_Inferno": "bot_captain", "Cast_Capt_SawJaw": "bot_captain",
                    "Cast_Capt_Wrecker": "bot_captain", "Cast_Lead_Judge": "judge", "Cast_League_Ref": "referee", "Cast_Pit_Engineer": "pit_engineer", "Cast_Safety_Tech": "safety_lead"},
    "underground_shops": {"Cast_Perf_BoomboxDancer": "boombox_dancer", "Cast_Perf_ChromeStatue": "statue_performer", "Cast_Perf_FireJuggler": "fire_juggler", "Cast_Perf_SaxBusker": "busker_sax",
                          "Cast_Perf_StreetMagician": "magician", "Cast_Secret_CyberFixer": "fixer", "Cast_Secret_MasterForger": "forger", "Cast_Secret_SpeakeasyBoss": "boss",
                          "Cast_Shop_Clockmaker": "clockmaker", "Cast_Shop_NoodleChef": "noodle_chef", "Cast_Tenant_Artist": "artist", "Cast_Tenant_Courier": "courier"},
}
# kits whose names need the real list
people = json.loads((ROOT / "data/cast/kit_people.json").read_text(encoding="utf-8"))["kits"]
police = {"BombTech": "bomb_tech", "Chief": "commander", "Cpt_Harbor": "commander", "Cpt_Precinct": "commander", "CSI": "csi", "Det_ColdCase": "detective", "Det_Homicide": "detective",
          "Det_Lead": "detective", "Det_Undercover": "undercover", "Det_Vice": "undercover", "Dispatcher": "dispatcher", "FBI_Agent": "federal_agent", "FBI_AgentB": "federal_agent",
          "FBI_Analyst": "analyst", "FBI_Director": "commander", "FBI_Raid": "tactical", "FBI_Tactical": "tactical", "K9_Handler": "k9_handler", "Lt_Field": "patrol_officer",
          "Lt_Watch": "desk_officer", "Riot": "riot_officer", "Sgt_Desk": "desk_officer", "Sgt_Patrol": "patrol_officer", "State_Moto": "motorcycle_officer",
          "State_Sergeant": "traffic_trooper", "State_Trooper": "traffic_trooper", "State_TrooperB": "traffic_trooper", "Swat_Breacher": "breacher", "Swat_Leader": "commander",
          "Swat_Marksman": "marksman", "Swat_Medic": "tactical_medic", "Swat_Rifle": "tactical", "Swat_Shield": "shield_officer"}
ASSIGN["police"] = {n: police[n.removeprefix("PF_")] for n in people["police"]}
bands = {"Dancer": "idol_dancer", "Leader": "idol_dancer", "Sub": "idol_dancer", "Vocal": "frontman", "Bass": "band_bass", "Drums": "band_drums", "Frontman": "frontman", "Guitar": "band_guitar",
         "Harmony1": "vocal_harmony", "Harmony2": "vocal_harmony", "Lead": "frontman", "Keytar": "band_keys", "Sax": "band_sax", "Center": "idol_dancer", "Maknae": "idol_dancer",
         "Rapper": "rapper", "Visual": "idol_dancer", "Baritone": "vocal_harmony", "Tenor": "vocal_harmony"}
ASSIGN["bands"] = {n: bands[n.split("_", 1)[1]] for n in people["bands"]}
ghost = {"Banshee": "saloon_singer_ghost", "Outlaw": "gunslinger_ghost", "Prospector": "prospector_ghost", "Railroad": "phantom_conductor", "Saloon": "barkeep", "Spectral": "gunslinger_ghost"}
prison = {"Inmate_Tunnel": "inmate_mastermind", "Inmate_Yard": "inmate_lifter", "K9": "k9_handler", "Prison_Doctor": "prison_doctor", "Riot": "riot_officer", "Warden": "warden"}


def pick(table, name):
    for k, v in table.items():
        if k in name:
            return v
    raise SystemExit("no role for " + name)


ASSIGN["ghost_town"] = {n: pick(ghost, n) for n in people["ghost_town"]}
ASSIGN["prison"] = {n: pick(prison, n) for n in people["prison"]}

problems = []
for kit, names in people.items():
    for n in names:
        if n not in ASSIGN.get(kit, {}):
            problems.append(f"unassigned {kit}/{n}")
for kit, m in ASSIGN.items():
    for n, r in m.items():
        if n not in people.get(kit, []):
            problems.append(f"unknown person {kit}/{n}")
        if r not in R:
            problems.append(f"unknown role {r}")
_lib = json.loads((ROOT / "data/animation/humanoid_clips.json").read_text(encoding="utf-8"))
# player-only moves (jumps, landings, parkour, rides) are played by scripts/world/rig/player_motion.gd
clips = {c for c in _lib["clips"] if _lib["meta"].get(c, {}).get("layer") != "player"}
used = set()
for group in COMMON.values():
    for c in group:
        used.add(c)
        if c not in clips:
            problems.append(f"common: no clip {c}")
for rn, r in R.items():
    for k in ("gait", "work", "alt", "idle", "social", "react", "sit"):
        for c in ([r[k]] if isinstance(r.get(k), str) else r.get(k, [])):
            used.add(c)
            if c not in clips:
                problems.append(f"{rn}.{k}: no clip {c}")
if problems:
    raise SystemExit("\n".join(problems[:40]))
print("unused clips:", len(clips - used), sorted(clips - used)[:400])
doc = {"notes": ["Which clips each kind of person plays (data/animation/humanoid_clips.json), and the role of every imported cast-kit person.",
                 "gait = how they walk; work = their job or activity loops; alt = occasional variations; idle/social/react = standing about, talking, startled; sit = seated versions."],
       "common": COMMON, "roles": R, "people": ASSIGN}
(ROOT / "data/animation/cast_roles.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(R), "roles,", sum(len(v) for v in ASSIGN.values()), "people")
