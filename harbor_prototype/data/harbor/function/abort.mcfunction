scoreboard players set #running harbor_job 0
function harbor:release
scoreboard players set #active harbor_job 0
scoreboard players set #done harbor_job 0
tellraw @a {"text": "[Порт] Отменено. Изменённые блоки не восстановлены.", "color": "gold"}
