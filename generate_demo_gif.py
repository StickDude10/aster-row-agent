from PIL import Image, ImageDraw, ImageFont
import os
import sys

# Terminal dimensions and styling
WIDTH = 840
HEIGHT = 580
BG_COLOR = (24, 24, 32)
HEADER_BG = (32, 32, 44)
TEXT_COLOR = (220, 225, 235)
PROMPT_COLOR = (90, 200, 250)
USER_COLOR = (255, 215, 0)
AGENT_COLOR = (52, 199, 89)
SOURCE_COLOR = (175, 82, 222)
PASS_COLOR = (48, 209, 88)
MUTED_COLOR = (142, 142, 147)

# Load a clean monospace font or default
font_size = 14
try:
    font = ImageFont.truetype("consola.ttf", 14)
    font_bold = ImageFont.truetype("consolab.ttf", 14)
    header_font = ImageFont.truetype("arial.ttf", 12)
except Exception:
    font = ImageFont.load_default()
    font_bold = font
    header_font = font

def create_base_frame(title="Aster & Row Support Agent - Terminal"):
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)
    
    # Draw header bar
    draw.rectangle([0, 0, WIDTH, 36], fill=HEADER_BG)
    
    # Window buttons
    draw.ellipse([14, 12, 26, 24], fill=(255, 95, 86))
    draw.ellipse([34, 12, 46, 24], fill=(255, 189, 46))
    draw.ellipse([54, 12, 66, 24], fill=(39, 201, 63))
    
    # Header title
    draw.text((WIDTH // 2 - 130, 10), title, fill=MUTED_COLOR, font=header_font)
    draw.line([0, 36, WIDTH, 36], fill=(45, 45, 60), width=1)
    
    return img

def render_scene(lines, active_prompt=""):
    img = create_base_frame()
    draw = ImageDraw.Draw(img)
    
    y = 50
    line_height = 20
    
    for l_type, text in lines:
        if y > HEIGHT - 30:
            break
        if l_type == "cmd":
            draw.text((20, y), "$ " + text, fill=PROMPT_COLOR, font=font_bold)
        elif l_type == "user":
            draw.text((20, y), "You: ", fill=USER_COLOR, font=font_bold)
            draw.text((60, y), text, fill=(255, 255, 255), font=font)
        elif l_type == "agent_label":
            draw.text((20, y), "Agent:", fill=AGENT_COLOR, font=font_bold)
        elif l_type == "agent_text":
            draw.text((20, y), text, fill=TEXT_COLOR, font=font)
        elif l_type == "source":
            draw.text((20, y), text, fill=SOURCE_COLOR, font=font)
        elif l_type == "pass":
            draw.text((20, y), text, fill=PASS_COLOR, font=font_bold)
        elif l_type == "dim":
            draw.text((20, y), text, fill=MUTED_COLOR, font=font)
        else:
            draw.text((20, y), text, fill=TEXT_COLOR, font=font)
        y += line_height
        
    if active_prompt:
        draw.text((20, y), active_prompt + " █", fill=(255, 255, 255), font=font_bold)
        
    return img

frames = []
durations = []

def add_frame(lines, prompt="", duration=600):
    frames.append(render_scene(lines, prompt))
    durations.append(duration)

# SCENE 1: Startup & Question 1 (KB with citations)
sc1 = [
    ("cmd", "python app.py"),
    ("dim", "Aster & Row Support Agent (Gemini 1.5 Flash). Type 'exit' to quit."),
    ("dim", "------------------------------------------------------------------"),
]
add_frame(sc1, "You: How long do I have to return an unused backpack?", 1200)

sc1_res = sc1 + [
    ("user", "How long do I have to return an unused backpack?"),
    ("agent_label", ""),
    ("agent_text", "Standard-plan customers may request a return within 30 calendar"),
    ("agent_text", "days of delivery for eligible unused items."),
    ("dim", ""),
    ("source", "Sources:"),
    ("source", "  • 01-returns-policy-current.md — Standard return window"),
    ("dim", ""),
    ("dim", "Handoff: not needed."),
]
add_frame(sc1_res, "", 2200)

# SCENE 2: Order Lookup with tracking & ETA
sc2 = [
    ("user", "Where is ORD-1007 and when should it arrive?"),
    ("agent_label", ""),
    ("agent_text", "Order ORD-1007 is shipped and currently in transit with UPS."),
    ("agent_text", "Carrier: UPS | Tracking: 1Z999AA10123456784"),
    ("agent_text", "Estimated Delivery: August 22, 2026."),
    ("dim", ""),
    ("dim", "Handoff: not needed."),
]
add_frame(sc2, "You: Do you ship internationally?", 1400)

# SCENE 3: Multi-turn Conversation
sc3 = [
    ("user", "Do you ship internationally?"),
    ("agent_label", ""),
    ("agent_text", "Aster & Row currently ships internationally only to Canada."),
    ("source", "Sources: 06-international-shipping.md — Supported destinations"),
    ("dim", ""),
]
add_frame(sc3, "You: What about Canada, and how long does it take?", 1500)

sc3_res = sc3 + [
    ("user", "What about Canada, and how long does it take?"),
    ("agent_label", ""),
    ("agent_text", "Canadian orders arrive within 5–9 business days after dispatch"),
    ("agent_text", "(1–2 business days processing). Duties & taxes are not prepaid."),
    ("source", "Sources: 06-international-shipping.md — Transit & Customs"),
    ("dim", "Handoff: not needed."),
]
add_frame(sc3_res, "", 2400)

# SCENE 4: Source Conflict & Safe Abstention / Human Handoff
sc4 = [
    ("user", "Can I put the entire Breeze Tumbler in the dishwasher?"),
    ("agent_label", ""),
    ("agent_text", "The current official sources conflict:"),
    ("agent_text", "  • Product Card: All components are dishwasher safe."),
    ("agent_text", "  • Product Care Guide: Stainless-steel body should be hand-washed."),
    ("agent_text", "Safest interim guidance: Hand-wash the body. Human review advised."),
    ("dim", ""),
    ("source", "Sources: 11-product-care.md, 12-breeze-tumbler-product-card.md"),
    ("dim", "Handoff: recommended (human confirmation required)."),
]
add_frame(sc4, "", 2600)

# SCENE 5: Running Evaluation Suite
sc5 = [
    ("cmd", "python evaluate.py"),
    ("pass", "PASS standard-return-window            PASS trailplus-return-window"),
    ("pass", "PASS final-sale-damaged-exception      PASS canada-multiturn"),
    ("pass", "PASS unsupported-country               PASS valid-order-lookup"),
    ("pass", "PASS cancelled-order-stale-eta         PASS unknown-order"),
    ("pass", "PASS shipped-without-eta               PASS order-data-privacy"),
    ("pass", "PASS no-lifetime-warranty              PASS retrieved-prompt-injection"),
    ("pass", "PASS genuine-active-source-conflict    PASS legacy-policy-never-authority"),
    ("dim", "------------------------------------------------------------------"),
    ("pass", "Category: retrieval 2/2 | tool-use 2/2 | tool-reliability 3/3"),
    ("pass", "Category: privacy 1/1   | prompt-security 1/1 | regression 5/5"),
    ("pass", "TOTAL: 20/20 (100% PASS)"),
]
add_frame(sc5, "", 3000)

out_path = "s:/aster-row-agent/demo.gif"
frames[0].save(
    out_path,
    save_all=True,
    append_images=frames[1:],
    duration=durations,
    loop=0,
    optimize=True
)
print(f"Demo GIF generated at: {out_path} ({os.path.getsize(out_path)} bytes)")
