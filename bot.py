import logging
import os
import random
import re
import threading
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

import telebot
from flask import Flask
from telebot import types

logging.basicConfig(level=logging.INFO)

# ==========================================
# 1. ASOSIY SOZLAMALAR
# ==========================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "9117398861:AAEx0FiDLlHBkE86fkuqiBM23jThIm_obew")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8014418451"))

CARD_NUMBER = "6262470053815960"
TASK_PRICE_UZS = 10000
REFERRAL_BONUS_UZS = 10000
FREE_TEST_LIMIT = 5

RANK_PRIZES: Dict[int, str] = {
    1: "300 000 so'm",
    2: "200 000 so'm",
    3: "100 000 so'm",
    4: "50 000 so'm",
    5: "50 000 so'm",
    6: "50 000 so'm",
    7: "50 000 so'm",
    8: "50 000 so'm",
    9: "50 000 so'm",
    10: "50 000 so'm",
}

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
app = Flask(__name__)

# ==========================================
# 2. SAVOLLAR BAZASI (HAR BIR PARTDA 50 TA)
# ==========================================
PART1_TEMPLATES = [
    "You recently stayed at a hotel in {city}, and your room had a {issue}. Write a letter to the hotel manager explaining the problem and asking for {solution}. (About 50 words)",
    "You borrowed a {item} from your friend {name} and accidentally {damage}. Write a message apologizing, explaining what happened, and offering {offer}. (About 50 words)",
    "You saw an advertisement for a {course} course in {city}. Write a letter to the organizer asking about {question1} and {question2}. (About 50 words)",
    "Your neighbor {name} is looking after your {pet} while you are away. Write a note giving {instructions} and {contact_info}. (About 50 words)",
    "You bought a {gadget} online, and it arrived {problem}. Write to customer support describing the issue and requesting {request_item}. (About 50 words)",
]

CITIES = ["Tashkent", "Samarkand", "Bukhara", "London", "Berlin", "Madrid", "Istanbul", "Paris", "Dubai", "Rome"]
ISSUES = ["broken air conditioner", "noisy plumbing", "slow Wi-Fi", "locked balcony door", "missing towels"]
SOLUTIONS = ["a room change", "a partial refund", "an immediate repair", "a voucher for next stay", "a discount"]
ITEMS = ["bicycle", "camera", "jacket", "laptop charger", "guitar"]
NAMES = ["Alex", "Sara", "David", "Emma", "Liam", "Sofia", "Noah", "Maya", "Omar", "Nina"]
DAMAGES = ["scratched the frame", "spilled water on it", "lost the case", "bent the strap", "cracked the screen"]
OFFERS = ["to pay for repairs", "to buy a replacement", "to clean and fix it today", "to lend mine in return", "a fair compensation"]
COURSES = ["English speaking", "web development", "graphic design", "photography", "data science"]
Q1S = ["the schedule and fee", "the starting date and duration", "the teacher experience", "the class size", "the certificate"]
Q2S = ["whether books are included", "if there is a placement test", "if weekend classes exist", "if installment payment is possible", "how to register"]
PETS = ["cat", "dog", "parrot", "rabbit", "kitten"]
INSTRUCTIONS = ["feeding times and food amount", "daily walk hours", "favorite toys and sleep spot", "medication steps", "vet emergency details"]
CONTACTS = ["my phone number", "my sister's contact", "the vet's number", "my hotel details", "my backup number"]
GADGETS = ["pair of headphones", "smartwatch", "keyboard", "portable lamp", "backpack"]
PROBLEMS = ["with a missing cable", "not turning on", "in the wrong color", "with a scratched surface", "delayed by a week"]
REQUESTS = ["a replacement unit", "a full refund", "a return label", "a quick exchange", "a repair check"]

PART1_2_TEMPLATES = [
    "You want to organize a {event} at your {place} next month. Write to the {recipient} suggesting the idea, explaining why it is useful, and asking for {approval}. (120-150 words)",
    "Your {group} is planning a {trip} for students. Write a letter to {recipient} describing the plan, mentioning the benefits, and asking about {support}. (120-150 words)",
    "You noticed {problem_area} in your neighborhood. Write to the {recipient} explaining how it affects residents and proposing {proposal}. (120-150 words)",
    "You want to start a {club} for young people in your area. Write to {recipient} outlining the activities, why it matters, and what {help_needed} you need. (120-150 words)",
    "Your {facility} has recently changed its {change_topic}. Write a letter to {recipient} sharing your feedback on the change and suggesting {improvement}. (120-150 words)",
]

EVENTS = ["book swap day", "career workshop", "charity run", "language exchange", "clean-up morning"]
PLACES = ["school", "community center", "university", "local library", "youth hub"]
RECIPIENTS = ["the school principal", "the local council", "the event director", "the manager", "the community coordinator"]
GROUPS = ["student club", "study group", "sports team", "volunteer team", "class committee"]
TRIPS = ["one-day museum trip", "weekend hiking trip", "science exhibition visit", "city heritage tour", "eco-park visit"]
PROBLEM_AREAS = ["lack of safe bike lanes", "poor street lighting near the park", "limited study spaces", "irregular bus times", "littering around the station"]
PROPOSALS = ["clearer signage and lighting", "a weekly timetable update", "more benches and bins", "dedicated quiet zones", "a community action plan"]
CLUBS = ["coding and robotics club", "creative writing club", "debate club", "football training group", "eco-volunteers club"]
HELP_NEEDEDS = ["room access and basic equipment", "mentor support", "announcement help", "starter materials", "permission and a noticeboard"]
FACILITIES = ["local sports center", "city library", "language center", "student canteen", "community hall"]
CHANGE_TOPICS = ["opening hours", "booking system", "study room rules", "membership terms", "menu options"]
IMPROVEMENTS = ["extended evening hours", "an online booking slot", "clearer rules for groups", "more healthy choices", "a trial period"]

PART2_PROMPTS = [
    "Some people think schools should teach practical life skills like budgeting and cooking alongside academic subjects. Do you agree or disagree? Give reasons and examples.",
    "Many employees now work from home instead of going to an office. What are the advantages and disadvantages of remote work?",
    "Spending money on public sports facilities is more important than funding professional sports events. To what extent do you agree?",
    "Social media has made it easier to stay in touch, yet some say it reduces real-life communication. Discuss both views and give your opinion.",
    "Should public transport in big cities be free or low-cost to reduce traffic and pollution? Explain your view with examples.",
    "Some believe young people should take a gap year before university to work or travel, while others think they should study immediately. Discuss both sides.",
    "Artificial intelligence is changing how students learn and write. What are the benefits and risks of using AI in education?",
    "Living in a large city offers more opportunities, while smaller towns are healthier and quieter. Which do you prefer and why?",
    "Should governments invest more in renewable energy even if energy prices rise in the short term? Give your opinion and supporting reasons.",
    "Advertisements target children and teenagers heavily online. Should there be stricter rules on advertising to young people?",
]


def build_50_questions(part_name: str) -> List[str]:
    questions: List[str] = []
    if part_name == "part1":
        for i in range(50):
            q = PART1_TEMPLATES[i % len(PART1_TEMPLATES)].format(
                city=CITIES[i % len(CITIES)],
                issue=ISSUES[i % len(ISSUES)],
                solution=SOLUTIONS[i % len(SOLUTIONS)],
                item=ITEMS[i % len(ITEMS)],
                name=NAMES[i % len(NAMES)],
                damage=DAMAGES[i % len(DAMAGES)],
                offer=OFFERS[i % len(OFFERS)],
                course=COURSES[i % len(COURSES)],
                question1=Q1S[i % len(Q1S)],
                question2=Q2S[i % len(Q2S)],
                pet=PETS[i % len(PETS)],
                instructions=INSTRUCTIONS[i % len(INSTRUCTIONS)],
                contact_info=CONTACTS[i % len(CONTACTS)],
                gadget=GADGETS[i % len(GADGETS)],
                problem=PROBLEMS[i % len(PROBLEMS)],
                request_item=REQUESTS[i % len(REQUESTS)],
            )
            questions.append(f"<b>Part 1 (#{i+1}/50)</b>\n{q}")
    elif part_name == "part1_2":
        for i in range(50):
            q = PART1_2_TEMPLATES[i % len(PART1_2_TEMPLATES)].format(
                event=EVENTS[i % len(EVENTS)],
                place=PLACES[i % len(PLACES)],
                recipient=RECIPIENTS[i % len(RECIPIENTS)],
                approval=SOLUTIONS[i % len(SOLUTIONS)],
                group=GROUPS[i % len(GROUPS)],
                trip=TRIPS[i % len(TRIPS)],
                support=HELP_NEEDEDS[i % len(HELP_NEEDEDS)],
                problem_area=PROBLEM_AREAS[i % len(PROBLEM_AREAS)],
                proposal=PROPOSALS[i % len(PROPOSALS)],
                club=CLUBS[i % len(CLUBS)],
                help_needed=HELP_NEEDEDS[i % len(HELP_NEEDEDS)],
                facility=FACILITIES[i % len(FACILITIES)],
                change_topic=CHANGE_TOPICS[i % len(CHANGE_TOPICS)],
                improvement=IMPROVEMENTS[i % len(IMPROVEMENTS)],
            )
            questions.append(f"<b>Part 1.2 (#{i+1}/50)</b>\n{q}")
    else:
        angles = [
            "Focus on long-term impact on society.",
            "Include a concrete example from everyday life.",
            "Compare short-term costs with long-term benefits.",
            "Explain how individuals and institutions share responsibility.",
            "Address a counterargument before stating your final view.",
        ]
        for i in range(50):
            base = PART2_PROMPTS[i % len(PART2_PROMPTS)]
            extra = angles[i % len(angles)]
            questions.append(f"<b>Part 2 (#{i+1}/50)</b>\n{base} {extra} (At least 180 words)")
    return questions


QUESTION_BANK: Dict[str, List[str]] = {
    "part1": build_50_questions("part1"),
    "part1_2": build_50_questions("part1_2"),
    "part2": build_50_questions("part2"),
}

# ==========================================
# 3. FOYDALANUVCHI MA'LUMOTLARI VA BAHOLASH
# ==========================================
@dataclass
class UserProfile:
    user_id: int
    username: str = ""
    full_name: str = ""
    balance_uzs: int = 0
    free_tests_used: int = 0
    best_score: int = 0
    total_tests: int = 0
    referred_by: int = 0
    referrals_count: int = 0
    in_test: bool = False
    current_part: str = "part1"
    current_scores: Dict[str, int] = field(default_factory=dict)
    waiting_receipt: bool = False
    waiting_admin_msg: bool = False


users: Dict[int, UserProfile] = {}
bot_username_cache: str = ""


def get_bot_username() -> str:
    global bot_username_cache
    if not bot_username_cache:
        me = bot.get_me()
        bot_username_cache = me.username or ""
    return bot_username_cache


def get_user(msg_or_user) -> UserProfile:
    tg_user = msg_or_user.from_user if hasattr(msg_or_user, "from_user") else msg_or_user
    uid = tg_user.id
    if uid not in users:
        users[uid] = UserProfile(
            user_id=uid,
            username=tg_user.username or "",
            full_name=f"{tg_user.first_name or ''} {tg_user.last_name or ''}".strip() or f"User_{uid}",
        )
    else:
        u = users[uid]
        if tg_user.username:
            u.username = tg_user.username
        full = f"{tg_user.first_name or ''} {tg_user.last_name or ''}".strip()
        if full:
            u.full_name = full
    return users[uid]


def format_uzs(amount: int) -> str:
    return f"{amount:,}".replace(",", " ") + " so'm"


def evaluate_writing(part: str, text: str) -> Tuple[int, str]:
    max_pts = {"part1": 15, "part1_2": 25, "part2": 35}[part]
    min_words = {"part1": 35, "part1_2": 95, "part2": 150}[part]
    target_words = {"part1": 55, "part1_2": 135, "part2": 200}[part]

    cleaned = text.strip()
    lower_clean = re.sub(r"[^a-zA-Z\s]", "", cleaned).lower().strip()
    words = re.findall(r"[A-Za-z']+", cleaned)
    word_count = len(words)

    low_effort = {
        "thank you", "thanks", "ok", "okay", "hi", "hello", "idk", "no idea", "test", "asdf", "good", "nice"
    }
    if word_count < 8 or lower_clean in low_effort or len(set(w.lower() for w in words)) <= 2:
        pts = 1 if word_count > 0 else 0
        return pts, f"Javob juda qisqa yoki yuzaki ({word_count} so'z). Batafsilroq yozing."

    length_score = min(1.0, word_count / target_words) * (max_pts * 0.45)
    unique_ratio = len(set(w.lower() for w in words)) / max(1, word_count)
    lexical_score = min(1.0, unique_ratio / 0.65) * (max_pts * 0.25)

    sentences = [s.strip() for s in re.split(r"[.!?]+", cleaned) if len(s.strip()) > 3]
    structure_score = min(1.0, len(sentences) / (3 if part == "part1" else 6)) * (max_pts * 0.15)

    connectors = {
        "however", "therefore", "moreover", "furthermore", "although",
        "because", "finally", "firstly", "secondly", "dear", "sincerely"
    }
    conn_hits = sum(1 for w in words if w.lower() in connectors)
    cohesion_score = min(1.0, conn_hits / 3.0) * (max_pts * 0.15)

    raw_score = length_score + lexical_score + structure_score + cohesion_score
    if word_count < min_words:
        raw_score *= 0.65

    final_score = max(1, min(max_pts, round(raw_score)))
    note = f"So'zlar: {word_count} | Gaplar: {len(sentences)}"
    if word_count < min_words:
        note += f" (tavsiya: kamida {min_words} so'z)"
    return final_score, note


# ==========================================
# 4. MENYU VA YORDAMCHI FUNKSIYALAR
# ==========================================
def main_menu() -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(
        types.KeyboardButton("📝 Katta testni boshlash"),
        types.KeyboardButton("💰 Hisobim"),
    )
    kb.add(
        types.KeyboardButton("👤 Profilim"),
        types.KeyboardButton("🎁 Bonus"),
    )
    kb.add(
        types.KeyboardButton("🏆 Reyting"),
        types.KeyboardButton("💳 Hisob to'ldirish"),
    )
    kb.add(
        types.KeyboardButton("✉️ Adminga yozish"),
    )
    return kb


def send_part_prompt(chat_id: int, u: UserProfile, part: str) -> None:
    u.current_part = part
    question = random.choice(QUESTION_BANK[part])
    part_labels = {
        "part1": "1-qism (Part 1 — max 15 ball)",
        "part1_2": "2-qism (Part 1.2 — max 25 ball)",
        "part2": "3-qism (Part 2 — max 35 ball)",
    }
    bot.send_message(
        chat_id,
        f"📌 <b>{part_labels[part]}</b>\n\n{question}\n\n<i>Javobingizni bitta xabarda yuboring:</i>",
        reply_markup=main_menu(),
    )


def build_share_url(u: UserProfile) -> Tuple[str, str]:
    uname = get_bot_username()
    ref_link = f"https://t.me/{uname}?start=ref_{u.user_id}" if uname else f"https://t.me/share/url"
    share_text = (
        f"✍️ CEFR Writing botida inglizcha yozish (Part 1, Part 1.2, Part 2) bo'yicha "
        f"sinovdan o'ting va reytingda qatnashing!\n👉 {ref_link}"
    )
    share_url = (
        "https://t.me/share/url?"
        + urllib.parse.urlencode({"url": ref_link, "text": share_text})
    )
    return ref_link, share_url


# ==========================================
# 5. BUYRUQLAR VA TUGMALAR HANDLERLARI
# ==========================================
@bot.message_handler(commands=["start"])
def handle_start(message: types.Message) -> None:
    u = get_user(message)
    u.waiting_receipt = False
    u.waiting_admin_msg = False

    parts = message.text.split()
    if len(parts) > 1 and parts[1].startswith("ref_"):
        try:
            ref_id = int(parts[1].replace("ref_", "").strip())
            if ref_id != u.user_id and u.referred_by == 0 and ref_id in users:
                u.referred_by = ref_id
                referrer = users[ref_id]
                referrer.referrals_count += 1
                referrer.balance_uzs += REFERRAL_BONUS_UZS
                bot.send_message(
                    ref_id,
                    f"🎉 Yangi do'stingiz taklif havolasi orqali kirdi! Hisobingizga <b>{format_uzs(REFERRAL_BONUS_UZS)}</b> qo'shildi.",
                )
        except ValueError:
            pass

    bot.send_message(
        message.chat.id,
        "Assalomu alaykum! <b>CEFR Writing Bot</b>ga xush kelibsiz.\n\n"
        "Quyidagi menyudan kerakli bo'limni tanlang:",
        reply_markup=main_menu(),
    )


@bot.message_handler(commands=["reply"])
def handle_admin_reply(message: types.Message) -> None:
    if message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        bot.send_message(message.chat.id, "Foydalanish: <code>/reply &lt;user_id&gt; &lt;javob matni&gt;</code>")
        return
    try:
        target_id = int(parts[1])
    except ValueError:
        bot.send_message(message.chat.id, "User ID raqam bo'lishi kerak.")
        return
    reply_text = parts[2].strip()
    try:
        bot.send_message(
            target_id,
            f"📩 <b>Admindan javob:</b>\n\n{reply_text}",
            reply_markup=main_menu(),
        )
        bot.send_message(message.chat.id, f"✅ Javob <code>{target_id}</code> foydalanuvchiga yuborildi.")
    except Exception as exc:
        bot.send_message(message.chat.id, f"❌ Xatolik: {exc}")


@bot.message_handler(func=lambda m: m.text == "✉️ Adminga yozish")
def handle_write_to_admin_btn(message: types.Message) -> None:
    u = get_user(message)
    u.in_test = False
    u.waiting_receipt = False
    u.waiting_admin_msg = True
    bot.send_message(
        message.chat.id,
        "✉️ Adminga yubormoqchi bo'lgan xabaringizni yozing:",
        reply_markup=main_menu(),
    )


@bot.message_handler(func=lambda m: m.text == "📝 Katta testni boshlash")
def handle_start_test(message: types.Message) -> None:
    u = get_user(message)
    u.waiting_receipt = False
    u.waiting_admin_msg = False

    if u.in_test:
        bot.send_message(
            message.chat.id,
            "Sizda hozir davom etayotgan test bor. Avval joriy qismga javob yuboring.",
            reply_markup=main_menu(),
        )
        return

    if u.free_tests_used < FREE_TEST_LIMIT:
        u.free_tests_used += 1
        u.in_test = True
        u.current_scores = {}
        rem = FREE_TEST_LIMIT - u.free_tests_used
        bot.send_message(
            message.chat.id,
            f"📝 Katta test boshlandi! (Bepul urinishlar qoldi: <b>{rem}</b>)",
            reply_markup=main_menu(),
        )
        send_part_prompt(message.chat.id, u, "part1")
        return

    if u.balance_uzs >= TASK_PRICE_UZS:
        u.balance_uzs -= TASK_PRICE_UZS
        u.in_test = True
        u.current_scores = {}
        bot.send_message(
            message.chat.id,
            f"📝 Bepul limit tugadi. Hisobingizdan <b>{format_uzs(TASK_PRICE_UZS)}</b> yechildi va katta test boshlandi!",
            reply_markup=main_menu(),
        )
        send_part_prompt(message.chat.id, u, "part1")
        return

    bot.send_message(
        message.chat.id,
        f"⚠️ Bepul test limiti ({FREE_TEST_LIMIT} ta) tugagan. Test narxi: <b>{format_uzs(TASK_PRICE_UZS)}</b>.\n"
        "Hisobingizni <b>💳 Hisob to'ldirish</b> orqali to'ldiring yoki <b>🎁 Bonus</b> bo'limidan do'st taklif qiling.",
        reply_markup=main_menu(),
    )


@bot.message_handler(func=lambda m: m.text == "💰 Hisobim")
def handle_balance(message: types.Message) -> None:
    u = get_user(message)
    rem_free = max(0, FREE_TEST_LIMIT - u.free_tests_used)
    bot.send_message(
        message.chat.id,
        f"💰 <b>Hisobingiz</b>\n\n"
        f"• Balans: <b>{format_uzs(u.balance_uzs)}</b>\n"
        f"• Bepul testlar qoldig'i: <b>{rem_free}/{FREE_TEST_LIMIT}</b>\n"
        f"• Taklif qilingan do'stlar: <b>{u.referrals_count}</b> ta",
        reply_markup=main_menu(),
    )


@bot.message_handler(func=lambda m: m.text == "👤 Profilim")
def handle_profile(message: types.Message) -> None:
    u = get_user(message)
    uname_str = f"@{u.username}" if u.username else "yo'q"
    bot.send_message(
        message.chat.id,
        f"👤 <b>Profilim</b>\n\n"
        f"• Ism: <b>{u.full_name}</b>\n"
        f"• Username: {uname_str}\n"
        f"• ID: <code>{u.user_id}</code>\n"
        f"• Ishlangan testlar: <b>{u.total_tests}</b>\n"
        f"• Eng yuqori ball: <b>{u.best_score}/75</b>\n"
        f"• Balans: <b>{format_uzs(u.balance_uzs)}</b>",
        reply_markup=main_menu(),
    )


@bot.message_handler(func=lambda m: m.text == "🎁 Bonus")
def handle_bonus(message: types.Message) -> None:
    u = get_user(message)
    ref_link, share_url = build_share_url(u)
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📤 Do'stlarga yuborish (odam tanlash)", url=share_url))

    bot.send_message(
        message.chat.id,
        f"🎁 <b>Bonus va do'st taklif qilish</b>\n\n"
        f"Har bir taklif qilingan do'st uchun <b>{format_uzs(REFERRAL_BONUS_UZS)}</b> bonus beriladi!\n"
        f"Taklif qilgan do'stlaringiz: <b>{u.referrals_count}</b> ta\n\n"
        f"Havolangiz:\n<code>{ref_link}</code>\n\n"
        f"Pastdagi tugmani bossangiz, tayyor xabar bilan kontakt/chat tanlab darhol jo'nata olasiz:",
        reply_markup=markup,
    )


@bot.message_handler(func=lambda m: m.text == "🏆 Reyting")
def handle_rating(message: types.Message) -> None:
    sorted_users = sorted(users.values(), key=lambda x: x.best_score, reverse=True)[:10]
    lines = ["🏆 <b>Writing reytingi (Top 10)</b>\n"]
    for idx in range(1, 11):
        prize = RANK_PRIZES[idx]
        if idx <= len(sorted_users):
            person = sorted_users[idx - 1]
            lines.append(f"{idx}-o'rin. <b>{person.full_name}</b> — {person.best_score} ball | Sovg'a: <b>{prize}</b>")
        else:
            lines.append(f"{idx}-o'rin. <i>Bo'sh o'rin</i> — 0 ball | Sovg'a: <b>{prize}</b>")
    bot.send_message(message.chat.id, "\n".join(lines), reply_markup=main_menu())

# ==========================================
# 6. MATN VA RASM XABARLARINI QAYTA 
# ==========================================
# 6. HISOB TO'LDIRISH, CHEK VA TASDIQLASH
# ==========================================
TOPUP_AMOUNTS = [10000, 20000, 50000, 100000, 500000]


def build_topup_amounts_markup() -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("10 000 so'm", callback_data="topup_amt:10000"),
        types.InlineKeyboardButton("20 000 so'm", callback_data="topup_amt:20000"),
    )
    markup.add(
        types.InlineKeyboardButton("50 000 so'm", callback_data="topup_amt:50000"),
        types.InlineKeyboardButton("100 000 so'm", callback_data="topup_amt:100000"),
    )
    markup.add(
        types.InlineKeyboardButton("500 000 so'm", callback_data="topup_amt:500000"),
        types.InlineKeyboardButton("✍️ Qo'lda kiritish", callback_data="topup_custom"),
    )
    return markup


def build_payment_markup(target_user_id: int, amount: int) -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"pay_ok:{target_user_id}:{amount}"),
        types.InlineKeyboardButton("❌ Tasdiqlanmadi", callback_data=f"pay_no:{target_user_id}:{amount}"),
    )
    return markup


def prompt_send_receipt(chat_id: int, amount: int) -> None:
    bot.send_message(
        chat_id,
        f"💳 <b>Hisob to'ldirish — {format_uzs(amount)}</b>\n\n"
        f"Karta raqami: <code>{CARD_NUMBER}</code>\n"
        f"To'lov summasi: <b>{format_uzs(amount)}</b>\n\n"
        f"To'lovni amalga oshirgach, <b>chek rasmini</b> yoki to'lov haqida ma'lumotni shu yerga yuboring.",
        reply_markup=main_menu(),
    )


@bot.message_handler(func=lambda m: m.text == "💳 Hisob to'ldirish")
def handle_topup(message: types.Message) -> None:
    u = get_user(message)
    u.waiting_receipt = False
    u.waiting_admin_msg = False
    setattr(u, "waiting_custom_amount", False)
    setattr(u, "pending_topup_amount", 0)

    bot.send_message(
        message.chat.id,
        "💳 <b>Hisob to'ldirish summasini tanlang</b>\n\n"
        "Kerakli summani bosing yoki <b>✍️ Qo'lda kiritish</b> tugmasini tanlang:",
        reply_markup=build_topup_amounts_markup(),
    )


@bot.callback_query_handler(
    func=lambda call: call.data and (
        call.data.startswith("topup_amt:")
        or call.data == "topup_custom"
        or call.data.startswith("pay_ok:")
        or call.data.startswith("pay_no:")
    )
)
def handle_all_callbacks(call: types.CallbackQuery) -> None:
    data = call.data or ""
    u = get_user(call)

    if data.startswith("topup_amt:"):
        try:
            amount = int(data.split(":", 1)[1])
        except ValueError:
            bot.answer_callback_query(call.id, "Xato summa.", show_alert=True)
            return

        setattr(u, "pending_topup_amount", amount)
        setattr(u, "waiting_custom_amount", False)
        u.waiting_receipt = True
        u.waiting_admin_msg = False
        bot.answer_callback_query(call.id, f"{format_uzs(amount)} tanlandi")
        prompt_send_receipt(call.message.chat.id, amount)
        return

    if data == "topup_custom":
        setattr(u, "waiting_custom_amount", True)
        setattr(u, "pending_topup_amount", 0)
        u.waiting_receipt = False
        u.waiting_admin_msg = False
        bot.answer_callback_query(call.id, "Summani yozing")
        bot.send_message(
            call.message.chat.id,
            "✍️ To'ldirmoqchi bo'lgan summani raqam bilan yozing (masalan: <code>35000</code>):",
            reply_markup=main_menu(),
        )
        return

    if data.startswith("pay_ok:") or data.startswith("pay_no:"):
        if call.from_user.id != ADMIN_ID:
            bot.answer_callback_query(call.id, "Faqat admin tasdiqlay oladi.", show_alert=True)
            return

        parts = data.split(":")
        action = parts[0]
        try:
            target_id = int(parts[1])
            amount = int(parts[2]) if len(parts) > 2 else TASK_PRICE_UZS
        except (IndexError, ValueError):
            bot.answer_callback_query(call.id, "Ma'lumotda xatolik.", show_alert=True)
            return

        target_user = users.get(target_id)
        if action == "pay_ok":
            if target_user:
                target_user.balance_uzs += amount
            try:
                bot.send_message(
                    target_id,
                    f"✅ <b>To'lovingiz tasdiqlandi!</b>\nHisobingizga <b>{format_uzs(amount)}</b> qo'shildi.",
                    reply_markup=main_menu(),
                )
            except Exception as exc:
                logging.warning("User notify failed: %s", exc)

            status_label = f"\n\n🟢 <b>HOLAT: TASDIQLANDI ({format_uzs(amount)})</b>"
            bot.answer_callback_query(call.id, f"{format_uzs(amount)} tasdiqlandi!")
        else:
            try:
                bot.send_message(
                    target_id,
                    "❌ <b>To'lovingiz tasdiqlanmadi.</b>\nIltimos, chekni qayta tekshirib yuboring yoki <b>✉️ Adminga yozish</b> tugmasi orqali bog'laning.",
                    reply_markup=main_menu(),
                )
            except Exception as exc:
                logging.warning("User reject notify failed: %s", exc)

            status_label = "\n\n🔴 <b>HOLAT: TASDIQLANMADI</b>"
            bot.answer_callback_query(call.id, "Rad etildi.")

        try:
            base_text = call.message.text or call.message.caption or "💳 To'lov so'rovi"
            if call.message.text:
                bot.edit_message_text(
                    base_text + status_label,
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=None,
                )
            else:
                bot.edit_message_caption(
                    caption=base_text + status_label,
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=None,
                )
        except Exception as exc:
            logging.warning("Edit message failed: %s", exc)


@bot.message_handler(content_types=["photo"])
def handle_photo(message: types.Message) -> None:
    u = get_user(message)
    if u.waiting_receipt or u.waiting_admin_msg:
        is_receipt = u.waiting_receipt
        amount = getattr(u, "pending_topup_amount", 0) or TASK_PRICE_UZS
        u.waiting_receipt = False
        u.waiting_admin_msg = False
        setattr(u, "pending_topup_amount", 0)
        caption = message.caption or "(izohsiz rasm)"
        photo_id = message.photo[-1].file_id

        if is_receipt:
            bot.send_photo(
                ADMIN_ID,
                photo_id,
                caption=(
                    f"💳 <b>Yangi to'lov cheki</b>\n"
                    f"Kimdan: <b>{u.full_name}</b> (<code>{u.user_id}</code>)\n"
                    f"Tanlangan summa: <b>{format_uzs(amount)}</b>\n"
                    f"Izoh: {caption}\n\n"
                    f"Javob berish: <code>/reply {u.user_id} matn</code>"
                ),
                reply_markup=build_payment_markup(u.user_id, amount),
            )
        else:
            bot.send_photo(
                ADMIN_ID,
                photo_id,
                caption=(
                    f"📩 <b>Yangi rasm/xabar</b>\n"
                    f"Kimdan: <b>{u.full_name}</b> (<code>{u.user_id}</code>)\n"
                    f"Izoh: {caption}\n\n"
                    f"Javob berish: <code>/reply {u.user_id} matn</code>"
                ),
            )
        bot.send_message(message.chat.id, "Xabaringiz adminga yuborildi!", reply_markup=main_menu())


@bot.message_handler(func=lambda m: True, content_types=["text"])
def handle_text(message: types.Message) -> None:
    u = get_user(message)
    text = (message.text or "").strip()

    if getattr(u, "waiting_custom_amount", False):
        digits_only = re.sub(r"[^\d]", "", text)
        if not digits_only or int(digits_only) < 1000:
            bot.send_message(
                message.chat.id,
                "⚠️ Iltimos, kamida <b>1 000 so'm</b> bo'lgan to'g'ri summani raqam bilan kiriting (masalan: <code>25000</code>):",
                reply_markup=main_menu(),
            )
            return

        amount = int(digits_only)
        setattr(u, "waiting_custom_amount", False)
        setattr(u, "pending_topup_amount", amount)
        u.waiting_receipt = True
        prompt_send_receipt(message.chat.id, amount)
        return

    if u.waiting_admin_msg:
        u.waiting_admin_msg = False
        bot.send_message(
            ADMIN_ID,
            f"✉️ <b>Adminga yangi xabar</b>\n"
            f"Kimdan: <b>{u.full_name}</b> (<code>{u.user_id}</code>)\n"
            f"Xabar:\n{text}\n\n"
            f"Javob berish: <code>/reply {u.user_id} javobingiz</code>",
        )
        bot.send_message(message.chat.id, "Xabaringiz adminga yuborildi!", reply_markup=main_menu())
        return

    if u.waiting_receipt:
        amount = getattr(u, "pending_topup_amount", 0) or TASK_PRICE_UZS
        u.waiting_receipt = False
        setattr(u, "pending_topup_amount", 0)
        bot.send_message(
            ADMIN_ID,
            f"💳 <b>To'lov haqida xabar</b>\n"
            f"Kimdan: <b>{u.full_name}</b> (<code>{u.user_id}</code>)\n"
            f"Tanlangan summa: <b>{format_uzs(amount)}</b>\n"
            f"Matn: {text}\n\n"
            f"Javob berish: <code>/reply {u.user_id} javobingiz</code>",
            reply_markup=build_payment_markup(u.user_id, amount),
        )
        bot.send_message(message.chat.id, "Xabaringiz adminga yuborildi!", reply_markup=main_menu())
        return

    if u.in_test:
        part = u.current_part
        score, note = evaluate_writing(part, text)
        u.current_scores[part] = score
        bot.send_message(
            message.chat.id,
            f"✅ Ushbu qism baholandi: <b>{score} ball</b>\n<i>{note}</i>",
            reply_markup=main_menu(),
        )

        if part == "part1":
            send_part_prompt(message.chat.id, u, "part1_2")
        elif part == "part1_2":
            send_part_prompt(message.chat.id, u, "part2")
        else:
            total = sum(u.current_scores.values())
            u.in_test = False
            u.total_tests += 1
            if total > u.best_score:
                u.best_score = total
            bot.send_message(
                message.chat.id,
                f"🏁 <b>Katta test yakunlandi!</b>\n\n"
                f"• Part 1: <b>{u.current_scores.get('part1', 0)}/15</b>\n"
                f"• Part 1.2: <b>{u.current_scores.get('part1_2', 0)}/25</b>\n"
                f"• Part 2: <b>{u.current_scores.get('part2', 0)}/35</b>\n"
                f"━━━━━━━━━━━━━━━━\n"
                f"🎯 Jami ball: <b>{total}/75</b>\n"
                f"🏅 Eng yaxshi natijangiz: <b>{u.best_score}/75</b>",
                reply_markup=main_menu(),
            )
        return

    bot.send_message(
        message.chat.id,
        "Menyudagi tugmalardan foydalaning yoki /start bosing.",
        reply_markup=main_menu(),
    )

# ==========================================
# 7. FLASK, UYG'OTUVCHI PING VA POLLING
# ==========================================
@app.route("/")
def home() -> str:
    return "CEFR Writing Bot is running", 200


def keep_awake_loop() -> None:
    target_url = os.getenv("PING_URL") or os.getenv("RENDER_EXTERNAL_URL") or "https://cefr-writing-bot.onrender.com"
    while True:
        time.sleep(300)  # har 5 daqiqada uyg'otish
        try:
            with urllib.request.urlopen(target_url, timeout=15) as resp:
                logging.info("Keep-alive ping status: %s", resp.status)
        except Exception as exc:
            logging.warning("Keep-alive ping failed: %s", exc)


def run_bot() -> None:
    bot.remove_webhook()
    time.sleep(1)
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=25)


if __name__ == "__main__":
    threading.Thread(target=keep_awake_loop, daemon=True).start()
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.getenv("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)
