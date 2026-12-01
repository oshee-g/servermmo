execute if score #active harbor_job matches 1 run tellraw @a {"text": "[Порт] Сначала /function harbor:cancel. Перестройка сотрёт рабочую область.", "color": "gold"}
execute unless score #active harbor_job matches 1 run function harbor:begin
