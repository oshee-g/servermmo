execute if score #active isle_job matches 1 run tellraw @a {"text": "[Остров] Сначала /function isle:cancel. Перестройка сотрёт рабочую область.", "color": "gold"}
execute unless score #active isle_job matches 1 run function isle:begin
