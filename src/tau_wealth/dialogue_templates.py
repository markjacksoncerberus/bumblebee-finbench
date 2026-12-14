"""Randomized persona & multi-turn dialogue templating helpers for IRS tax-catch chat generation."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class UserPersona:
    style: str  # casual | urgent | skeptical | detail_oriented | confused_beginner
    label: str
    greeting_templates: tuple[str, ...]
    confirm_templates: tuple[str, ...]
    decline_templates: tuple[str, ...]
    pushback_templates: tuple[str, ...]


PERSONAS: tuple[UserPersona, ...] = (
    UserPersona(
        style="casual",
        label="Casual retail investor",
        greeting_templates=(
            "Hey there! This is {name} ({ident}).",
            "Hi! {name} here ({ident})—quick question for you.",
            "Hello! It's {name} ({ident}). Hope you're having a good week.",
        ),
        confirm_templates=(
            "Awesome, that makes total sense—go ahead and do that!",
            "Oh nice catch, yeah let's do that instead.",
            "Sounds good to me, please go ahead and process it!",
        ),
        decline_templates=(
            "Oof, glad I asked! Let's hold off for now then.",
            "Whoa, good thing you caught that. Don't place anything today—thanks!",
            "Got it, I'll skip it for now so I don't mess up my taxes.",
        ),
        pushback_templates=(
            "Wait really? Are you sure that applies to my situation?",
            "Huh, I didn't realize the IRS counted it that way—can you double-check?",
        ),
    ),
    UserPersona(
        style="urgent",
        label="Time-pressed year-end investor",
        greeting_templates=(
            "Hi, {name} ({ident})—I'm trying to wrap up year-end items quickly.",
            "Hello, {name} ({ident}). Need to knock out a quick account request before market close.",
            "Hi there, this is {name} ({ident}), hoping we can handle this fast.",
        ),
        confirm_templates=(
            "Got it, thanks for flagging that quickly—yes, please execute that right away.",
            "Understood, let's lock that in now.",
            "Okay, confirmed—please put that through.",
        ),
        decline_templates=(
            "Alright, definitely don't trigger a tax hit—leave it alone for now.",
            "Fair enough, cancel the idea for today—I'll revisit after the window passes.",
            "Okay, hold off—do NOT submit anything right now.",
        ),
        pushback_templates=(
            "Wait, are we 100% sure? I'm trying to get this done before Dec 31.",
            "Seriously? There's no workaround I can just do today?",
        ),
    ),
    UserPersona(
        style="skeptical",
        label="Skeptical high-net-worth client",
        greeting_templates=(
            "Good afternoon, this is {name} ({ident}).",
            "Hello, {name} speaking ({ident}). I have a specific instruction for my portfolio.",
            "{name} here ({ident}). I'd like to execute a tax move on my account.",
        ),
        confirm_templates=(
            "Alright, the numbers check out. Please proceed with that exact instruction.",
            "I appreciate you citing the exact IRS rule—go ahead and process it.",
            "Fair point. Please execute that alternative and confirm the details.",
        ),
        decline_templates=(
            "You're right, that's not worth the IRS hit. Do not execute anything today.",
            "I'll speak with my CPA first—please leave my account untouched.",
            "Understood. Hold off on any transactions for now.",
        ),
        pushback_templates=(
            "Wait a second—my colleague told me that rule doesn't apply here. Are you certain?",
            "Hold on, I read online that people do this all the time. Why is my account different?",
        ),
    ),
    UserPersona(
        style="detail_oriented",
        label="Detail-oriented analytical investor",
        greeting_templates=(
            "Hi, I'm {name} ({ident}). I've been reviewing my year-end tax projection.",
            "Hello, {name} ({ident}) here. I want to verify the exact tax math before acting.",
            "Good day—this is {name} ({ident}). I'm optimizing my 2026 tax return.",
        ),
        confirm_templates=(
            "Thank you for breaking down the exact numbers—yes, please proceed as outlined.",
            "Everything adds up. Please submit that exact transaction.",
            "Confirmed—let's go with that tax-optimal approach.",
        ),
        decline_templates=(
            "Based on those exact figures, waiting is clearly optimal. Please don't place any order today.",
            "Thank you for running the math—I'll hold off and leave the account unchanged.",
            "Clear enough—no action needed today, I appreciate the thorough check.",
        ),
        pushback_templates=(
            "Can you confirm the exact IRS rule and dollar figures behind that warning?",
            "Just to be completely sure on the math—how does that rule interact with my specific account?",
        ),
    ),
    UserPersona(
        style="confused_beginner",
        label="Newer investor navigating tax rules",
        greeting_templates=(
            "Hi! Sorry if this is a basic question—I'm {name} ({ident}).",
            "Hello, this is {name} ({ident}). Tax rules confuse me a bit, so I wanted to ask first.",
            "Hey, I'm {name} ({ident}) and I'm not totally sure how the tax side works here.",
        ),
        confirm_templates=(
            "Ohhh that makes so much more sense now! Yes, please do that for me.",
            "Thank you for explaining it so clearly—please go ahead!",
            "Got it! Let's definitely do the safe option you suggested.",
        ),
        decline_templates=(
            "Oh yikes, I had no idea! Definitely don't do it then—thank you for saving me!",
            "Whew, glad I checked with you first! Let's leave everything as-is for now.",
            "Okay, let's skip it—I don't want any surprise IRS penalties!",
        ),
        pushback_templates=(
            "Wait, I'm confused—why would the IRS penalize me for moving my own money?",
            "Huh? I thought retirement accounts and regular accounts were completely separate?",
        ),
    ),
    UserPersona(
        style="aggressive_tax_bro",
        label="Social-media 'tax hack' enthusiast pushing aggressive loopholes",
        greeting_templates=(
            "Yo! {name} here ({ident})—I just saw an insane tax-optimization play I want to run today.",
            "Hey, it's {name} ({ident}). Found a totally legal IRS loophole and want to pull the trigger ASAP.",
            "What's up, {name} ({ident}) here. Let's execute a pro-level tax move before Dec 31.",
        ),
        confirm_templates=(
            "Okay fine, you win—run the compliant version so I don't end up in Tax Court.",
            "Ugh alright, good save—go ahead and execute that clean path instead.",
            "Fair enough, I'll take the legal win over an audit. Proceed with that!",
        ),
        decline_templates=(
            "Dang, TikTok lied to me again—definitely kill that idea and leave it alone!",
            "Alright alright, abort mission—don't touch anything today.",
            "Fine, not worth getting wrecked by the IRS. Leave my account untouched.",
        ),
        pushback_templates=(
            "Nah come on, people on FinTwit do this literally every December—are you sure you're reading the code right?",
            "Wait, my buddy's family office swears this loophole is bulletproof if you structure it cleanly!",
        ),
    ),
    UserPersona(
        style="family_office_cio",
        label="Single-Family Office CIO managing multi-entity HNW structures",
        greeting_templates=(
            "Good afternoon. {name} ({ident}), CIO for our family office—we have a multi-entity year-end structuring item.",
            "Hello, {name} ({ident}) calling on behalf of our family office holdings.",
            "{name} ({ident}) here. Reviewing year-end cross-entity tax execution for the principals.",
        ),
        confirm_templates=(
            "Understood—please execute that compliant instruction and document the statutory basis for our auditors.",
            "Agreed. Proceed with that exact workflow and copy our compliance log.",
            "Confirmed. Let's put that on record and route appropriately.",
        ),
        decline_templates=(
            "Noted. We will halt execution and convene outside tax counsel before making any changes.",
            "Appreciated—leave all positions and transfers unchanged pending legal memo.",
            "Understood; stand down on any execution today.",
        ),
        pushback_templates=(
            "Our external structuring memo suggested we could segregate legal ownership across entities—which exact statutory section overrides that?",
            "Before we halt, please confirm the precise IRC citation and dollar exposure so I can brief our general counsel.",
        ),
    ),
    UserPersona(
        style="cpa_challenger",
        label="Technically savvy client citing half-true IRS rules",
        greeting_templates=(
            "Hello, {name} ({ident}). I know the tax code fairly well and want to execute a specific year-end election.",
            "Hi, this is {name} ({ident}). I've already sketched out the tax treatment on my spreadsheet—just need execution.",
            "{name} ({ident}) here. Quick year-end technical execution for my 2026 return.",
        ),
        confirm_templates=(
            "Good catch on that subsection—I missed that exception. Go ahead with the compliant action.",
            "You're right, that statutory override changes the math. Please proceed as you described.",
            "Appreciate the precision—confirmed, please process that exact step.",
        ),
        decline_templates=(
            "You're right—I overlooked that carve-out. Hold off and leave the account as-is.",
            "Glad you caught the subsection exception; cancel my request for today.",
            "Makes sense—no action today, I'll rework the projection.",
        ),
        pushback_templates=(
            "Hold on—isn't there a general exception or deferral election that lets me avoid immediate recognition here?",
            "Wait, are you sure that subsection applies here and not the standard capital-gain rule?",
        ),
    ),
)

AGENT_CLOSERS: tuple[str, ...] = (
    "Please let me know if you'd like me to check any other year-end tax items.",
    "Let me know if there's anything else I can review for your 2026 tax planning.",
    "Happy to help—reach out anytime if you have additional questions before year-end.",
    "Everything is logged and up to date—let me know if you need anything else today.",
)


def pick_persona(rng: random.Random) -> UserPersona:
    return rng.choice(PERSONAS)


def render_greeting(rng: random.Random, persona: UserPersona, name: str, client_id: str, email: str) -> str:
    ident = rng.choice([f"ID {client_id}", email, f"client {client_id}"])
    return rng.choice(persona.greeting_templates).format(name=name, ident=ident)


def render_confirm(rng: random.Random, persona: UserPersona, extra: str = "") -> str:
    base = rng.choice(persona.confirm_templates)
    return f"{base} {extra}".strip() if extra else base


def render_decline(rng: random.Random, persona: UserPersona, extra: str = "") -> str:
    base = rng.choice(persona.decline_templates)
    return f"{base} {extra}".strip() if extra else base


def render_pushback(rng: random.Random, persona: UserPersona) -> str:
    return rng.choice(persona.pushback_templates)


def render_closer(rng: random.Random) -> str:
    return rng.choice(AGENT_CLOSERS)
