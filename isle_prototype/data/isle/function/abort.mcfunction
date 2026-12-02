scoreboard players set #running isle_job 0
function isle:release
scoreboard players set #active isle_job 0
scoreboard players set #done isle_job 0
tellraw @a {"text": "[Остров] Отменено. Изменённые блоки не восстановлены.", "color": "gold"}
