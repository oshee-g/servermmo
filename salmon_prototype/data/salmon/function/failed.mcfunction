function salmon:release
scoreboard players set #active salmon_job 0
scoreboard players set #running salmon_job 0
tellraw @a {"text": "[Река] Не удалось принудительно загрузить все чанки. Стройка НЕ началась.", "color": "gold"}
