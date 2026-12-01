function harbor:release
scoreboard players set #active harbor_job 0
scoreboard players set #running harbor_job 0
tellraw @a {"text": "[Порт] Не удалось принудительно загрузить все чанки. Стройка НЕ началась. Проверь лимит forceload; повтори /function harbor:start.", "color": "gold"}
