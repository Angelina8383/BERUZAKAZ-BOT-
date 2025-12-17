#!/usr/bin/env python3
"""
Полная проверка системы Telegram Bot
Диагностирует и отчитывается о состоянии всех компонентов
"""
import subprocess
import sys
import os
import asyncio
import asyncpg
from pathlib import Path

# Добавляем текущую папку к пути
sys.path.insert(0, '.')

from config import DATABASE_URL, TELEGRAM_BOT_TOKEN

class BotSystemCheck:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        
    def check(self, name, condition, error_msg=""):
        if condition:
            print(f"   ✅ {name}")
            self.passed += 1
        else:
            print(f"   ❌ {name}")
            if error_msg:
                print(f"      {error_msg}")
            self.failed += 1
    
    async def check_db(self):
        """Проверка подключения к БД"""
        print("\n🗄️  ПРОВЕРКА БАЗЫ ДАННЫХ")
        print("-" * 50)
        
        try:
            conn = await asyncpg.connect(DATABASE_URL, timeout=5)
            
            # Проверка версии PostgreSQL
            version = await conn.fetchval('SELECT version()')
            self.check("PostgreSQL подключена", True)
            
            # Проверка таблиц
            tables = await conn.fetch('''
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public'
            ''')
            table_count = len(tables)
            self.check(f"Таблицы БД созданы ({table_count} таблиц)", table_count > 10)
            
            # Проверка данных
            user_count = await conn.fetchval('SELECT COUNT(*) FROM users')
            order_count = await conn.fetchval('SELECT COUNT(*) FROM orders')
            
            print(f"   📊 Пользователей в БД: {user_count}")
            print(f"   📊 Заказов в БД: {order_count}")
            
            await conn.close()
            
        except Exception as e:
            self.check("PostgreSQL подключена", False, str(e))
    
    def check_files(self):
        """Проверка наличия основных файлов"""
        print("\n📁 ПРОВЕРКА ФАЙЛОВ")
        print("-" * 50)
        
        files_to_check = [
            'main.py',
            'bot.py',
            'database.py',
            'config.py',
            'webapp.py',
            'requirements.txt',
            'docker-compose.yml',
            'templates/orders.html',
        ]
        
        for file in files_to_check:
            exists = Path(file).exists()
            self.check(f"{file}", exists)
    
    def check_docker(self):
        """Проверка Docker и контейнера"""
        print("\n🐳 ПРОВЕРКА DOCKER")
        print("-" * 50)
        
        # Проверка Docker
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True)
        docker_ok = result.returncode == 0
        self.check("Docker установлен", docker_ok)
        
        # Проверка контейнера PostgreSQL
        result = subprocess.run(
            ['docker', 'ps', '--format', '{{.Names}}'],
            capture_output=True,
            text=True
        )
        postgres_running = 'telegram_postgres' in result.stdout
        self.check("Контейнер PostgreSQL запущен", postgres_running, 
                   "Запустите: docker compose -f TelegramRevamp/docker-compose.yml up -d postgres")
    
    def check_process(self):
        """Проверка запущенного процесса бота"""
        print("\n⚙️  ПРОВЕРКА ПРОЦЕССОВ")
        print("-" * 50)
        
        result = subprocess.run(
            ['pgrep', '-f', 'python3.*main.py'],
            capture_output=True,
            text=True
        )
        bot_running = result.returncode == 0
        pid = result.stdout.strip()
        self.check("Бот запущен", bot_running, "Запустите: python3 main.py")
        if bot_running:
            print(f"   PID: {pid}")
    
    def check_config(self):
        """Проверка конфигурации"""
        print("\n⚙️  ПРОВЕРКА КОНФИГУРАЦИИ")
        print("-" * 50)
        
        self.check("Токен Telegram настроен", bool(TELEGRAM_BOT_TOKEN))
        self.check("DATABASE_URL настроен", bool(DATABASE_URL), f"URL: {DATABASE_URL}")
        self.check("Поддержка Python 3.9+", sys.version_info >= (3, 9))
    
    def print_summary(self):
        """Вывод итогового отчета"""
        print("\n" + "=" * 50)
        print("📊 ИТОГОВЫЙ ОТЧЕТ")
        print("=" * 50)
        
        total = self.passed + self.failed
        percentage = (self.passed / total * 100) if total > 0 else 0
        
        print(f"\n✅ Успешно: {self.passed}/{total}")
        print(f"❌ Ошибок: {self.failed}/{total}")
        print(f"📈 Прогресс: {percentage:.1f}%")
        
        if self.failed == 0:
            print("\n🎉 ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ!")
            print("\n💡 Система полностью готова к работе!")
            return True
        else:
            print(f"\n⚠️  Требуется исправить {self.failed} проблем(у)")
            return False

async def main():
    print("\n" + "=" * 50)
    print("🔍 ПОЛНАЯ ДИАГНОСТИКА СИСТЕМЫ")
    print("=" * 50)
    
    checker = BotSystemCheck()
    
    # Выполнение проверок
    checker.check_config()
    checker.check_files()
    checker.check_docker()
    await checker.check_db()
    checker.check_process()
    
    # Вывод итогов
    success = checker.print_summary()
    
    print("\n" + "=" * 50)
    print("\n📚 ПОЛЕЗНЫЕ КОМАНДЫ:\n")
    print("  Запуск бота:")
    print("    python3 main.py\n")
    
    print("  Запуск web app:")
    print("    python3 webapp.py\n")
    
    print("  Просмотр логов:")
    print("    tail -f /tmp/bot.log\n")
    
    print("  Остановка всего:")
    print("    pkill -f 'python3.*main.py'\n")
    
    print("=" * 50 + "\n")
    
    return 0 if success else 1

if __name__ == '__main__':
    try:
        sys.exit(asyncio.run(main()))
    except KeyboardInterrupt:
        print("\n\n❌ Проверка отменена пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
