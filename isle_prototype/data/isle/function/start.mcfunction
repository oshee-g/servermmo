execute unless score #active isle_job matches 1 unless score #done isle_job matches 1 run function isle:begin
execute if score #active isle_job matches 1 if score #running isle_job matches 0 run function isle:resume
execute if score #done isle_job matches 1 unless score #active isle_job matches 1 run tellraw @a {"text": "[Остров] Остров уже построен. Для ПОЛНОЙ перестройки: /function isle:rebuild", "color": "gold"}
