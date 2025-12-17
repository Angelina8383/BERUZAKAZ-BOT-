#!/bin/bash

# Главный скрипт управления Telegram Bot системой
# Использование: ./manage_bot.sh [start|stop|restart|status|logs|check]

command=$1

print_help() {
    echo "🤖 Telegram Bot System Manager"
    echo ""
    echo "Использование: ./manage_bot.sh [COMMAND]"
    echo ""
    echo "Команды:"
    echo "  start     - Запустить систему (Docker + бот)"
    echo "  stop      - Остановить систему"
    echo "  restart   - Перезапустить систему"
    echo "  status    - Показать статус компонентов"
    echo "  logs      - Показать логи бота в реальном времени"
    echo "  check     - Полная диагностика системы"
    echo "  help      - Показать эту справку"
    echo ""
}

start_system() {
    echo "🚀 Запуск системы..."
    
    # Запуск Docker контейнера PostgreSQL
    echo "1️⃣ Запуск PostgreSQL контейнера..."
    docker compose up -d postgres
    sleep 3
    
    # Запуск бота
    echo "2️⃣ Запуск Telegram бота..."
    python3 main.py > /tmp/bot.log 2>&1 &
    BOT_PID=$!
    sleep 2
    
    # Проверка статуса
    echo "3️⃣ Проверка статуса..."
    python3 full_system_check.py
}

stop_system() {
    echo "🛑 Остановка системы..."
    
    # Остановка бота
    echo "  Остановка бота..."
    pkill -f "python3.*main.py" 2>/dev/null || true
    sleep 1
    
    # Остановка Docker контейнера
    echo "  Остановка Docker контейнера..."
    docker compose down
    
    echo "✅ Система остановлена"
}

restart_system() {
    echo "🔄 Перезагрузка системы..."
    stop_system
    sleep 2
    start_system
}

status_system() {
    echo "📊 СТАТУС СИСТЕМЫ"
    echo "=================================="
    
    # Статус Docker
    echo ""
    echo "🐳 Docker контейнеры:"
    docker ps --format "table {{.Names}}\t{{.Status}}" | grep telegram || echo "   Нет запущенных контейнеров"
    
    # Статус бота
    echo ""
    echo "⚙️  Процессы Python:"
    pgrep -f "python3.*main.py" > /dev/null && {
        PID=$(pgrep -f "python3.*main.py")
        echo "   ✅ Бот запущен (PID: $PID)"
    } || echo "   ❌ Бот не запущен"
    
    # Запрос статуса через full system check
    echo ""
    python3 full_system_check.py 2>&1 | tail -25
}

show_logs() {
    if [ ! -f "/tmp/bot.log" ]; then
        echo "❌ Лог-файл не найден: /tmp/bot.log"
        echo "Запустите систему: ./manage_bot.sh start"
        exit 1
    fi
    
    echo "📝 Логи бота (Ctrl+C для выхода):"
    echo "=================================="
    tail -f /tmp/bot.log
}

run_check() {
    echo "🔍 Запуск полной диагностики..."
    python3 full_system_check.py
}

# Main
case "$command" in
    start)
        start_system
        ;;
    stop)
        stop_system
        ;;
    restart)
        restart_system
        ;;
    status)
        status_system
        ;;
    logs)
        show_logs
        ;;
    check)
        run_check
        ;;
    help|"")
        print_help
        ;;
    *)
        echo "❌ Неизвестная команда: $command"
        print_help
        exit 1
        ;;
esac
