scoreboard players set #running harbor_job 0
function harbor:release
scoreboard players set #active harbor_job 0
tellraw @a {"text": "[Порт] Прототип готов. /function harbor:visit", "color": "gold"}
