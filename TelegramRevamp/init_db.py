#!/usr/bin/env python3
"""
Инициализация базы данных для Telegram Bot
Создаёт и инициализирует все таблицы в PostgreSQL
"""
import asyncio
import asyncpg
import sys
import os

sys.path.insert(0, 'TelegramRevamp')

from database import Database
from config import DATABASE_URL

async def init_db():
    """Инициализирует БД и создает таблицы"""
    try:
        print("🚀 Инициализация базы данных...")
        print(f"   DATABASE_URL: {DATABASE_URL}")
        
        db = Database()
        await db.connect()
        
        print("✅ База данных инициализирована успешно!")
        print("   ✅ Все таблицы созданы")
        
        await db.close()
        return True
        
    except Exception as e:
        print(f"❌ Ошибка инициализации БД: {type(e).__name__}: {e}")
        return False

if __name__ == '__main__':
    success = asyncio.run(init_db())
    sys.exit(0 if success else 1)
