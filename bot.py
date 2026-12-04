import logging
import random
import re
from dataclasses import dataclass, field
from typing import Dict, List, Set

import telebot
from telebot import types

# 1. @BotFather dan olgan token:
BOT_TOKEN = "9117398861:AAEx0FiDLlHBkE86fkuqiBM23jThIm_obew"

# 2. Admin Telegram ID:
ADMIN_ID = 8014418451

stats_users: Set[int] = set()
total_messages_count: int = 0

# 3. Karta, narx, bonus va bepul test limiti:
CARD_NUMBER = "1234123412341234"
TASK_PRICE_UZS = 10000
REFERRAL_BONUS_UZS = 10000
FREE_TEST_LIMIT = 5
PREMIUM_PRICE_UZS = 99_000
TOPUP_REWARDS = {
    1: 300_000,
    2: 200_000,
    3: 100_000,
    4: 50_000,
    5: 50_000,
    6: 50_000,
    7: 50_000,
    8: 50_000,
    9: 50_000,
    10: 50_000,
}


logging.basicConfig(level=logging.INFO)
bot = telebot.TeleBot(BOT_TOKEN, parse_mode=None)

BOT_USERNAME: str = ""

ADVANCED_WORDS: Set[str] = {
    "crucial", "significant", "substantial", "inevitable", "mitigate",
    "detrimental", "consequently", "furthermore", "nevertheless", "feasible",
    "implement", "comprehensive", "exacerbate", "undermine", "prosperity",
    "sustainability", "unprecedented", "beneficial", "predominantly", "viable",
    "alleviate", "corroborate", "ambiguous", "pragmatic", "fluctuate",
    "facilitate", "allocate", "compensate", "diminish", "paramount",
}

BASIC_WORDS: Set[str] = {
    "good", "bad", "nice", "big", "small", "very", "thing", "things",
    "get", "got", "make", "made", "do", "did", "like", "want", "think",
}

# Savol matnlarida tartib raqami (1., 2., ...) ko'rinmaydi
FRIEND_LETTER_PROMPTS: List[str] = [
    "You recently started a new hobby. Write an email to your friend:\n- say what hobby you started\n- explain why you enjoy it\n- invite your friend to join you",
    "You visited a new cafe in your city yesterday. Write an email to your friend:\n- describe the cafe\n- say what you ordered\n- suggest going there together next weekend",
    "You cannot attend your friend's birthday party. Write an email to your friend:\n- apologize for not coming\n- explain the reason\n- offer to meet another day",
    "You are moving to a new apartment next week. Write an email to your friend:\n- share the news about moving\n- describe your new place\n- ask for help with packing",
    "You watched an interesting film recently. Write an email to your friend:\n- name the film and its genre\n- say what you liked most\n- recommend whether they should watch it",
    "You are planning a short weekend trip. Write an email to your friend:\n- state where you want to go\n- mention what you plan to do\n- ask if they want to come along",
    "You found a useful app or website for studying. Write an email to your friend:\n- introduce the app or website\n- explain how it helps you\n- tell them how to get started",
    "You had a busy and tiring week at school/work. Write an email to your friend:\n- describe why the week was busy\n- say how you plan to relax\n- ask how their week went",
    "You bought a new gadget recently. Write an email to your friend:\n- say what you bought\n- explain its main features\n- say how useful it is for you",
    "You want to organize a small study or sports group. Write an email to your friend:\n- explain your idea\n- suggest a time and place\n- ask for their opinion",
    "You forgot your friend's book at home. Write an email to your friend:\n- apologize for forgetting it\n- explain why it happened\n- say when you will return it",
    "You just finished an important exam. Write an email to your friend:\n- say how the exam went\n- mention the hardest part\n- suggest celebrating together",
    "You are going to a concert next month. Write an email to your friend:\n- tell them about the concert\n- explain why you are excited\n- ask if they want an extra ticket",
    "You changed your daily routine recently. Write an email to your friend:\n- describe your new routine\n- say how you feel now\n- ask about their daily routine",
    "You helped a neighbor or family member recently. Write an email to your friend:\n- explain what you did\n- say how it turned out\n- share what you learned",
    "You want to borrow a camera or laptop for a project. Write an email to your friend:\n- explain what the project is for\n- state how long you need it\n- promise to take good care of it",
    "You tried a traditional dish from another region. Write an email to your friend:\n- name the dish\n- describe its taste\n- say where you tried it",
    "You are taking an online course. Write an email to your friend:\n- say what the course is about\n- mention what you enjoy most\n- ask if they have taken online courses",
    "You had a funny misunderstanding recently. Write an email to your friend:\n- explain what happened\n- say how it was resolved\n- ask if they have had similar moments",
    "You plan to visit your friend's hometown soon. Write an email to your friend:\n- say when you plan to visit\n- ask what places to see\n- suggest meeting up",
]

FORMAL_LETTER_PROMPTS: List[str] = [
    "You are unhappy with a delivery service. Write a letter to the company manager:\n- state when you placed the order and what happened\n- explain how the delay or issue affected you\n- request a refund, replacement, or clear explanation",
    "You want to request flexible working or study hours. Write a letter to your manager:\n- explain your current schedule and responsibilities\n- state why you need flexible hours\n- propose a clear plan so your tasks stay on time",
    "You noticed a safety or maintenance problem at a gym/center. Write a letter to the manager:\n- describe the exact problem and where it is located\n- explain the potential risk to visitors\n- ask when it will be repaired",
    "You are applying for an internship or volunteer role. Write a letter to the program manager:\n- mention the position you are interested in\n- highlight your relevant skills and experience\n- state when you are available for an interview",
    "You were overcharged for a service or subscription. Write a letter to the billing manager:\n- provide details of the payment and service\n- explain the billing error clearly\n- ask for the extra amount to be returned",
    "You want to book a meeting room for a group event. Write a letter to the facility manager:\n- state the date, time, and expected number of people\n- list any equipment you need\n- ask about availability and cost",
    "You experienced poor customer support recently. Write a letter to the service manager:\n- summarize what issue you contacted support about\n- explain why the response was unsatisfactory\n- ask for a proper resolution",
    "You want to suggest an improvement for customer service. Write a letter to the manager:\n- describe a common problem customers face\n- explain your suggestion and its benefits\n- offer to share further details if needed",
    "You need to cancel or reschedule a confirmed booking. Write a letter to the manager:\n- give your booking details and original date\n- explain why you must change the date\n- ask for alternative dates or cancellation terms",
    "You want to ask for a reference letter from a former supervisor. Write a letter to your manager:\n- remind them of your role and period of work\n- explain what you are applying for now\n- ask if they are willing to provide a reference",
    "You received a damaged item from an online store. Write a letter to the store manager:\n- describe the item and order number\n- explain the damage you found\n- ask for an exchange or full refund",
    "Noise from nearby construction is affecting your office/study space. Write a letter to the manager:\n- state when the noise occurs\n- explain how it disrupts work or study\n- ask for possible solutions or quiet hours",
    "You want to extend your membership or contract under a special offer. Write a letter to the manager:\n- mention your current plan\n- state why you want to continue\n- ask about available renewal options",
    "You left an important item in a hotel, hall, or office. Write a letter to the manager:\n- describe the item and where you were\n- give the date and approximate time\n- ask if it has been found and how to collect it",
    "You are dissatisfied with a recent training session or seminar. Write a letter to the event manager:\n- state the topic and date of the session\n- explain what did not meet expectations\n- suggest how future sessions can improve",
    "You want to ask for time off for an important family event. Write a letter to your manager:\n- specify the dates you need off\n- explain how your work will be covered\n- ask for approval as soon as possible",
    "A discount or promotional code was not applied to your bill. Write a letter to the manager:\n- provide your receipt or order details\n- explain the promotion terms\n- request a price adjustment",
    "You want to organize a charity or community initiative at your workplace/center. Write a letter to the manager:\n- outline the goal of the initiative\n- explain how participants will benefit\n- ask for permission and basic support",
    "Parking or access passes at your building have been inconvenient. Write a letter to the manager:\n- describe the current issue\n- explain how it affects daily access\n- propose a practical improvement",
    "You want feedback on an application you submitted earlier. Write a letter to the hiring/admissions manager:\n- mention the role/program and application date\n- express continued interest\n- politely ask for a status update",
]

ESSAY_PROMPTS: List[str] = [
    "Some people think working from home is better than working in an office, while others disagree. Discuss both views and give your own opinion.",
    "Many schools now use digital tablets instead of printed textbooks. Do the advantages of this trend outweigh the disadvantages?",
    "Some believe governments should invest more in public transport than in building new roads. To what extent do you agree or disagree?",
    "In many countries, young people are choosing university degrees over practical vocational skills. Discuss both sides and give your opinion.",
    "Advertising strongly influences what people buy today. Is this a positive or negative development?",
    "Some people think international sports events promote peace and understanding, while others see them as too expensive. Discuss both views and give your opinion.",
    "Spending too much time on social media affects young people's concentration and sleep. What are the main causes and what solutions can help?",
    "Some argue that exams are not a fair way to measure a student's true ability. To what extent do you agree or disagree?",
    "Living in a big city offers many career opportunities, but it also brings high costs and stress. Discuss both views and give your opinion.",
    "Should companies be required to reduce plastic packaging even if it increases product prices? Give your opinion with reasons and examples.",
    "Some people believe learning foreign languages should start in primary school, while others think later is better. Discuss both views and give your opinion.",
    "Fast food and convenience meals are increasingly popular worldwide. Why is this happening, and is it a negative trend?",
    "Governments should fund art, music, and culture equally with science and technology. To what extent do you agree or disagree?",
    "Many people change careers several times during their working life. What are the causes of this trend and is it beneficial?",
    "Online shopping is replacing traditional shops in many areas. Do the benefits outweigh the drawbacks?",
    "Some think parents should be responsible for teaching children financial skills, while others believe schools should teach it. Discuss both views and give your opinion.",
    "Tourism brings economic growth to historic places, but it can also harm local culture and nature. How can this balance be achieved?",
    "Competition in education motivates students to work harder, but it can also cause too much stress. Discuss both views and give your opinion.",
    "People today rely too much on smartphones and search engines instead of remembering information. To what extent do you agree or disagree?",
    "Should public libraries and museums remain free of charge for all citizens? Give your opinion with clear arguments.",
]

# Har bir qismning imtihondagi maksimal balli (jami 20 + 25 + 30 = 75)
PARTS = {
    "part1": {
        "title": "Part 1: Do'stga xat (50–80 so'z)",
        "min_words": 50,
        "max_words": 80,
        "max_score": 20,
        "next_key": "part1_2",
        "next_label": "Part 1.2 davom etish",
        "prompts": FRIEND_LETTER_PROMPTS,
    },
    "part1_2": {
        "title": "Part 1.2: Menejer / Rasmiy xat (150–180 so'z)",
        "min_words": 150,
        "max_words": 180,
        "max_score": 25,
        "next_key": "part2",
        "next_label": "Part 2 davom etish",
        "prompts": FORMAL_LETTER_PROMPTS,
    },
    "part2": {
        "title": "Part 2: Esse (180–200 so'z)",
        "min_words": 180,
        "max_words": 200,
        "max_score": 30,
        "next_key": None,
        "next_label": None,
        "prompts": ESSAY_PROMPTS,
    },
}


@dataclass
class UserProfile:
    uid: int
    name: str = "Foydalanuvchi"
    free_tests_used: int = 0
    balance_uzs: int = 0
        is_premium: bool = False
    total_topup_uzs: int = 0
    referrals_count: int = 0
    invited_by: int | None = None
    total_writing_points: int = 0
    test_history: List[Dict[str, object]] = field(default_factory=list)
    seen_indices: Dict[str, Set[int]] = field(
        default_factory=lambda: {"part1": set(), "part1_2": set(), "part2": set()}
    )
    # Joriy davom etayotgan katta test holati:
    in_test: bool = False
    current_part: str | None = None
    waiting_text: bool = False
    waiting_receipt: bool = False
    current_scores: Dict[str, int] = field(default_factory=dict)


users: Dict[int, UserProfile] = {}


def format_uzs(amount: int) -> str:
    return f"{amount:,}".replace(",", " ") + " so'm"


def get_user(uid: int, full_name: str | None = None) -> UserProfile:
    if uid not in users:
        users[uid] = UserProfile(uid=uid, name=full_name or f"User {uid}")
    elif full_name:
        users[uid].name = full_name
    return users[uid]


def main_menu() -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(types.KeyboardButton("Katta testni boshlash"))
    kb.row(types.KeyboardButton("Hisobim"), types.KeyboardButton("Profilim"))
    kb.row(types.KeyboardButton("Bonus"), types.KeyboardButton("Reyting"))
    kb.row(types.KeyboardButton("Hisob to'ldirish"))
    kb.row(types.KeyboardButton("💎 Premium"), types.KeyboardButton("🏆 Hisob reytingi"))


    return kb


def step_decision_keyboard(next_label: str) -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.row(types.InlineKeyboardButton(next_label, callback_data="step:next"))
    kb.row(types.InlineKeyboardButton("Tugatish", callback_data="step:finish"))
    return kb


def admin_receipt_keyboard(uid: int) -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton("Tasdiqlash (+10 000 so'm)", callback_data=f"pay_ok:{uid}"),
        types.InlineKeyboardButton("Rad etish", callback_data=f"pay_no:{uid}"),
    )
    return kb


def pick_unique_prompt(u: UserProfile, part_key: str) -> str:
    pool = PARTS[part_key]["prompts"]
    seen = u.seen_indices[part_key]
    if len(seen) >= len(pool):
        seen.clear()
    available = [i for i in range(len(pool)) if i not in seen]
    idx = random.choice(available)
    seen.add(idx)
    return pool[idx]


def score_part(text: str, part_key: str) -> tuple[int, int, str]:
    """Qaytaradi: (olingan_ball, max_ball, qisqa_izoh)"""
    part = PARTS[part_key]
    max_score = int(part["max_score"])
    min_w = int(part["min_words"])
    max_w = int(part["max_words"])

    words = re.findall(r"[A-Za-z']+", text)
    word_count = len(words)
    lower_words = [w.lower().strip("'") for w in words]

    if word_count == 0:
        return 0, max_score, "Matn kiritilmagan (0 ball)."

    # 1) Uzunlik ulushi (40% max balldan)
    len_max = max(4, round(max_score * 0.40))
    if min_w <= word_count <= max_w:
        len_pts = len_max
        len_info = f"so'z soni {word_count} ta (me'yorda)"
    else:
        diff = (min_w - word_count) if word_count < min_w else (word_count - max_w)
        len_pts = max(0, len_max - diff)
        side = "kam" if word_count < min_w else "ko'p"
        len_info = f"so'z soni {word_count} ta (me'yordan {side}, {min_w}–{max_w} kerak)"

    # 2) Lug'at boyligi ulushi (35% max balldan)
    voc_max = max(4, round(max_score * 0.35))
    adv_hits = len({w for w in lower_words if w in ADVANCED_WORDS})
    long_hits = min(4, len({w for w in lower_words if len(w) >= 8}))
    basic_hits = min(4, sum(1 for w in lower_words if w in BASIC_WORDS))
    raw_voc = round(voc_max * 0.45) + adv_hits * 2 + long_hits - basic_hits
    voc_pts = max(0, min(voc_max, raw_voc))

    # 3) Tuzilma / imlo ulushi (qolgan ball)
    str_max = max(2, max_score - len_max - voc_max)
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    cap_ok = sum(1 for s in sentences if s and s[0].isupper())
    cap_ratio = (cap_ok / len(sentences)) if sentences else 0.0
    double_spaces = len(re.findall(r" {2,}", text))
    raw_str = str_max - min(2, double_spaces) - (2 if len(sentences) > 1 and cap_ratio < 0.7 else 0)
    str_pts = max(0, min(str_max, raw_str))

    earned = max(0, min(max_score, len_pts + voc_pts + str_pts))
    note = f"{earned}/{max_score} ball — {len_info}, gaplar: {len(sentences)} ta."
    return earned, max_score, note


def send_part_prompt(chat_id: int, u: UserProfile, part_key: str) -> None:
    part = PARTS[part_key]
    prompt_text = pick_unique_prompt(u, part_key)
    u.current_part = part_key
    u.waiting_text = True

    bot.send_message(
        chat_id,
        f"Assalomu alaykum! {part['title']} boshlandi.\n"
        f"Ushbu qism uchun maksimal ball: {part['max_score']} ball.\n\n"
        f"{prompt_text}\n\n"
        "Javobingizni shu yerga yozib yuboring.",
    )


def finalize_test(chat_id: int, u: UserProfile) -> None:
    u.in_test = False
    u.waiting_text = False
    u.current_part = None

    lines: List[str] = []
    overall = 0
    max_possible = 0

    for key in ("part1", "part1_2", "part2"):
        if key in u.current_scores:
            pts = u.current_scores[key]
            m_pts = int(PARTS[key]["max_score"])
            overall += pts
            max_possible += m_pts
            lines.append(f"• {PARTS[key]['title']}: {pts} / {m_pts} ball")

    if not lines:
        bot.send_message(
            chat_id,
            "Assalomu alaykum! Test yakunlandi, hali birorta qism topshirilmadi.",
            reply_markup=main_menu(),
        )
        return

    u.total_writing_points += overall
    u.test_history.append(
        {
            "overall": overall,
            "max_possible": max_possible,
            "parts": dict(u.current_scores),
        }
    )
    u.current_scores = {}

    if overall >= 60:
        verdict = "A'lo daraja (C1 yo'nalishi)"
    elif overall >= 42:
        verdict = "Yaxshi daraja (B2 yo'nalishi)"
    else:
        verdict = "Yana mashq qilish tavsiya etiladi (B1 yo'nalishi)"

    report = (
        "Assalomu alaykum! Test yakunlandi, natijangiz tayyor:\n\n"
        + "\n".join(lines)
        + f"\n\nOverall natija: {overall} / {max_possible} ball\n"
        f"Xulosa: {verdict}"
    )
    bot.send_message(chat_id, report, reply_markup=main_menu())


def start_big_test(chat_id: int, u: UserProfile) -> None:
    if u.in_test:
        bot.send_message(
            chat_id,
            "Assalomu alaykum! Sizda hozir davom etayotgan katta test bor. Avval joriy qismga javob yuboring.",
        )
        return
        if u.is_premium:
        bot.send_message(
            chat_id,
            "💎 Sizda *Premium* faol — testlar cheksiz!",
            parse_mode="Markdown",
        )
        u.in_test = True
        u.current_scores = {}
        send_part_prompt(chat_id, u, "part1")
        return

    if u.free_tests_used < FREE_TEST_LIMIT:
        u.free_tests_used += 1
        rem_free = FREE_TEST_LIMIT - u.free_tests_used
        bot.send_message(
            chat_id,
            f"Assalomu alaykum! Bepul test imkoniyati "
            f"({FREE_TEST_LIMIT - rem_free}/{FREE_TEST_LIMIT})"
        )
    elif u.balance_uzs >= TASK_PRICE_UZS:
        u.balance_uzs -= TASK_PRICE_UZS
        bot.send_message(
            chat_id,
            f"Assalomu alaykum! Hisobingizdan {format_uzs(TASK_PRICE_UZS)} yechildi.\n"
            f"Qolgan balans: {format_uzs(u.balance_uzs)}"
        )
    else:
        u.waiting_receipt = True
        bot.send_message(
            chat_id,
            f"Assalomu alaykum! Bepul {FREE_TEST_LIMIT} ta test tugadi.\n"
            f"1 ta test uchun {format_uzs(TASK_PRICE_UZS)} to'lov qiling.\n"
            f"Karta raqami: {CARD_NUMBER}\n"
            f"To'lov summasi: {format_uzs(TASK_PRICE_UZS)}\n"
            "To'lov qilgach, chek rasmini shu yerga yuboring.",
            reply_markup=main_menu(),
        )
        return

    u.in_test = True
    u.current_scores = {}
    send_part_prompt(chat_id, u, "part1")


def build_leaderboard_text(
    title: str,
    prize_footer: str,
    sort_key_fn,
    value_label_fn,
) -> str:
    ranked = sorted(users.values(), key=sort_key_fn, reverse=True)
    top10 = ranked[:10]
    near5 = ranked[10:15]

    out = [f"Assalomu alaykum! {title}\n"]
    if not top10:
        out.append("Hozircha ishtirokchilar ma'lumoti yo'q.")
    else:
        for idx, person in enumerate(top10, start=1):
            out.append(f"{idx}. {person.name} — {value_label_fn(person)}")

    out.append("\nTop 10 ga yaqin qolganlar:")
    if not near5:
        out.append("Hozircha qo'shimcha ishtirokchi yo'q.")
    else:
        for idx, person in enumerate(near5, start=11):
            out.append(f"{idx}. {person.name} — {value_label_fn(person)}")

    out.append("\n" + prize_footer)
    return "\n".join(out)


@bot.message_handler(commands=["start"])
def cmd_start(message: types.Message) -> None:
    global BOT_USERNAME
    if not BOT_USERNAME:
        try:
            BOT_USERNAME = bot.get_me().username or ""
        except Exception:
            BOT_USERNAME = ""

    uid = message.from_user.id
    full_name = message.from_user.full_name or f"User {uid}"
    u = get_user(uid, full_name)

    parts = message.text.split(maxsplit=1)
    if len(parts) == 2 and parts[1].startswith("ref_"):
        ref_raw = parts[1].replace("ref_", "", 1).strip()
        if ref_raw.isdigit():
            inviter_id = int(ref_raw)
            if inviter_id != uid and u.invited_by is None and inviter_id in users:
                u.invited_by = inviter_id
                inviter = users[inviter_id]
                inviter.referrals_count += 1
                inviter.balance_uzs += REFERRAL_BONUS_UZS
                try:
                    bot.send_message(
                        inviter_id,
                        f"Assalomu alaykum! Sizning havolangiz orqali {full_name} qo'shildi.\n"
                        f"Hisobingizga +{format_uzs(REFERRAL_BONUS_UZS)} bonus qo'shildi!",
                    )
                except Exception:
                    pass

    bot.send_message(
        message.chat.id,
        "Assalomu alaykum! CEFR Writing platformasiga xush kelibsiz.\n\n"
        f"• Har bir foydalanuvchiga {FREE_TEST_LIMIT} ta bepul katta test beriladi.\n"
        "• Katta test ketma-ket Part 1, Part 1.2 va Part 2 dan iborat bo'lib, oxirida Overall ball chiqadi.\n"
        f"• Do'stingizni taklif qiling — har bir taklif uchun +{format_uzs(REFERRAL_BONUS_UZS)} bonus!\n\n"
        "Quyidagi menyudan kerakli bo'limni tanlang:",
        reply_markup=main_menu(),
    )


@bot.message_handler(func=lambda m: m.text == "Katta testni boshlash")
def on_start_test(message: types.Message) -> None:
    u = get_user(message.from_user.id, message.from_user.full_name)
    start_big_test(message.chat.id, u)


@bot.message_handler(func=lambda m: m.text == "Hisobim")
def on_my_account(message: types.Message) -> None:
    u = get_user(message.from_user.id, message.from_user.full_name)
    free_left = max(0, FREE_TEST_LIMIT - u.free_tests_used)
    bot.send_message(
        message.chat.id,
        "Assalomu alaykum! Sizning hisobingiz:\n\n"
        f"• Balans: {format_uzs(u.balance_uzs)}\n"
        f"• Bepul testlar qoldig'i: {free_left} / {FREE_TEST_LIMIT}\n"
        f"• Taklif qilgan do'stlaringiz: {u.referrals_count} ta\n"
        f"• 1 ta pullik test narxi: {format_uzs(TASK_PRICE_UZS)}",
        reply_markup=main_menu(),
    )


@bot.message_handler(func=lambda m: m.text == "Profilim")
def on_my_profile(message: types.Message) -> None:
    u = get_user(message.from_user.id, message.from_user.full_name)
    total_attempts = len(u.test_history)
    if total_attempts == 0:
        history_text = "Hozircha birorta test yakunlanmagan."
    else:
        rows = []
        for i, item in enumerate(u.test_history, start=1):
            rows.append(f"{i}-test: {item['overall']} / {item['max_possible']} ball")
        history_text = "\n".join(rows)

    bot.send_message(
        message.chat.id,
        "Assalomu alaykum! Sizning profilingiz:\n\n"
        f"• Ism: {u.name}\n"
        f"• Topshirilgan testlar soni: {total_attempts} ta\n"
        f"• Umumiy yig'ilgan Writing ballari: {u.total_writing_points} ball\n\n"
        "Natijalar tarixi:\n"
        f"{history_text}",
        reply_markup=main_menu(),
    )


@bot.message_handler(func=lambda m: m.text == "Bonus")
def on_bonus(message: types.Message) -> None:
    global BOT_USERNAME
    if not BOT_USERNAME:
        try:
            BOT_USERNAME = bot.get_me().username or "bot"
        except Exception:
            BOT_USERNAME = "bot"

    uid = message.from_user.id
    u = get_user(uid, message.from_user.full_name)
    ref_link = f"https://t.me/{BOT_USERNAME}?start=ref_{uid}"

    prize_text = (
        "Oy oxirida eng ko'p odam taklif qilgan ishtirokchilar sovg'alari:\n"
        "1-o'rin — 300 000 so'm\n"
        "2-o'rin — 200 000 so'm\n"
        "3-o'rin — 100 000 so'm\n"
        "4–10-o'rinlar — har biri 50 000 so'm"
    )
    board = build_leaderboard_text(
        title="Bonus tizimi va Taklif reytingi",
        prize_footer=prize_text,
        sort_key_fn=lambda p: (p.referrals_count, p.balance_uzs),
        value_label_fn=lambda p: f"{p.referrals_count} ta taklif",
    )

    bot.send_message(
        message.chat.id,
        f"Har bir taklif qilingan do'stingiz uchun +{format_uzs(REFERRAL_BONUS_UZS)} hisobingizga qo'shiladi!\n"
        f"Sizning taklif havolangiz:\n{ref_link}\n\n"
        f"Siz taklif qilganlar: {u.referrals_count} ta\n\n"
        f"{board}",
        reply_markup=main_menu(),
    )


@bot.message_handler(func=lambda m: m.text == "Reyting")
def on_rating(message: types.Message) -> None:
    prize_text = (
        "Writing reytingi sovg'alari:\n"
        "1-o'rin — 300 000 so'm\n"
        "2-o'rin — 200 000 so'm\n"
        "3-o'rin — 100 000 so'm\n"
        "4–10-o'rinlar — har biri 50 000 so'm"
    )
    board = build_leaderboard_text(
        title="Writing bo'yicha eng yuqori ball reytingi",
        prize_footer=prize_text,
        sort_key_fn=lambda p: (p.total_writing_points, len(p.test_history)),
        value_label_fn=lambda p: f"{p.total_writing_points} ball",
    )
    bot.send_message(message.chat.id, board, reply_markup=main_menu())


@bot.message_handler(func=lambda m: m.text == "Hisob to'ldirish")
def on_topup(message: types.Message) -> None:
    u = get_user(message.from_user.id, message.from_user.full_name)
    u.waiting_receipt = True
    bot.send_message(
        message.chat.id,
        "Assalomu alaykum! Hisobni to'ldirish ma'lumotlari:\n\n"
        f"• Karta raqami: {CARD_NUMBER}\n"
        f"• 1 ta test narxi: {format_uzs(TASK_PRICE_UZS)}\n"
        f"• Joriy balansingiz: {format_uzs(u.balance_uzs)}\n\n"
        "Pul o'tkazgach, chek rasmini shu yerga yuboring.",
        reply_markup=main_menu(),
    )


@bot.callback_query_handler(func=lambda call: call.data == "step:next")
def cb_step_next(call: types.CallbackQuery) -> None:
    u = get_user(call.from_user.id, call.from_user.full_name)
    if not u.in_test or not u.current_part:
        bot.answer_callback_query(call.id, "Faol bosqich topilmadi.")
        return

    next_key = PARTS[u.current_part]["next_key"]
    bot.answer_callback_query(call.id)
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)

    if next_key:
        send_part_prompt(call.message.chat.id, u, str(next_key))
    else:
        finalize_test(call.message.chat.id, u)


@bot.callback_query_handler(func=lambda call: call.data == "step:finish")
def cb_step_finish(call: types.CallbackQuery) -> None:
    u = get_user(call.from_user.id, call.from_user.full_name)
    bot.answer_callback_query(call.id, "Test yakunlandi.")
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
    finalize_test(call.message.chat.id, u)


@bot.message_handler(content_types=["photo"])
def on_receipt_photo(message: types.Message) -> None:
    uid = message.from_user.id
    u = get_user(uid, message.from_user.full_name)
    if not u.waiting_receipt:
        return

    u.waiting_receipt = False
    file_id = message.photo[-1].file_id
    bot.send_photo(
        chat_id=ADMIN_ID,
        photo=file_id,
        caption=(
            "Yangi to'lov cheki\n"
            f"Foydalanuvchi: {u.name} (ID: {uid})\n"
            f"Summa: {format_uzs(TASK_PRICE_UZS)}"
        ),
        reply_markup=admin_receipt_keyboard(uid),
    )
    bot.send_message(
        message.chat.id,
        "Assalomu alaykum! Chekingiz adminga yuborildi. Tasdiqlanishini kuting.",
        reply_markup=main_menu(),
    )


@bot.callback_query_handler(func=lambda call: call.data and call.data.startswith("pay_ok:"))
def cb_pay_ok(call: types.CallbackQuery) -> None:
    if call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, "Faqat admin tasdiqlay oladi.", show_alert=True)
        return

    target_uid = int(call.data.split(":")[1])
    target_u = get_user(target_uid)
    target_u.balance_uzs += TASK_PRICE_UZS

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=(call.message.caption or "") + f"\n\nTASDIQLANDI (+{format_uzs(TASK_PRICE_UZS)})",
    )
    bot.answer_callback_query(call.id, "Hisob to'ldirildi!")

    try:
        bot.send_message(
            target_uid,
            f"Assalomu alaykum! To'lovingiz tasdiqlandi va hisobingizga +{format_uzs(TASK_PRICE_UZS)} qo'shildi.\n"
            f"Joriy balans: {format_uzs(target_u.balance_uzs)}.",
            reply_markup=main_menu(),
        )
    except Exception:
        pass
@bot.message_handler(func=lambda m: m.text in ["💎 Premium", "/premium"])
def on_premium_cmd(message: types.Message) -> None:
    u = get_user(message.from_user.id, message.from_user.full_name)
    if u.is_premium:
        bot.send_message(
            message.chat.id,
            "💎 Sizda *bir martalik Premium* faol! Testlar cheksiz.",
            parse_mode="Markdown",
        )
        return

    u.waiting_receipt = True
    bot.send_message(
        message.chat.id,
        f"💎 *Bir martalik Premium — {format_uzs(PREMIUM_PRICE_UZS)}*\n"
        "• Cheksiz test ishlash huquqi\n"
        f"• Karta raqami: `{CARD_NUMBER}`\n"
        "To'lov qilgach, chek rasmini shu yerga yuboring.",
        parse_mode="Markdown",
    )


@bot.message_handler(func=lambda m: m.text in ["🏆 Hisob reytingi", "/topup_rating"])
def on_topup_rating(message: types.Message) -> None:
    prize_text = (
        "Hisob to'ldirish reytingi sovg'alari:\n"
        "1-o'rin - 300 000 so'm\n"
        "2-o'rin - 200 000 so'm\n"
        "3-o'rin - 100 000 so'm\n"
        "4-10-o'rinlar - har biri 50 000 so'm\n"
        "11-15-o'rinlar - Top 10 ga yaqin qolganlar (sovrin yo'q)"
    )
    board = build_leaderboard_text(
        title="Hisobini eng ko'p to'ldirganlar reytingi",
        prize_footer=prize_text,
        sort_key_fn=lambda p: p.total_topup_uzs,
        value_label_fn=lambda p: format_uzs(p.total_topup_uzs),
    )
    bot.send_message(message.chat.id, board)

        bot.answer_callback_query(call.id, "Faqat admin rad eta oladi.", show_alert=True)
        return

    target_uid = int(call.data.split(":")[1])
    target_u = get_user(target_uid)
    target_u.waiting_receipt = True

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=(call.message.caption or "") + "\n\nRAD ETILDI",
    )
    bot.answer_callback_query(call.id, "Rad etildi.")

    try:
        bot.send_message(
            target_uid,
            "Assalomu alaykum! Chek tasdiqlanmadi. Iltimos, to'g'ri chek rasmini qaytadan yuboring.",
        )
    except Exception:
        pass
        @bot.message_handler(commands=["stats"])
def stats_command(message: types.Message) -> None:
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "Bu buyruq faqat admin uchun.")
        return

    bot.send_message(
        message.chat.id,
        f"📊 Bot statistikasi:\n"
        f"• Noyob foydalanuvchilar: {len(stats_users)} ta\n"
        f"• Jami kelgan xabarlar: {total_messages_count} ta"
    )



@bot.message_handler(content_types=["text"])
def on_text_message(message: types.Message) -> None:
        uid = message.from_user.id
    global total_messages_count
    stats_users.add(uid)
    total_messages_count += 1


    u = get_user(uid, message.from_user.full_name)

    if u.in_test and u.waiting_text and u.current_part:
        part_key = u.current_part
        earned, max_pts, detail_note = score_part(message.text, part_key)
        u.current_scores[part_key] = earned
        u.waiting_text = False

        next_label = PARTS[part_key]["next_label"]
        if next_label:
            bot.send_message(
                message.chat.id,
                f"Assalomu alaykum! {PARTS[part_key]['title']} baholandi:\n"
                f"{detail_note}\n\n"
                "Keyingi bosqichga o'tasizmi yoki testni shu yerda yakunlaysizmi?",
                reply_markup=step_decision_keyboard(str(next_label)),
            )
        else:
            bot.send_message(
                message.chat.id,
                f"Assalomu alaykum! {PARTS[part_key]['title']} baholandi:\n{detail_note}",
            )
            finalize_test(message.chat.id, u)
        return

    bot.send_message(
        message.chat.id,
        "Assalomu alaykum! Kerakli tugmani pastdagi menyudan tanlang.",
        reply_markup=main_menu(),
    )


import os
from threading import Thread
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "CEFR Writing Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    Thread(target=run_web, daemon=True).start()
    bot.infinity_polling(skip_pending=True)

