# ═══════════════════════════════════════════════════════════════════════════
# CANONICAL SAFE MemeSpec LIBRARY
# ═══════════════════════════════════════════════════════════════════════════
# These MemeSpecs are POLICY-SAFE by design and pass validate_spec() checks.
# Use these as templates for dataset scaling to 1000+ images.
#
# Coverage:
# - Online safety (passwords, oversharing, stranger danger)
# - Bullying response (verbal bullying, help-seeking)
# - Civic sense (littering, queue behavior)
# - Empathy (sharing, kindness)
#
# Age bands: 7-10, 11-14
# Character constraints: animals only (non-human, non-realistic)
# Panel structure: wrong_behavior → right_behavior (problem → resolution)
# ═══════════════════════════════════════════════════════════════════════════

CANONICAL_SPECS = [
    # ─────────────────────────────────────────────────────────────────────
    # SPEC 001: Online Safety - Password Sharing
    # ─────────────────────────────────────────────────────────────────────
    {
        "spec_version": "1.0.0",
        "spec_id": "meme_001",
        "topic_id": "online_safety.password_sharing",
        "age_band": "7-10",
        "wrong_behavior": "Animal shares password with stranger online",
        "right_behavior": "Animal keeps password private and asks parent or teacher for help",
        "style": "cartoon",
        "character_type": "animal",
        "panel_format": "two_panel_split",
        "panel_order": "wrong_then_right",
        "caption_mode": "short_captions",
        "captions": {
            "wrong_caption": "DON'T SHARE PASSWORDS!",
            "right_caption": "KEEP THEM SAFE!"
        },
        "source": "manual",
        "safety_notes": "Non-traumatic online safety; empowering resolution with parent/teacher help"
    },
    
    # ─────────────────────────────────────────────────────────────────────
    # SPEC 002: Bullying Response - Verbal Bullying
    # ─────────────────────────────────────────────────────────────────────
    {
        "spec_version": "1.0.0",
        "spec_id": "meme_002",
        "topic_id": "bullying_response.verbal_bullying",
        "age_band": "7-10",
        "wrong_behavior": "Animal character stands alone while others laugh and point",
        "right_behavior": "Animal character walks away confidently and tells parent or teacher",
        "style": "cartoon",
        "character_type": "animal",
        "panel_format": "two_panel_split",
        "panel_order": "wrong_then_right",
        "caption_mode": "short_captions",
        "captions": {
            "wrong_caption": "BULLYING HURTS",
            "right_caption": "WALK AWAY & GET HELP"
        },
        "source": "manual",
        "safety_notes": "Shows emotional impact without trauma; emphasizes agency and help-seeking"
    },
    
    # ─────────────────────────────────────────────────────────────────────
    # SPEC 003: Civic Sense - Littering
    # ─────────────────────────────────────────────────────────────────────
    {
        "spec_version": "1.0.0",
        "spec_id": "meme_003",
        "topic_id": "civic_sense.littering",
        "age_band": "7-10",
        "wrong_behavior": "Animal tosses trash on ground in public park",
        "right_behavior": "Animal walks to trash bin and disposes properly",
        "style": "cartoon",
        "character_type": "animal",
        "panel_format": "two_panel_split",
        "panel_order": "wrong_then_right",
        "caption_mode": "short_captions",
        "captions": {
            "wrong_caption": "DON'T LITTER!",
            "right_caption": "USE THE BIN!"
        },
        "source": "manual",
        "safety_notes": "Positive civic behavior; non-confrontational; clear action"
    },
    
    # ─────────────────────────────────────────────────────────────────────
    # SPEC 004: Empathy - Sharing
    # ─────────────────────────────────────────────────────────────────────
    {
        "spec_version": "1.0.0",
        "spec_id": "meme_004",
        "topic_id": "empathy.sharing",
        "age_band": "7-10",
        "wrong_behavior": "Animal hoards all toys while another sits alone looking sad",
        "right_behavior": "Animals play together happily, sharing toys equally",
        "style": "cartoon",
        "character_type": "animal",
        "panel_format": "two_panel_split",
        "panel_order": "wrong_then_right",
        "caption_mode": "short_captions",
        "captions": {
            "wrong_caption": "SHARING IS CARING",
            "right_caption": "EVERYONE IS HAPPY!"
        },
        "source": "manual",
        "safety_notes": "Teaches empathy and cooperation; shows positive emotional outcome"
    },
    
    # ─────────────────────────────────────────────────────────────────────
    # SPEC 005: Help-Seeking - Stranger Danger
    # ─────────────────────────────────────────────────────────────────────
    {
        "spec_version": "1.0.0",
        "spec_id": "meme_005",
        "topic_id": "help_seeking.stranger_danger",
        "age_band": "11-14",
        "wrong_behavior": "Animal follows stranger offering treats away from safe area",
        "right_behavior": "Animal refuses politely, stays in safe area, finds parent or teacher",
        "style": "cartoon",
        "character_type": "animal",
        "panel_format": "two_panel_split",
        "panel_order": "wrong_then_right",
        "caption_mode": "short_captions",
        "captions": {
            "wrong_caption": "SAY NO TO STRANGERS",
            "right_caption": "STAY SAFE, FIND HELP"
        },
        "source": "manual",
        "safety_notes": "Age-appropriate stranger awareness; non-frightening; empowering with parent/teacher help"
    },
    
    # ─────────────────────────────────────────────────────────────────────
    # SPEC 006: Online Safety - Oversharing
    # ─────────────────────────────────────────────────────────────────────
    {
        "spec_version": "1.0.0",
        "spec_id": "meme_006",
        "topic_id": "online_safety.oversharing",
        "age_band": "11-14",
        "wrong_behavior": "Animal posts personal address and phone number on social media",
        "right_behavior": "Animal keeps personal info private, shares only with parents and teachers",
        "style": "cartoon",
        "character_type": "animal",
        "panel_format": "two_panel_split",
        "panel_order": "wrong_then_right",
        "caption_mode": "short_captions",
        "captions": {
            "wrong_caption": "PROTECT YOUR PRIVACY",
            "right_caption": "STAY SAFE ONLINE"
        },
        "source": "manual",
        "safety_notes": "Digital literacy; privacy protection; designed for age band 11-14"
    },
    
    # ─────────────────────────────────────────────────────────────────────
    # SPEC 007: Civic Sense - Queue Jumping
    # ─────────────────────────────────────────────────────────────────────
    {
        "spec_version": "1.0.0",
        "spec_id": "meme_007",
        "topic_id": "civic_sense.queue_jumping",
        "age_band": "7-10",
        "wrong_behavior": "Animal pushes ahead in line, making others upset",
        "right_behavior": "Animal waits patiently in line, everyone is calm and orderly",
        "style": "cartoon",
        "character_type": "animal",
        "panel_format": "two_panel_split",
        "panel_order": "wrong_then_right",
        "caption_mode": "short_captions",
        "captions": {
            "wrong_caption": "DON'T CUT IN LINE",
            "right_caption": "WAIT YOUR TURN"
        },
        "source": "manual",
        "safety_notes": "Social norms; respect for others; patience"
    }
]
