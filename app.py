import os
import logging
from flask import Flask, request
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from config import BOT_TOKEN, OWNER_ID, CHANNEL_ID
from database import Database
from game_logic import GameLogic
from keyboards import Keyboards

# تنظیمات لاگ
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ایجاد برنامه Flask
app = Flask(__name__)

# ایجاد نمونه‌های دیتابیس و منطق بازی
db = Database()
game_logic = GameLogic(db)

# دیکشنری برای ذخیره وضعیت کاربران
user_states = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """شروع ربات"""
    user = update.effective_user
    user_id = user.id
    
    if update.message:
        await update.message.reply_text(
            f"👋 سلام {user.first_name}!\n"
            f"به بازی جنگ جهانی باستان خوش آمدید.\n\n"
            f"شما در حال حاضر: {'مالک بازی' if user_id == OWNER_ID else 'بازیکن'}\n"
            f"برای ادامه از دکمه‌های زیر استفاده کنید:",
            reply_markup=Keyboards.get_main_menu(OWNER_ID, user_id)
        )
    elif update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(
            f"👋 سلام {user.first_name}!\n"
            f"به بازی جنگ جهانی باستان خوش آمدید.\n\n"
            f"شما در حال حاضر: {'مالک بازی' if user_id == OWNER_ID else 'بازیکن'}\n"
            f"برای ادامه از دکمه‌های زیر استفاده کنید:",
            reply_markup=Keyboards.get_main_menu(OWNER_ID, user_id)
        )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """مدیریت کلیک روی دکمه‌ها"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    data = query.data
    
    logger.info(f"Button clicked by {user_id}: {data}")
    
    if data == "main_menu":
        await start(update, context)
    
    elif data == "add_player":
        if user_id != OWNER_ID:
            await query.edit_message_text(
                "⛔ دسترسی ممنوع!\nفقط مالک بازی می‌تواند بازیکن اضافه کند.",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        # نمایش کشورهای آزاد
        available_countries = db.get_available_countries()
        
        if not available_countries:
            await query.edit_message_text(
                "⚠️ همه کشورها در حال حاضر توسط بازیکنان اشغال شده‌اند!",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        countries_list = [(c[1], c[0]) for c in available_countries]
        
        await query.edit_message_text(
            "🏛️ انتخاب کشور برای بازیکن جدید:\n\n"
            "لطفاً یکی از کشورهای زیر را انتخاب کنید:",
            reply_markup=Keyboards.get_countries_keyboard(
                available_only=True, 
                countries_list=countries_list
            )
        )
    
    elif data.startswith("country_"):
        if user_id != OWNER_ID:
            await query.edit_message_text(
                "⛔ دسترسی ممنوع!",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        country_id = int(data.split("_")[1])
        
        # ذخیره country_id در context برای مرحله بعد
        context.user_data['selected_country'] = country_id
        
        await query.edit_message_text(
            f"🏛️ کشور انتخاب شده: {country_id}\n\n"
            f"لطفاً آیدی عددی کاربر را وارد کنید:\n"
            f"(آیدی را به صورت عددی بفرستید)",
            reply_markup=Keyboards.get_back_keyboard()
        )
    
    elif data == "view_countries":
        countries = db.get_all_countries()
        
        message = "🌍 **فهرست کشورهای جهان باستان:**\n\n"
        
        for country in countries:
            country_id, name, special, color, controller, player_id = country[:6]
            gold, iron, stone, food, army, defense = country[6:12]
            
            controller_name = "🤖 AI" if controller == 'AI' else f"👤 {player_id}"
            
            message += (
                f"🏛️ **{name}**\n"
                f"   منابع ویژه: {special}\n"
                f"   کنترل‌کننده: {controller_name}\n"
                f"   ارتش: {army} | دفاع: {defense}\n"
                f"   طلا: {gold} | آهن: {iron}\n"
                f"   سنگ: {stone} | غذا: {food}\n"
                f"   {'─'*20}\n"
            )
        
        await query.edit_message_text(
            message,
            parse_mode='Markdown',
            reply_markup=Keyboards.get_back_keyboard()
        )
    
    elif data == "my_country":
        # مشاهده کشور بازیکن
        player_country = db.get_player_country(user_id)
        
        if not player_country:
            await query.edit_message_text(
                "⚠️ شما هنوز کشوری ندارید!\n"
                "لطفاً از مالک بازی درخواست کشور کنید.",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        country_id, name, special, color, controller = player_country[:5]
        gold, iron, stone, food, army, defense = player_country[6:12]
        
        message = (
            f"🏛️ **کشور شما: {name}**\n\n"
            f"منبع ویژه: 🎁 {special}\n"
            f"رنگ پرچم: {color}\n\n"
            f"**منابع:**\n"
            f"💰 طلا: {gold}\n"
            f"⚒️ آهن: {iron}\n"
            f"🪨 سنگ: {stone}\n"
            f"🍖 غذا: {food}\n\n"
            f"**نظامی:**\n"
            f"⚔️ ارتش: {army}\n"
            f"🛡️ دفاع: {defense}\n\n"
            f"برای مدیریت منابع از دکمه زیر استفاده کنید:"
        )
        
        await query.edit_message_text(
            message,
            parse_mode='Markdown',
            reply_markup=Keyboards.get_resource_management()
        )
    
    elif data == "view_resources":
        player_country = db.get_player_country(user_id)
        
        if not player_country:
            await query.edit_message_text(
                "⚠️ شما کشوری ندارید!",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        country_id, name, special = player_country[:3]
        gold, iron, stone, food = player_country[6:10]
        
        # محاسبه منابع روزانه
        daily = game_logic.calculate_daily_resources(country_id)
        
        message = (
            f"📊 **وضعیت منابع {name}**\n\n"
            f"منبع ویژه: 🎁 {special}\n\n"
            f"**موجودی فعلی:**\n"
            f"💰 طلا: {gold}\n"
            f"⚒️ آهن: {iron}\n"
            f"🪨 سنگ: {stone}\n"
            f"🍖 غذا: {food}\n\n"
        )
        
        if daily:
            message += (
                f"**تولید روزانه:**\n"
                f"💰 طلا: +{daily['gold']}\n"
                f"⚒️ آهن: +{daily['iron']}\n"
                f"🪨 سنگ: +{daily['stone']}\n"
                f"🍖 غذا: +{daily['food']}\n\n"
            )
        
        message += "برای مدیریت منابع از منوی اصلی استفاده کنید."
        
        await query.edit_message_text(
            message,
            parse_mode='Markdown',
            reply_markup=Keyboards.get_back_keyboard()
        )
    
    elif data == "start_season":
        if user_id != OWNER_ID:
            await query.edit_message_text(
                "⛔ فقط مالک بازی می‌تواند فصل جدید شروع کند!",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        # بررسی فصل فعال
        active_season = db.get_active_season()
        
        if active_season:
            await query.edit_message_text(
                f"⚠️ فصل #{active_season[1]} در حال اجراست!\n"
                f"ابتدا فصل فعلی را به پایان برسانید.",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        # شروع فصل جدید
        last_season = db.get_active_season()
        new_season_number = (last_season[1] if last_season else 0) + 1
        
        season_id = db.start_season(new_season_number)
        
        # ارسال پیام به کانال
        try:
            bot = context.bot
            await bot.send_message(
                chat_id=CHANNEL_ID,
                text=f"🎉 **شروع فصل #{new_season_number} جنگ‌های باستان!**\n\n"
                     f"جهان باستان زنده شد! کشورها برای فتح جهان آماده می‌شوند...\n\n"
                     f"ساخته شده توسط @amele55\n"
                     f"ورژن 1 ربات"
            )
        except Exception as e:
            logger.error(f"Failed to send message to channel: {e}")
        
        await query.edit_message_text(
            f"✅ فصل #{new_season_number} با موفقیت شروع شد!\n\n"
            f"پیام شروع فصل در کانال ارسال شد.\n"
            f"ID فصل: {season_id}",
            reply_markup=Keyboards.get_main_menu(OWNER_ID, user_id)
        )
    
    elif data == "end_season":
        if user_id != OWNER_ID:
            await query.edit_message_text(
                "⛔ فقط مالک بازی می‌تواند فصل را پایان دهد!",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        active_season = db.get_active_season()
        
        if not active_season:
            await query.edit_message_text(
                "⚠️ هیچ فصل فعالی وجود ندارد!",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        # بررسی برنده
        winner_info = game_logic.check_season_winner(active_season[0])
        
        if not winner_info:
            await query.edit_message_text(
                "⚠️ هیچ بازیکن انسانی برای برنده شدن وجود ندارد!",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        # پایان فصل
        db.end_season(
            active_season[0],
            winner_info['country_id'],
            winner_info['player_id']
        )
        
        # دریافت اطلاعات برنده
        winner_country = db.get_country_by_id(winner_info['country_id'])
        
        # ارسال پیام به کانال
        try:
            bot = context.bot
            await bot.send_message(
                chat_id=CHANNEL_ID,
                text=f"🏆 **پایان فصل #{active_season[1]} جنگ‌های باستان**\n\n"
                     f"👑 فاتح نهایی جهان:\n"
                     f"🏛️ **{winner_country[1]}**\n"
                     f"👤 بازیکن: {winner_info['player_id']}\n"
                     f"📊 امتیاز: {winner_info['score']:.2f}\n\n"
                     f"ساخته شده توسط @amele55\n"
                     f"منتظر فصل بعد باشید\n"
                     f"ورژن 1 ربات"
            )
        except Exception as e:
            logger.error(f"Failed to send message to channel: {e}")
        
        await query.edit_message_text(
            f"✅ فصل #{active_season[1]} با موفقیت پایان یافت!\n\n"
            f"🏆 برنده: {winner_country[1]}\n"
            f"👤 بازیکن: {winner_info['player_id']}\n"
            f"📊 امتیاز: {winner_info['score']:.2f}",
            reply_markup=Keyboards.get_main_menu(OWNER_ID, user_id)
        )
    
    elif data == "reset_game":
        if user_id != OWNER_ID:
            await query.edit_message_text(
                "⛔ فقط مالک بازی می‌تواند بازی را ریست کند!",
                reply_markup=Keyboards.get_back_keyboard()
            )
            return
        
        await query.edit_message_text(
            "⚠️ **هشدار: ریست کامل بازی**\n\n"
            "آیا مطمئن هستید که می‌خواهید کل بازی را ریست کنید؟\n"
            "این عمل غیرقابل بازگشت است و همه داده‌ها پاک می‌شوند!",
            reply_markup=Keyboards.get_confirmation_keyboard("reset")
        )
    
    elif data == "confirm_reset":
        if user_id != OWNER_ID:
            return
        
        # ریست بازی
        db.reset_game()
        
        await query.edit_message_text(
            "✅ بازی با موفقیت ریست شد!\n"
            "همه کشورها به حالت اولیه بازگشتند.\n"
            "فصل‌ها پاک شدند.\n"
            "بازیکنان حذف شدند.",
            reply_markup=Keyboards.get_main_menu(OWNER_ID, user_id)
        )
    
    elif data == "cancel_action":
        await query.edit_message_text(
            "❌ عملیات لغو شد.",
            reply_markup=Keyboards.get_main_menu(OWNER_ID, user_id)
        )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """مدیریت پیام‌های متنی"""
    user_id = update.effective_user.id
    text = update.message.text
    
    # بررسی اگر مالک در حال اضافه کردن بازیکن است
    if user_id == OWNER_ID and 'selected_country' in context.user_data:
        try:
            new_user_id = int(text)
            country_id = context.user_data['selected_country']
            
            # اضافه کردن بازیکن
            success = db.add_player(
                new_user_id,
                f"player_{new_user_id}",
                country_id
            )
            
            if success:
                await update.message.reply_text(
                    f"✅ بازیکن با موفقیت اضافه شد!\n"
                    f"آیدی بازیکن: {new_user_id}\n"
                    f"کشور: {country_id}",
                    reply_markup=Keyboards.get_main_menu(OWNER_ID, user_id)
                )
                
                # اطلاع به بازیکن جدید
                try:
                    bot = context.bot
                    await bot.send_message(
                        chat_id=new_user_id,
                        text=f"🎉 شما به بازی جنگ جهانی باستان اضافه شدید!\n\n"
                             f"کشور شما: #{country_id}\n"
                             f"برای شروع از دستور /start استفاده کنید.",
                        reply_markup=Keyboards.get_main_menu(OWNER_ID, new_user_id)
                    )
                except Exception as e:
                    logger.error(f"Failed to notify new player: {e}")
                    
            else:
                await update.message.reply_text(
                    "❌ خطا در اضافه کردن بازیکن!\n"
                    "ممکن است کشور قبلاً اشغال شده باشد.",
                    reply_markup=Keyboards.get_main_menu(OWNER_ID, user_id)
                )
            
            # پاک کردن وضعیت
            del context.user_data['selected_country']
            
        except ValueError:
            await update.message.reply_text(
                "⚠️ لطفاً یک آیدی عددی معتبر وارد کنید!",
                reply_markup=Keyboards.get_back_keyboard()
            )
    else:
        await update.message.reply_text(
            "لطفاً از دکمه‌های موجود در منو استفاده کنید.",
            reply_markup=Keyboards.get_main_menu(OWNER_ID, user_id)
        )

@app.route('/webhook', methods=['POST'])
async def webhook():
    """Webhook endpoint برای Render"""
    update = Update.de_json(request.get_json(force=True), bot)
    await application.update_queue.put(update)
    return 'OK'

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint برای Render"""
    return {'status': 'healthy', 'service': 'ancient-war-bot'}

def main():
    """تابع اصلی برای اجرای ربات"""
    global bot, application
    
    # ایجاد برنامه Telegram
    application = Application.builder().token(BOT_TOKEN).build()
    
    # اضافه کردن handlers
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    # اجرای ربات در حالت polling (برای تست)
    # application.run_polling()
    
    # برای Render، از webhook استفاده می‌کنیم
    bot = Bot(token=BOT_TOKEN)
    
    # تنظیم webhook
    webhook_url = os.environ.get('WEBHOOK_URL', '') + '/webhook'
    if webhook_url:
        bot.set_webhook(url=webhook_url)
        logger.info(f"Webhook set to: {webhook_url}")
    
    return application

if __name__ == '__main__':
    # اجرای برنامه
    app = Flask(__name__)
    
    # راه‌اندازی ربات
    application = main()
    
    # اجرای Flask در صورتی که فایل مستقیماً اجرا شود
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
