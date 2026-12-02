function isle:release
scoreboard players set #active isle_job 0
scoreboard players set #running isle_job 0
tellraw @a {"text": "[Остров] Не удалось принудительно загрузить все чанки. Стройка НЕ началась.", "color": "gold"}
