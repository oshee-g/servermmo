scoreboard players set #running salmon_job 0
function salmon:release
scoreboard players set #active salmon_job 0
scoreboard players set #done salmon_job 1
tellraw @a {"text": "[Река] Река 0.1 готова. /function salmon:visit", "color": "gold"}
