execute unless score #active salmon_job matches 1 unless score #done salmon_job matches 1 run function salmon:begin
execute if score #active salmon_job matches 1 if score #running salmon_job matches 0 run function salmon:resume
execute if score #done salmon_job matches 1 unless score #active salmon_job matches 1 run tellraw @a {"text": "[Река] Река уже построена. Повторный start ничего не стирает. Для ПОЛНОЙ перестройки: /function salmon:rebuild", "color": "gold"}
