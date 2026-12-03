execute in minecraft:overworld run tp @s 5000 172 5000
execute if score #active isle_job matches 1 if score #running isle_job matches 1 run tellraw @s {"text": "[Остров] Стройка в процессе — вы телепортированы к месту. /function isle:status", "color": "yellow"}
execute if score #done isle_job matches 1 unless score #active isle_job matches 1 run tellraw @s {"text": "[Остров] Стройка завершена — вы на вершине острова.", "color": "green"}
execute if score #done isle_job matches 0 unless score #active isle_job matches 1 run tellraw @s {"text": "[Остров] Стройка ещё не запускана. Запусти: /function isle:start", "color": "yellow"}
