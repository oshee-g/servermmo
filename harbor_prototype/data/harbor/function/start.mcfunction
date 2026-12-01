execute unless score #active harbor_job matches 1 unless score #done harbor_job matches 1 run function harbor:begin
execute if score #active harbor_job matches 1 if score #running harbor_job matches 0 run function harbor:resume
execute if score #done harbor_job matches 1 unless score #active harbor_job matches 1 run tellraw @a {"text": "[Порт] Остров уже построен. Повторный start ничего не стирает. Для ПОЛНОЙ перестройки: /function harbor:rebuild", "color": "gold"}
