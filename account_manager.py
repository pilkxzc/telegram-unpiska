import os
import json
import asyncio
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, PhoneCodeInvalidError
from config import API_ID, API_HASH, SESSIONS_DIR

class AccountManager:
    def __init__(self):
        self.accounts_file = os.path.join(SESSIONS_DIR, 'accounts.json')
        self.accounts = self.load_accounts()
        
    def load_accounts(self):
        """Завантаження збережених акаунтів"""
        if os.path.exists(self.accounts_file):
            try:
                with open(self.accounts_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_accounts(self):
        """Збереження акаунтів"""
        try:
            with open(self.accounts_file, 'w', encoding='utf-8') as f:
                json.dump(self.accounts, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Помилка збереження акаунтів: {e}")
    
    def add_account(self, phone_number, session_name=None):
        """Додавання нового акаунту"""
        if not session_name:
            session_name = f"account_{len(self.accounts) + 1}"
        
        if session_name in self.accounts:
            print(f"Акаунт з назвою '{session_name}' вже існує!")
            return False
        
        self.accounts[session_name] = {
            'phone_number': phone_number,
            'session_path': os.path.join(SESSIONS_DIR, session_name)
        }
        self.save_accounts()
        print(f"Акаунт '{session_name}' додано успішно!")
        return True
    
    def remove_account(self, session_name):
        """Видалення акаунту"""
        if session_name in self.accounts:
            # Видаляємо файл сесії
            session_file = f"{self.accounts[session_name]['session_path']}.session"
            if os.path.exists(session_file):
                try:
                    os.remove(session_file)
                except:
                    pass
            
            # Видаляємо зі списку
            del self.accounts[session_name]
            self.save_accounts()
            print(f"Акаунт '{session_name}' видалено!")
            return True
        else:
            print(f"Акаунт '{session_name}' не знайдено!")
            return False
    
    def list_accounts(self):
        """Показ списку всіх акаунтів"""
        if not self.accounts:
            print("Немає збережених акаунтів.")
            return
        
        print("\n📱 Збережені акаунти:")
        print("=" * 50)
        for i, (name, data) in enumerate(self.accounts.items(), 1):
            print(f"{i}. {name}")
            print(f"   📞 {data['phone_number']}")
            print(f"   💾 {data['session_path']}")
            print()
    
    def get_account(self, session_name):
        """Отримання даних акаунту"""
        return self.accounts.get(session_name)
    
    def get_account_names(self):
        """Отримання списку назв акаунтів"""
        return list(self.accounts.keys())
    
    async def create_client(self, session_name):
        """Створення клієнта для конкретного акаунту"""
        if session_name not in self.accounts:
            raise ValueError(f"Акаунт '{session_name}' не знайдено!")
        
        account = self.accounts[session_name]
        session_path = account['session_path']
        
        client = TelegramClient(session_path, API_ID, API_HASH)
        return client, account['phone_number']
    
    async def authenticate_account(self, session_name):
        """Автентифікація акаунту"""
        try:
            client, phone_number = await self.create_client(session_name)
            
            # Спробуємо підключитися
            await client.connect()
            
            # Перевіряємо чи авторизований
            if not await client.is_user_authorized():
                print(f"🔐 Авторизація акаунту {session_name}...")
                print(f"📞 Номер: {phone_number}")
                
                # Відправляємо код
                await client.send_code_request(phone_number)
                
                # Запитуємо код
                code = input("📱 Введіть код з Telegram: ")
                
                try:
                    await client.sign_in(phone_number, code)
                    print("✅ Авторизація успішна!")
                except SessionPasswordNeededError:
                    # Потрібен пароль 2FA
                    password = input("🔒 Введіть пароль двофакторної автентифікації: ")
                    await client.sign_in(password=password)
                    print("✅ 2FA авторизація успішна!")
                
            else:
                print(f"✅ Акаунт {session_name} вже авторизований!")
            
            return client
            
        except Exception as e:
            print(f"❌ Помилка авторизації акаунту {session_name}: {e}")
            return None
    
    def interactive_menu(self):
        """Інтерактивне меню управління акаунтами"""
        while True:
            try:
                print("\n" + "=" * 50)
                print("🔧 УПРАВЛІННЯ АКАУНТАМИ")
                print("=" * 50)
                print("1. 📱 Додати новий акаунт")
                print("2. 🗑️  Видалити акаунт")
                print("3. 📋 Показати всі акаунти")
                print("4. ▶️  Запустити бота для акаунту")
                print("5. 🚪 Вихід")
                print("=" * 50)
                
                choice = input("Виберіть опцію (1-5): ").strip()
                
                if choice == "1":
                    try:
                        phone = input("📞 Введіть номер телефону (+380XXXXXXXXX): ").strip()
                        if not phone:
                            print("❌ Номер телефону не може бути порожнім!")
                            continue
                        name = input("🏷️  Введіть назву акаунту (Enter для автоматичної): ").strip()
                        self.add_account(phone, name if name else None)
                    except Exception as e:
                        print(f"❌ Помилка при додаванні акаунту: {e}")
                    
                elif choice == "2":
                    try:
                        self.list_accounts()
                        if self.accounts:
                            name = input("🗑️  Введіть назву акаунту для видалення: ").strip()
                            if name:
                                self.remove_account(name)
                    except Exception as e:
                        print(f"❌ Помилка при видаленні акаунту: {e}")
                        
                elif choice == "3":
                    try:
                        self.list_accounts()
                    except Exception as e:
                        print(f"❌ Помилка при показі акаунтів: {e}")
                    
                elif choice == "4":
                    try:
                        if not self.accounts:
                            print("❌ Немає збережених акаунтів!")
                            continue
                            
                        self.list_accounts()
                        name = input("▶️  Введіть назву акаунту для запуску: ").strip()
                        if name in self.accounts:
                            return name  # Повертаємо назву акаунту для запуску
                        else:
                            print("❌ Акаунт не знайдено!")
                    except Exception as e:
                        print(f"❌ Помилка при виборі акаунту: {e}")
                        
                elif choice == "5":
                    print("👋 До побачення!")
                    return None
                    
                else:
                    print("❌ Невірний вибір! Спробуйте ще раз.")
                
                try:
                    input("\nНатисніть Enter для продовження...")
                except KeyboardInterrupt:
                    print("\n👋 До побачення!")
                    return None
                    
            except Exception as e:
                print(f"❌ Помилка в меню: {e}")
                try:
                    input("\nНатисніть Enter для продовження...")
                except KeyboardInterrupt:
                    print("\n👋 До побачення!")
                    return None 