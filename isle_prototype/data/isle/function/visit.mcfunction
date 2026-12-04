execute if score #active isle_job matches 1 in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] run tp @s ^0 ^100 ^0
execute if score #done isle_job matches 1 unless score #active isle_job matches 1 in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] run tp @s ^0 ^100 ^0
execute if score #active isle_job matches 1 if score #running isle_job matches 1 run tellraw @s {"text": "[Остров] Стройка в процессе — вы телепортированы к месту (остров строится +10 выше вашей стартовой позиции). /function isle:status", "color": "yellow"}
execute if score #done isle_job matches 1 unless score #active isle_job matches 1 run tellraw @s {"text": "[Остров] Стройка завершена — вы на вершине острова.", "color": "green"}
execute if score #done isle_job matches 0 unless score #active isle_job matches 1 run tellraw @s {"text": "[Остров] Стройка ещё не запускана. Запусти: /function isle:start", "color": "yellow"}
