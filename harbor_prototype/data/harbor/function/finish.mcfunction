scoreboard players set #running harbor_job 0
function harbor:release
scoreboard players set #active harbor_job 0
scoreboard players set #done harbor_job 1
tellraw @a {"text": "[Порт] Порт 0.13 готов. /function harbor:visit", "color": "gold"}
