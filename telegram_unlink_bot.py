import asyncio
import logging
import sys
from telethon import TelegramClient, events
from telethon.errors import SessionPasswordNeededError, PhoneCodeInvalidError
from telethon.tl.functions.channels import LeaveChannelRequest
from telethon.tl.functions.messages import DeleteHistoryRequest
from telethon.tl.types import Channel, Chat, User, InputPeerChannel, InputPeerChat
from config import API_ID, API_HASH, SESSIONS_DIR
from account_manager import AccountManager

# Налаштування логування для Windows
if sys.platform == "win32":
    # Для Windows використовуємо utf-8 кодування
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('bot.log', encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
else:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('bot.log'),
            logging.StreamHandler()
        ]
    )
logger = logging.getLogger(__name__)

class TelegramUnlinkBot:
    def __init__(self, session_name):
        self.session_name = session_name
        self.session_path = f"{SESSIONS_DIR}/{session_name}"
        self.client = TelegramClient(self.session_path, API_ID, API_HASH)
        self.is_authenticated = False
        
    async def start(self):
        """Запуск бота та автентифікація"""
        try:
            await self.client.start()
            logger.info(f"Бота успішно запущено для акаунту: {self.session_name}")
            self.is_authenticated = True
            return True
        except Exception as e:
            logger.error(f"Помилка при запуску бота для {self.session_name}: {e}")
            return False
    
    async def get_all_dialogs(self):
        """Отримання всіх діалогів"""
        try:
            dialogs = await self.client.get_dialogs()
            return dialogs
        except Exception as e:
            logger.error(f"[{self.session_name}] Помилка отримання діалогів: {e}")
            return []

    async def get_archived_dialogs(self):
        """Отримання діалогів з архіву"""
        try:
            # Отримуємо діалоги з архіву
            archived_dialogs = await self.client.get_dialogs(archived=True)
            return archived_dialogs
        except Exception as e:
            logger.error(f"[{self.session_name}] Помилка отримання архівних діалогів: {e}")
            return []

    async def get_active_dialogs(self):
        """Отримання активних (неархівних) діалогів"""
        try:
            # Отримуємо активні діалоги
            active_dialogs = await self.client.get_dialogs(archived=False)
            return active_dialogs
        except Exception as e:
            logger.error(f"[{self.session_name}] Помилка отримання активних діалогів: {e}")
            return []
    
    async def leave_channel(self, channel):
        """Вихід з каналу"""
        try:
            if isinstance(channel.entity, Channel):
                # Перевіряємо всі необхідні поля
                if not hasattr(channel.entity, 'id') or channel.entity.id is None:
                    logger.warning(f"[{self.session_name}] Неможливо вийти з каналу (немає id)")
                    return False
                
                if not hasattr(channel.entity, 'access_hash') or channel.entity.access_hash is None:
                    logger.warning(f"[{self.session_name}] Неможливо вийти з каналу (немає access_hash)")
                    return False
                
                try:
                    await self.client(LeaveChannelRequest(channel=channel.entity))
                    logger.info(f"[{self.session_name}] Вийшов з каналу: {channel.name}")
                    return True
                except Exception as e:
                    logger.warning(f"[{self.session_name}] Не вдалося вийти з каналу: {e}")
                    return False
            return False
        except Exception as e:
            # Безпечно логуємо назву каналу
            try:
                safe_name = str(channel.name).encode('ascii', 'ignore').decode('ascii')
                if not safe_name.strip():
                    safe_name = "Невідомий канал"
            except Exception:
                safe_name = "Невідомий канал"
            
            logger.error(f"[{self.session_name}] Помилка при виході з каналу {safe_name}: {e}")
            return False
    
    async def leave_group(self, group):
        """Вихід з групи"""
        try:
            if isinstance(group.entity, Chat):
                # Перевіряємо id для групи
                if not hasattr(group.entity, 'id') or group.entity.id is None:
                    logger.warning(f"[{self.session_name}] Неможливо вийти з групи (немає id)")
                    return False
                
                try:
                    await self.client(LeaveChannelRequest(channel=group.entity))
                    logger.info(f"[{self.session_name}] Вийшов з групи: {group.name}")
                    return True
                except Exception as e:
                    logger.warning(f"[{self.session_name}] Не вдалося вийти з групи: {e}")
                    return False
            return False
        except Exception as e:
            # Безпечно логуємо назву групи
            try:
                safe_name = str(group.name).encode('ascii', 'ignore').decode('ascii')
                if not safe_name.strip():
                    safe_name = "Невідома група"
            except Exception:
                safe_name = "Невідома група"
            
            logger.error(f"[{self.session_name}] Помилка при виході з групи {safe_name}: {e}")
            return False
    
    async def clear_chat_history(self, chat):
        """Очищення історії чату"""
        try:
            # Перевіряємо, чи є entity
            if not hasattr(chat, 'entity') or chat.entity is None:
                logger.warning(f"[{self.session_name}] Неможливо очистити історію: entity відсутній")
                return False
            
            # Створюємо правильний peer об'єкт
            if isinstance(chat.entity, Channel):
                # Перевіряємо всі необхідні поля
                if not hasattr(chat.entity, 'id') or chat.entity.id is None:
                    logger.warning(f"[{self.session_name}] Неможливо очистити історію каналу (немає id)")
                    return False
                
                if not hasattr(chat.entity, 'access_hash') or chat.entity.access_hash is None:
                    logger.warning(f"[{self.session_name}] Неможливо очистити історію каналу (немає access_hash)")
                    return False
                
                try:
                    peer = InputPeerChannel(
                        channel_id=chat.entity.id,
                        access_hash=chat.entity.access_hash
                    )
                except Exception as e:
                    logger.warning(f"[{self.session_name}] Неможливо створити InputPeerChannel: {e}")
                    return False
                    
            elif isinstance(chat.entity, Chat):
                # Перевіряємо id для чату
                if not hasattr(chat.entity, 'id') or chat.entity.id is None:
                    logger.warning(f"[{self.session_name}] Неможливо очистити історію чату (немає id)")
                    return False
                
                try:
                    peer = InputPeerChat(chat_id=chat.entity.id)
                except Exception as e:
                    logger.warning(f"[{self.session_name}] Неможливо створити InputPeerChat: {e}")
                    return False
            else:
                # Пропускаємо особисті чати та інші типи
                return False
            
            # Додаткова перевірка peer
            if peer is None:
                logger.warning(f"[{self.session_name}] Неможливо створити peer об'єкт")
                return False
            
            # Спробуємо очистити історію
            try:
                await self.client(DeleteHistoryRequest(
                    peer=peer,
                    max_id=0,
                    just_clear=True
                ))
            except Exception as e:
                # Якщо не вдалося очистити історію, просто логуємо це як попередження
                logger.warning(f"[{self.session_name}] Не вдалося очистити історію: {e}")
                return False
            
            # Безпечно логуємо назву чату
            try:
                safe_name = str(chat.name).encode('ascii', 'ignore').decode('ascii')
                if not safe_name.strip():
                    safe_name = "Невідомий чат"
            except Exception:
                safe_name = "Невідомий чат"
            
            logger.info(f"[{self.session_name}] Очищено історію чату: {safe_name}")
            return True
            
        except Exception as e:
            # Безпечно логуємо назву чату
            try:
                safe_name = str(chat.name).encode('ascii', 'ignore').decode('ascii')
                if not safe_name.strip():
                    safe_name = "Невідомий чат"
            except Exception:
                safe_name = "Невідомий чат"
            
            logger.error(f"[{self.session_name}] Помилка при очищенні історії {safe_name}: {e}")
            return False
    
    async def leave_all_channels_and_groups(self, clear_history=False, dialog_type="all"):
        """Вихід з каналів та груп
        
        Args:
            clear_history (bool): Чи очищати історію чатів
            dialog_type (str): Тип діалогів для обробки ("all", "active", "archived")
        """
        if not self.is_authenticated:
            logger.error(f"[{self.session_name}] Бот не автентифікований")
            return False
        
        # Отримуємо діалоги залежно від типу
        if dialog_type == "archived":
            dialogs = await self.get_archived_dialogs()
            type_name = "архівних"
        elif dialog_type == "active":
            dialogs = await self.get_active_dialogs()
            type_name = "активних"
        else:  # "all"
            dialogs = await self.get_all_dialogs()
            type_name = "всіх"
        
        if not dialogs:
            logger.info(f"[{self.session_name}] Немає {type_name} діалогів для обробки")
            return True
        
        channels_left = 0
        groups_left = 0
        history_cleared = 0
        total_processed = 0
        errors_count = 0
        
        print(f"\n🔍 [{self.session_name}] Знайдено {len(dialogs)} {type_name} діалогів...")
        if clear_history:
            print(f"⚠️  [{self.session_name}] Режим: Вихід + очищення історії")
        else:
            print(f"✅ [{self.session_name}] Режим: Тільки вихід з каналів/груп (історія зберігається)")
        
        for dialog in dialogs:
            total_processed += 1
            
            # Пропускаємо особисті чати
            if isinstance(dialog.entity, User):
                continue
            
            # Безпечно отримуємо назву чату
            try:
                chat_name = str(dialog.name) if dialog.name else "Невідомий чат"
                # Видаляємо або замінюємо проблемні символи для логування
                safe_name = chat_name.encode('ascii', 'ignore').decode('ascii')
                if not safe_name.strip():
                    safe_name = "Невідомий чат"
            except Exception:
                safe_name = "Невідомий чат"
                chat_name = "Невідомий чат"
            
            # Вихід з каналів
            if isinstance(dialog.entity, Channel):
                print(f"📺 [{self.session_name}] Вихід з каналу: {chat_name}")
                try:
                    if await self.leave_channel(dialog):
                        channels_left += 1
                    if clear_history and await self.clear_chat_history(dialog):
                        history_cleared += 1
                except Exception as e:
                    errors_count += 1
                    logger.error(f"[{self.session_name}] Помилка при обробці каналу {safe_name}: {e}")
                    continue
            
            # Вихід з груп
            elif isinstance(dialog.entity, Chat):
                print(f"👥 [{self.session_name}] Вихід з групи: {chat_name}")
                try:
                    if await self.leave_group(dialog):
                        groups_left += 1
                    if clear_history and await self.clear_chat_history(dialog):
                        history_cleared += 1
                except Exception as e:
                    errors_count += 1
                    logger.error(f"[{self.session_name}] Помилка при обробці групи {safe_name}: {e}")
                    continue
            
            # Показуємо прогрес кожні 50 діалогів
            if total_processed % 50 == 0:
                print(f"🔄 [{self.session_name}] Оброблено {total_processed}/{len(dialogs)} {type_name} діалогів...")
        
        if clear_history:
            result_msg = f"[{self.session_name}] Операція завершена: вийшов з {channels_left} каналів, {groups_left} груп, очистив {history_cleared} чатів, оброблено {total_processed} {type_name} діалогів, помилок: {errors_count}"
        else:
            result_msg = f"[{self.session_name}] Операція завершена: вийшов з {channels_left} каналів, {groups_left} груп, оброблено {total_processed} {type_name} діалогів, помилок: {errors_count}"
        
        logger.info(result_msg)
        print(f"\n✅ {result_msg}")
        return True
    
    async def stop(self):
        """Зупинка бота"""
        await self.client.disconnect()
        logger.info(f"[{self.session_name}] Бот зупинено")

async def run_bot_for_account(session_name, clear_history=False, dialog_type="all"):
    """Запуск бота для конкретного акаунту"""
    print(f"\n🚀 Запуск бота для акаунту: {session_name}")
    print("=" * 60)
    
    bot = TelegramUnlinkBot(session_name)
    
    try:
        # Запуск бота
        if not await bot.start():
            print(f"❌ Не вдалося запустити бота для {session_name}")
            return False
        
        # Вихід з каналів та груп
        print(f"\n🔄 [{session_name}] Починаю вихід з каналів та груп...")
        await bot.leave_all_channels_and_groups(clear_history=clear_history, dialog_type=dialog_type)
        
        print(f"\n🎉 [{session_name}] Операція завершена успішно!")
        return True
        
    except KeyboardInterrupt:
        print(f"\n⏹️ [{session_name}] Отримано сигнал зупинки")
        return False
    except Exception as e:
        print(f"\n❌ [{session_name}] Критична помилка: {e}")
        logger.error(f"[{session_name}] Критична помилка: {e}")
        return False
    finally:
        await bot.stop()

async def main():
    """Головна функція"""
    try:
        print("🤖 TELEGRAM UNLINK BOT - МУЛЬТИАКАУНТ")
        print("=" * 60)
        print("ℹ️  Бот буде виходити з каналів та груп БЕЗ видалення історії")
        print("=" * 60)
        
        account_manager = AccountManager()
        
        # Показуємо меню управління акаунтами
        selected_account = account_manager.interactive_menu()
        
        if selected_account:
            # Запитуємо про тип діалогів для обробки
            print(f"\n🔧 Налаштування для акаунту: {selected_account}")
            print("1. 🌐 Всі діалоги (активні + архівні)")
            print("2. 📱 Тільки активні діалоги")
            print("3. 📦 Тільки архівні діалоги")
            
            while True:
                choice = input("Виберіть тип діалогів (1-3): ").strip()
                if choice == "1":
                    dialog_type = "all"
                    print("✅ Обрано: Всі діалоги")
                    break
                elif choice == "2":
                    dialog_type = "active"
                    print("✅ Обрано: Тільки активні діалоги")
                    break
                elif choice == "3":
                    dialog_type = "archived"
                    print("✅ Обрано: Тільки архівні діалоги")
                    break
                else:
                    print("❌ Невірний вибір! Спробуйте ще раз.")
            
            # Запускаємо бота для вибраного акаунту
            await run_bot_for_account(selected_account, clear_history=False, dialog_type=dialog_type)
        else:
            print("👋 Бот не запущено.")
    except KeyboardInterrupt:
        print("\n\n⏹️  Отримано сигнал зупинки. До побачення!")
    except Exception as e:
        print(f"\n❌ Критична помилка: {e}")
        logger.error(f"Критична помилка в main(): {e}")
        input("Натисніть Enter для виходу...")

if __name__ == "__main__":
    asyncio.run(main()) 