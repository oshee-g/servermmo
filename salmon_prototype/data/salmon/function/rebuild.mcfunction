execute if score #active salmon_job matches 1 run tellraw @a {"text": "[Река] Сначала /function salmon:cancel. Перестройка сотрёт рабочую область.", "color": "gold"}
execute unless score #active salmon_job matches 1 run function salmon:begin
