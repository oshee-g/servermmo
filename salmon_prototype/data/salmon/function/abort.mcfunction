scoreboard players set #running salmon_job 0
function salmon:release
scoreboard players set #active salmon_job 0
scoreboard players set #done salmon_job 0
tellraw @a {"text": "[Река] Отменено. Изменённые блоки не восстановлены.", "color": "gold"}
