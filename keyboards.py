from telegram import InlineKeyboardButton, InlineKeyboardMarkup

class Keyboards:
    @staticmethod
    def get_main_menu(owner_id, user_id):
        """منوی اصلی بر اساس نقش کاربر"""
        keyboard = []
        
        if user_id == owner_id:
            # منوی مالک
            keyboard = [
                [InlineKeyboardButton("👑 افزودن بازیکن", callback_data="add_player")],
                [InlineKeyboardButton("🌍 مشاهده کشورها", callback_data="view_countries")],
                [InlineKeyboardButton("▶️ شروع فصل جدید", callback_data="start_season")],
                [InlineKeyboardButton("⏹️ پایان فصل", callback_data="end_season")],
                [InlineKeyboardButton("🔄 ریست بازی", callback_data="reset_game")],
                [InlineKeyboardButton("📊 وضعیت منابع", callback_data="view_resources")]
            ]
        else:
            # منوی بازیکن عادی
            keyboard = [
                [InlineKeyboardButton("🏛️ مشاهده کشور من", callback_data="my_country")],
                [InlineKeyboardButton("📊 وضعیت منابع", callback_data="view_resources")],
                [InlineKeyboardButton("⚔️ ارتش و جنگ", callback_data="army_management")],
                [InlineKeyboardButton("🤝 دیپلماسی", callback_data="diplomacy")],
                [InlineKeyboardButton("🌍 مشاهده کشورها", callback_data="view_countries")]
            ]
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_countries_keyboard(available_only=False, countries_list=None):
        """کیبورد انتخاب کشور"""
        keyboard = []
        
        if not countries_list:
            # کشورهای پیش‌فرض
            countries = [
                ("پارس", 1), ("روم", 2), ("مصر", 3), ("چین", 4),
                ("یونان", 5), ("بابل", 6), ("آشور", 7), ("کارتاژ", 8),
                ("هند", 9), ("مقدونیه", 10)
            ]
        else:
            countries = countries_list
        
        # ایجاد ردیف‌های 2 تایی
        for i in range(0, len(countries), 2):
            row = []
            if i < len(countries):
                row.append(InlineKeyboardButton(
                    f"🏛️ {countries[i][0]}",
                    callback_data=f"country_{countries[i][1]}"
                ))
            if i + 1 < len(countries):
                row.append(InlineKeyboardButton(
                    f"🏛️ {countries[i+1][0]}",
                    callback_data=f"country_{countries[i+1][1]}"
                ))
            if row:
                keyboard.append(row)
        
        keyboard.append([InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")])
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_resource_management():
        """کیبورد مدیریت منابع"""
        keyboard = [
            [
                InlineKeyboardButton("💰 طلا", callback_data="resource_gold"),
                InlineKeyboardButton("⚒️ آهن", callback_data="resource_iron")
            ],
            [
                InlineKeyboardButton("🪨 سنگ", callback_data="resource_stone"),
                InlineKeyboardButton("🍖 غذا", callback_data="resource_food")
            ],
            [
                InlineKeyboardButton("⚔️ ارتش", callback_data="army_info"),
                InlineKeyboardButton("🛡️ دفاع", callback_data="defense_info")
            ],
            [InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_confirmation_keyboard(action):
        """کیبورد تایید/لغو"""
        keyboard = [
            [
                InlineKeyboardButton("✅ تایید", callback_data=f"confirm_{action}"),
                InlineKeyboardButton("❌ لغو", callback_data="cancel_action")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_back_keyboard():
        """کیبورد بازگشت ساده"""
        keyboard = [
            [InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]
        ]
        return InlineKeyboardMarkup(keyboard)
